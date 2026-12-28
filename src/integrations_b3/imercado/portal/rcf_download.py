"""Download of the fund capital risk report from the iMercado portal, through Chrome.

Needs the ``imercado`` extra and Google Chrome.

References
----------
.. [1] B3. *Manual operacional iMercado Risco de Capital de Fundo*, updated 2024-12-04,
   section 3.1.
"""

from __future__ import annotations

from collections.abc import Generator
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from uuid import uuid4
import warnings

from integrations_b3._internal.utils.browser import (
    BrowserTimeoutError,
    Error,
    Page,
    open_page,
    portal_step,
    to_milliseconds,
)
from integrations_b3._internal.utils.typing import TypeChecker, type_checker
from integrations_b3.errors import AuthenticationError, PortalError
from integrations_b3.imercado.rcf import read_rcf


_STR_APPS_URL = "https://auth4b3-corporativo.netb3.com.br/meusapps/"
_STR_LOGOUT_URL = "https://auth4b3-pf-extra.netb3.com.br/idp/startSLO.ping"
_STR_REPORT = "app-relatorio-alavancagem-list"


@dataclass(frozen=True)
class PortalSession(metaclass=TypeChecker):
    """A logged-in iMercado session; pass it on, do not build it.

    Attributes
    ----------
    page : playwright.sync_api.Page
        The iMercado page.
    """

    page: Page


@contextmanager
@type_checker
def open_session(  # noqa: PLR0913 -- one keyword per field of the login
    user: str,
    *,
    password: str,
    participant_code: str,
    category_code: str,
    headless: bool = False,
    login_timeout: float = 300.0,
    timeout: float = 60.0,
) -> Generator[PortalSession]:
    """Log in to the portal, and log out at the end even after an error.

    Chrome opens with an empty profile. The portal asks some users for a second factor
    [1]_, which a person types in that window; for the others the login goes on by itself. The
    portal ties the participant to the login, so a user with two participants opens two sessions,
    one after the other.

    Parameters
    ----------
    user : str
        User of the portal.
    password : str
        Password of the portal.
    participant_code : str
        Participant code, as listed by the portal.
    category_code : str
        Category code of the participant, as listed by the portal.
    headless : bool, optional
        Open Chrome without a window. Only for a user the portal does not ask for a second factor.
    login_timeout : float, optional
        Seconds to wait for the login to finish, by itself or by the person.
    timeout : float, optional
        Seconds each of the other steps can take.

    Yields
    ------
    PortalSession
        The session.

    Raises
    ------
    AuthenticationError
        If the login is not finished in time, because it was refused or nobody typed the second
        factor.
    PortalError
        If another step does not complete.
    ValueError
        If a timeout is not positive.

    Warns
    -----
    RuntimeWarning
        If the logout fails; the browser is closed anyway.

    References
    ----------
    .. [1] B3. *Manual operacional iMercado Risco de Capital de Fundo*, updated 2024-12-04,
       section 3.1.
    """
    float_login = to_milliseconds(login_timeout)
    with open_page(timeout, bool_headless=headless) as cls_page:
        with portal_step("open the login page"):
            cls_page.goto(_STR_APPS_URL)
        try:
            _submit_login(cls_page, str_user=user, str_password=password)
            _wait_login(cls_page, float_milliseconds=float_login)
            cls_portal = _open_imercado(cls_page)
            _choose_participant(
                cls_portal, str_participant=participant_code, str_category=category_code
            )
            yield PortalSession(page=cls_portal)
        finally:
            _logout(cls_page)


@type_checker
def download_rcf(session: PortalSession, *, directory: Path) -> Path:
    """Download the fund capital risk CSV the portal shows by default, the latest one.

    The file is read before it is saved, so a broken or empty report never reaches ``directory``.
    Call it once for each session: the page stays on the report.

    Parameters
    ----------
    session : PortalSession
        An open session.
    directory : pathlib.Path
        Where to save, created if missing.

    Returns
    -------
    pathlib.Path
        The saved file.

    Raises
    ------
    PortalError
        If a step does not complete, or the report has no fund.
    LayoutError
        If the file does not follow the layout.
    FileExistsError
        If ``directory`` already has a file with the name the portal gives.
    OSError
        If the file cannot be saved.
    """
    cls_page = session.page
    with portal_step("open the fund capital risk report"):
        cls_page.locator("#menu_master a", has_text="Risco de Capital").dispatch_event("click")
        cls_page.locator("#mdTransicaoSite-ok").click()
        cls_page.locator("#filtrar").click()
    with portal_step("list the funds"):
        cls_page.wait_for_load_state("networkidle")
        cls_page.locator(f"{_STR_REPORT} table tbody tr").first.wait_for()
    with portal_step("download the report"):
        with cls_page.expect_download() as cls_event:
            cls_page.locator(f"{_STR_REPORT} div.col-1 b3-icon span").click()
        path_temporary = cls_event.value.path()
        str_name = Path(cls_event.value.suggested_filename).name
    if not read_rcf(path_temporary):
        raise PortalError("download the report", reason="the file has no fund")
    directory.mkdir(parents=True, exist_ok=True)
    path_report = directory / str_name
    _save(path_temporary.read_bytes(), path_report=path_report)
    return path_report


