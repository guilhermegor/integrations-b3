"""Tests of the iMercado portal download: a real Chrome on an invented portal, never on B3."""

from collections.abc import Callable
from functools import partial
from pathlib import Path
from secrets import token_hex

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
_STR_CHOICE = "/as/authorization.oauth2"
_DICT_PAGES = {
    "/meusapps/": """
        <input id="username"><input id="password" type="password">
        <button id="Btn_CONTINUE" onclick="location = '/meusapps/home'">Entrar</button>""",
    "/meusapps/home": """
        <div id="dataGridCards"><a target="_blank" href="/as/authorization.oauth2">Acessar</a>
        </div>""",
    "/as/authorization.oauth2": """
        <select id="participant"><option></option><option value="0001">A</option>
        <option value="0002">B</option></select>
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
        cls_route.fulfill(content_type="text/html; charset=utf-8", body=str_body)

    def launch(self, cls_playwright: Playwright) -> Browser:
        """Open Chrome without a window, with every request sent to this portal.

        Parameters
        ----------
        cls_playwright : playwright.sync_api.Playwright
            The running driver.

        Returns
        -------
        playwright.sync_api.Browser
            The browser.
        """
        cls_browser = cls_playwright.chromium.launch(channel="chrome", headless=True)
        cls_browser.new_context = partial(self.open_context, cls_browser.new_context)
        return cls_browser

    def open_context(self, fn_new_context: Callable[[], BrowserContext]) -> BrowserContext:
        """Open a context that never reaches the network.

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


def _download(path_dir: Path) -> Path:
    """Run the whole flow with short timeouts.

    Parameters
    ----------
    path_dir : pathlib.Path
        Where to save.

    Returns
    -------
    pathlib.Path
        The report.
    """
    with open_session(
        "invented-user",
        password=_STR_PASSWORD,
        login_timeout=5.0,
        timeout=5.0,
    ) as cls_session:
        return download_rcf(cls_session, participant="0001", category="01", directory=path_dir)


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


def test_download_rcf_serves_two_participants_with_one_login(
    *, cls_portal: _FakePortal, tmp_path: Path
) -> None:
    """The second download opens iMercado again and does not repeat the login.

    Parameters
    ----------
    cls_portal : _FakePortal
        The invented portal.
    tmp_path : pathlib.Path
        Parent of one directory for each participant.
    """
    with open_session(
        "invented-user", password=_STR_PASSWORD, login_timeout=5.0, timeout=5.0
    ) as cls_session:
        download_rcf(cls_session, participant="0001", category="01", directory=tmp_path / "a")
        download_rcf(cls_session, participant="0002", category="01", directory=tmp_path / "b")
    list_visits = cls_portal.list_visits
    assert [list_visits.count(str_path) for str_path in ("/meusapps/", _STR_CHOICE)] == [1, 2]
    assert len(list(tmp_path.glob("*/report.csv"))) == 2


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
        _download(tmp_path)
    assert cls_portal.list_visits[-1] == "/idp/startSLO.ping"


def test_download_rcf_refuses_a_participant_the_portal_does_not_list(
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
        _download(tmp_path)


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
        _download(tmp_path)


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
        _download(tmp_path)
    assert _STR_PASSWORD not in f"{cls_caught.value}{cls_caught.value.__cause__}"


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
