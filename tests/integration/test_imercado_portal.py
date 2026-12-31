"""Tests of the iMercado portal download: a real Chrome on an invented portal, never on B3."""

from collections.abc import Callable
from functools import partial
import math
from pathlib import Path
from secrets import token_hex
import subprocess
import sys
from unittest.mock import Mock

from playwright.sync_api import Browser, BrowserContext, Playwright, Route
import pytest

from integrations_b3._internal.utils import browser
from integrations_b3.errors import AuthenticationError, LayoutError, PortalError
from integrations_b3.imercado.portal import download_rcf, open_session


pytestmark = pytest.mark.allow_network

_STR_PASSWORD = token_hex(8)
_STR_HEADER = (
    "DataReferencia;CodigoCorretora;RazaoSocialCorretora;Conta;CnpjConta;RazaoSocialConta;"
    "Gestor;CnpjGestor;Administrador;CnpjAdministrador;Controlador;CnpjControlador;"
    "RiscoSemPrincipal\\n"
)
_STR_ROW = (
    "24/12/2026;0007;Corretora Exemplo;00123;00000000000191;Fundo Exemplo;"
    "Gestora;00000000000272;Administradora;00000000000353;Controladora;00000000000434;-1234,50\\n"
)
_DICT_PAGES = {
    "/meusapps/": """
        <input id="username"><input id="password" type="password">
        <button id="Btn_CONTINUE" onclick="location = '/meusapps/home'">Entrar</button>""",
    "/meusapps/home": """
        <div id="dataGridCards"><a target="_blank" href="/as/authorization.oauth2">Acessar</a>
        </div>""",
    "/as/authorization.oauth2": """
        <select id="participant"><option></option><option value="0001">A</option></select>
        <select id="category"><option></option></select>
        <button id="Btn_CONTINUE" onclick="location = '/iMercado/Resumo.aspx'">Enviar</button>
        <script>participant.onchange = () => setTimeout(
            () => category.add(new Option('Administrador', '01')), 200)</script>""",
    "/iMercado/Resumo.aspx": """
        <ul id="menu_master"><li><ul style="display: none"><li>
        <a onclick="document.getElementById('mdTransicaoSite-ok').hidden = false">
        Risco de Capital do Fundo</a></li></ul></li></ul>
        <button id="mdTransicaoSite-ok" hidden onclick="location = '/iMercadoConciliacao/list'">
        OK</button>""",
    "/iMercadoConciliacao/list": """
        <button id="filtrar" onclick="setTimeout(
            () => rows.innerHTML = '<tr><td>1</td></tr>', 200)">
        Filtrar</button>
        <app-relatorio-alavancagem-list>
        <div class="col-1"><b3-icon><span onclick="save()">icon</span></b3-icon></div>
        <table><tbody id="rows"></tbody></table></app-relatorio-alavancagem-list>
        <script>function save() {
            const link = document.createElement('a');
            link.href = URL.createObjectURL(new Blob(["REPORT"]));
            link.download = 'report.csv';
            link.click();
        }</script>""",
    "/idp/startSLO.ping": "bye",
}