@type_checker
def _save(bytes_report: bytes, *, path_report: Path) -> None:
    """Write a new file, which gets its name only when it is complete.

    Another program never sees a part of it, and an interrupted write leaves nothing behind.
    Outside Windows, a file created between the check and the rename is replaced.

    Parameters
    ----------
    bytes_report : bytes
        Content.
    path_report : pathlib.Path
        The file.

    Raises
    ------
    FileExistsError
        If the file already exists.
    OSError
        If it cannot be written.
    """
    if path_report.exists():
        raise FileExistsError(path_report)
    path_partial = path_report.with_name(f"{path_report.name}.{uuid4().hex}.partial")
    try:
        path_partial.write_bytes(bytes_report)
        path_partial.rename(path_report)
    finally:
        path_partial.unlink(missing_ok=True)


@type_checker
def _submit_login(cls_page: Page, *, str_user: str, str_password: str) -> None:
    """Type the user and the password.

    Parameters
    ----------
    cls_page : Page
        The login page.
    str_user : str
        User of the portal.
    str_password : str
        Password of the portal.
    """
    with portal_step("type the user and the password"):
        cls_page.locator("#username").fill(str_user)
        cls_page.locator("#password").fill(str_password)
        cls_page.locator("#Btn_CONTINUE").click()


@type_checker
def _wait_login(cls_page: Page, *, float_milliseconds: float) -> None:
    """Wait for the login to finish, by itself or by the person.

    Parameters
    ----------
    cls_page : Page
        The page after the password.
    float_milliseconds : float
        Time to wait.

    Raises
    ------
    AuthenticationError
        If the list of systems does not appear in time.
    """
    with portal_step("wait for the login"):
        try:
            cls_page.locator("#dataGridCards").wait_for(timeout=float_milliseconds)
        except BrowserTimeoutError:
            raise AuthenticationError(
                "the portal login was refused or not finished in "
                f"{float_milliseconds / 1000:g} seconds"
            ) from None


@type_checker
def _open_imercado(cls_page: Page) -> Page:
    """Open iMercado from the list of systems.

    Parameters
    ----------
    cls_page : Page
        The list of systems.

    Returns
    -------
    Page
        The tab the portal opens.
    """
    with portal_step("open iMercado from the list of systems, expecting one system"):
        with cls_page.expect_popup() as cls_event:
            cls_page.locator("#dataGridCards a", has_text="Acessar").click()
        return cls_event.value


@type_checker
def _choose_participant(cls_page: Page, *, str_participant: str, str_category: str) -> None:
    """Choose who the session is for.

    Parameters
    ----------
    cls_page : Page
        The tab of iMercado.
    str_participant : str
        Participant code.
    str_category : str
        Category code, which the portal lists after the participant.
    """
    with portal_step("choose the participant and the category"):
        cls_page.locator("#participant").select_option(str_participant)
        cls_page.locator("#category").select_option(str_category)
        cls_page.locator("#Btn_CONTINUE").click()
        cls_page.locator("#menu_master").wait_for(state="attached")


@type_checker
def _logout(cls_page: Page) -> None:
    """End the session at the portal, or warn that it may still be open.

    Parameters
    ----------
    cls_page : Page
        Any page of the session.
    """
    if not _opens(cls_page, str_url=_STR_LOGOUT_URL):
        warnings.warn(
            "the portal logout failed; B3 may keep the session open for a while",
            RuntimeWarning,
            stacklevel=2,
        )


@type_checker
def _opens(cls_page: Page, *, str_url: str) -> bool:
    """Open an address and tell whether the portal accepted it.

    Parameters
    ----------
    cls_page : Page
        Any page of the session.
    str_url : str
        The address.

    Returns
    -------
    bool
        ``False`` for an error page or no answer.
    """
    try:
        cls_answer = cls_page.goto(str_url)
    except Error:
        return False
    return cls_answer is not None and cls_answer.ok