class _FakePortal:
    """The invented portal: its pages and the paths Chrome asked for."""

    def __init__(self) -> None:
        """Start with every page working and a report of one fund."""
        self.dict_pages = dict(_DICT_PAGES)
        self.str_report = _STR_HEADER + _STR_ROW
        self.list_visits: list[str] = []
        self.list_headless: list[bool] = []
        self.dict_status: dict[str, int] = {}

    def answer(self, cls_route: Route) -> None:
        """Serve a page of the invented portal instead of the real address.

        Parameters
        ----------
        cls_route : playwright.sync_api.Route
            The request Chrome is about to make.
        """
        str_path = "/" + cls_route.request.url.split("/", 3)[3]
        self.list_visits.append(str_path)
        str_body = self.dict_pages.get(str_path, "").replace("REPORT", self.str_report)
        cls_route.fulfill(
            status=self.dict_status.get(str_path, 200),
            content_type="text/html; charset=utf-8",
            body=str_body,
        )

    def launch(self, cls_playwright: Playwright, *, bool_headless: bool) -> Browser:
        """Open Chrome without a window, with every request sent to this portal.

        Parameters
        ----------
        cls_playwright : playwright.sync_api.Playwright
            The running driver.
        bool_headless : bool
            What the package asked for; recorded, and never obeyed.

        Returns
        -------
        playwright.sync_api.Browser
            The browser.
        """
        self.list_headless.append(bool_headless)
        cls_browser = cls_playwright.chromium.launch(channel="chrome", headless=True)
        cls_browser.new_context = partial(self.open_context, cls_browser.new_context)
        return cls_browser

    def open_context(self, fn_new_context: Callable[[], BrowserContext]) -> BrowserContext:
        """Open a context that never reaches the network.

        A cold Chrome can take more than the few seconds some tests give each step, so a first
        page loads here, under Playwright's own limit and outside what the tests count.

        Parameters
        ----------
        fn_new_context : Callable[[], BrowserContext]
            Playwright's own function.

        Returns
        -------
        playwright.sync_api.BrowserContext
            The context.
        """
        cls_context = fn_new_context()
        cls_page = cls_context.new_page()
        cls_page.route("**/*", lambda cls_route: cls_route.fulfill(content_type="text/html"))
        cls_page.goto("https://warm-up.invalid/")
        cls_page.close()
        cls_context.route("**/*", self.answer)
        return cls_context


@pytest.fixture
def cls_portal(monkeypatch: pytest.MonkeyPatch) -> _FakePortal:
    """Open Chrome without a window and send every request to the invented portal.

    Parameters
    ----------
    monkeypatch : pytest.MonkeyPatch
        Pytest's patcher.

    Returns
    -------
    _FakePortal
        The portal the test can change.
    """
    cls_fake = _FakePortal()
    monkeypatch.setattr(browser, "_launch", cls_fake.launch)
    return cls_fake


def _download(path_dir: Path, *, bool_headless: bool = False, float_timeout: float = 30.0) -> Path:
    """Run the whole flow.

    Parameters
    ----------
    path_dir : pathlib.Path
        Where to save.
    bool_headless : bool, optional
        Ask for Chrome without a window.
    float_timeout : float, optional
        Seconds for the login and for each step. A test that waits for a step to break passes a
        short one, because it waits for all of it.

    Returns
    -------
    pathlib.Path
        The report.
    """
    with open_session(
        "invented-user",
        password=_STR_PASSWORD,
        participant_code="0001",
        category_code="01",
        headless=bool_headless,
        login_timeout=float_timeout,
        timeout=float_timeout,
    ) as cls_session:
        return download_rcf(cls_session, directory=path_dir)


def test_download_rcf_saves_the_report_with_the_name_of_the_portal(
    *, cls_portal: _FakePortal, tmp_path: Path
) -> None:
    """The file is saved in a directory that did not exist.

    Parameters
    ----------
    cls_portal : _FakePortal
        The invented portal.
    tmp_path : pathlib.Path
        Parent of the directory.
    """
    path_report = _download(tmp_path / "new")
    str_expected = cls_portal.str_report.replace("\\n", "\n")
    assert (path_report.name, path_report.read_bytes().decode()) == ("report.csv", str_expected)


@pytest.mark.parametrize("bool_headless", [False, True])
def test_open_session_opens_chrome_as_asked(
    *, cls_portal: _FakePortal, tmp_path: Path, bool_headless: bool
) -> None:
    """The choice of the caller reaches Chrome.

    Parameters
    ----------
    cls_portal : _FakePortal
        The invented portal.
    tmp_path : pathlib.Path
        Where to save.
    bool_headless : bool
        Without a window or with one.
    """
    _download(tmp_path, bool_headless=bool_headless)
    assert cls_portal.list_headless == [bool_headless]


def test_open_session_logs_out_after_the_download(
    *, cls_portal: _FakePortal, tmp_path: Path
) -> None:
    """The last page asked for is the logout.

    Parameters
    ----------
    cls_portal : _FakePortal
        The invented portal.
    tmp_path : pathlib.Path
        Where to save.
    """
    _download(tmp_path)
    assert cls_portal.list_visits[-1] == "/idp/startSLO.ping"


def test_open_session_logs_out_after_a_broken_step(
    *, cls_portal: _FakePortal, tmp_path: Path
) -> None:
    """A page without its menu names the step, and the session still ends.

    Parameters
    ----------
    cls_portal : _FakePortal
        The invented portal.
    tmp_path : pathlib.Path
        Where to save.
    """
    cls_portal.dict_pages["/iMercado/Resumo.aspx"] = "<ul id='menu_master'></ul>"
    with pytest.raises(PortalError, match="open the fund capital risk report: TimeoutError"):
        _download(tmp_path, float_timeout=5.0)
    assert cls_portal.list_visits[-1] == "/idp/startSLO.ping"


def test_open_session_refuses_a_participant_the_portal_does_not_list(
    *, cls_portal: _FakePortal, tmp_path: Path
) -> None:
    """The step is named.

    Parameters
    ----------
    cls_portal : _FakePortal
        The invented portal.
    tmp_path : pathlib.Path
        Where to save.
    """
    cls_portal.dict_pages["/as/authorization.oauth2"] = "<select id='participant'></select>"
    with pytest.raises(PortalError, match="choose the participant"):
        _download(tmp_path, float_timeout=5.0)


def test_open_session_unfinished_login_is_an_authentication_error(
    *, cls_portal: _FakePortal, tmp_path: Path
) -> None:
    """A refused password, or a second factor nobody typed.

    Parameters
    ----------
    cls_portal : _FakePortal
        The invented portal.
    tmp_path : pathlib.Path
        Where to save.
    """
    cls_portal.dict_pages["/meusapps/home"] = "wrong password"
    with pytest.raises(AuthenticationError, match="refused or not finished in 5 seconds"):
        _download(tmp_path, float_timeout=5.0)


def test_open_session_names_the_network_error(*, cls_portal: _FakePortal, tmp_path: Path) -> None:
    """The portal only exists inside some networks, so the reason must be visible.

    Parameters
    ----------
    cls_portal : _FakePortal
        The invented portal.
    tmp_path : pathlib.Path
        Where to save.
    """
    cls_portal.answer = lambda cls_route: cls_route.abort("namenotresolved")
    with pytest.raises(PortalError, match="open the login page: ERR_NAME_NOT_RESOLVED"):
        _download(tmp_path)


def test_open_session_logs_out_after_an_unfinished_login(
    *, cls_portal: _FakePortal, tmp_path: Path
) -> None:
    """The portal may have accepted the login although its next page never came.

    Parameters
    ----------
    cls_portal : _FakePortal
        The invented portal.
    tmp_path : pathlib.Path
        Where to save.
    """
    cls_portal.dict_pages["/meusapps/home"] = "slow page"
    with pytest.raises(AuthenticationError):
        _download(tmp_path, float_timeout=5.0)
    assert cls_portal.list_visits[-1] == "/idp/startSLO.ping"


def test_open_session_warns_when_the_portal_refuses_the_logout(
    *, cls_portal: _FakePortal, tmp_path: Path
) -> None:
    """An error page is not a logout.

    Parameters
    ----------
    cls_portal : _FakePortal
        The invented portal.
    tmp_path : pathlib.Path
        Where to save.
    """
    cls_portal.dict_status["/idp/startSLO.ping"] = 500
    with pytest.warns(RuntimeWarning, match="logout failed"):
        _download(tmp_path)


def test_open_session_without_a_login_page_does_not_log_out(
    *, cls_portal: _FakePortal, tmp_path: Path
) -> None:
    """Nothing was typed, so there is no session to end.

    Parameters
    ----------
    cls_portal : _FakePortal
        The invented portal.
    tmp_path : pathlib.Path
        Where to save.
    """
    cls_portal.list_visits.clear()
    cls_portal.answer = lambda cls_route: (
        cls_portal.list_visits.append(cls_route.request.url),
        cls_route.abort("namenotresolved"),
    )
    with pytest.raises(PortalError):
        _download(tmp_path)
    assert not any("startSLO" in str_url for str_url in cls_portal.list_visits)


def test_download_rcf_never_replaces_a_file(*, cls_portal: _FakePortal, tmp_path: Path) -> None:
    """The name does not say the participant, so the other report could be lost.

    Parameters
    ----------
    cls_portal : _FakePortal
        The invented portal.
    tmp_path : pathlib.Path
        Where the first report is.
    """
    (tmp_path / "report.csv").write_text("other participant")
    with pytest.raises(FileExistsError):
        _download(tmp_path)
    assert (tmp_path / "report.csv").read_text() == "other participant"
    assert cls_portal.list_visits[-1] == "/idp/startSLO.ping"


def test_download_rcf_interrupted_save_leaves_no_file(
    *, cls_portal: _FakePortal, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A part of a report never stays, so the next download is not refused by it.

    Parameters
    ----------
    cls_portal : _FakePortal
        The invented portal.
    tmp_path : pathlib.Path
        Where the report would be.
    monkeypatch : pytest.MonkeyPatch
        Interrupts the save once the bytes are on disk.
    """
    monkeypatch.setattr(Path, "rename", Mock(side_effect=KeyboardInterrupt))
    with pytest.raises(KeyboardInterrupt):
        _download(tmp_path)
    assert list(tmp_path.iterdir()) == []
    assert cls_portal.list_visits[-1] == "/idp/startSLO.ping"


@pytest.mark.parametrize("float_timeout", [0, -1.0, math.inf, math.nan])
def test_open_session_refuses_a_timeout_before_the_browser_opens(
    *, cls_portal: _FakePortal, float_timeout: float
) -> None:
    """No password is typed with a wait that would never end.

    Parameters
    ----------
    cls_portal : _FakePortal
        The invented portal.
    float_timeout : float
        Seconds.
    """
    with (
        pytest.raises(ValueError, match="positive and finite"),
        open_session(
            "invented-user",
            password=_STR_PASSWORD,
            participant_code="0001",
            category_code="01",
            login_timeout=float_timeout,
        ),
    ):
        pass
    assert cls_portal.list_headless == []


def test_portal_without_the_extra_says_how_to_install_it() -> None:
    """The plain error names only Playwright."""
    str_code = (
        "import sys; sys.modules['playwright'] = None; import integrations_b3.imercado.portal"
    )
    cls_run = subprocess.run(  # noqa: S603 -- constant code
        [sys.executable, "-c", str_code],
        capture_output=True,
        encoding="utf-8",
        check=False,
        cwd=Path(browser.__file__).parents[3],
    )
    assert "integrations-b3[imercado]" in cls_run.stderr


def test_package_root_works_without_the_extra() -> None:
    """Only the portal needs Playwright."""
    str_code = (
        "import sys; sys.modules['playwright'] = None; import integrations_b3.imercado; "
        "print('integrations_b3.imercado.portal' in sys.modules)"
    )
    cls_run = subprocess.run(  # noqa: S603 -- constant code
        [sys.executable, "-c", str_code],
        capture_output=True,
        encoding="utf-8",
        check=True,
        cwd=Path(browser.__file__).parents[3],
    )
    assert cls_run.stdout.strip() == "False"


def test_open_session_never_shows_the_password_in_an_error(
    *, cls_portal: _FakePortal, tmp_path: Path
) -> None:
    """Playwright's own message quotes the text it was typing.

    Parameters
    ----------
    cls_portal : _FakePortal
        The invented portal.
    tmp_path : pathlib.Path
        Where to save.
    """
    cls_portal.dict_pages["/meusapps/"] = "<input id='username'><input id='password' disabled>"
    with pytest.raises(PortalError) as cls_caught:
        _download(tmp_path, float_timeout=5.0)
    cls_error = cls_caught.value
    assert _STR_PASSWORD not in f"{cls_error}{cls_error.__cause__}{cls_error.__context__}"


@pytest.mark.parametrize(
    ("str_report", "cls_error"),
    [(_STR_HEADER, PortalError), ("<html>\\n", LayoutError)],
)
def test_download_rcf_never_saves_a_bad_report(
    *, cls_portal: _FakePortal, tmp_path: Path, str_report: str, cls_error: type[Exception]
) -> None:
    """A report without funds, or a page in place of it, leaves the directory empty.

    Parameters
    ----------
    cls_portal : _FakePortal
        The invented portal.
    tmp_path : pathlib.Path
        Where it would be saved.
    str_report : str
        Content the portal sends.
    cls_error : type[Exception]
        What is raised.
    """
    cls_portal.str_report = str_report
    with pytest.raises(cls_error):
        _download(tmp_path)
    assert list(tmp_path.iterdir()) == []
