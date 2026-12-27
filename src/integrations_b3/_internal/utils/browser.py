"""Browser seam: the only module that talks to ``playwright``.

An error of the browser is replaced by :class:`PortalError` with the name of the step. Its own
text is dropped, because Playwright writes the text it typed, passwords included, in the message.
Only Chrome's network code is kept, such as ``ERR_NAME_NOT_RESOLVED``.
"""

from __future__ import annotations

from collections.abc import Generator
from contextlib import contextmanager
import math
import re
from typing import NoReturn

from playwright.sync_api import (
    Browser,
    Error,
    Page,
    Playwright,
    TimeoutError as PlaywrightTimeoutError,
    sync_playwright,
)

from integrations_b3._internal.utils.typing import type_checker
from integrations_b3.errors import PortalError


BrowserTimeoutError = PlaywrightTimeoutError
_INT_MILLISECONDS = 1000


@type_checker
def to_milliseconds(float_seconds: float) -> float:
    """Convert to the unit Playwright expects.

    Parameters
    ----------
    float_seconds : float
        Seconds.

    Returns
    -------
    float
        Milliseconds.

    Raises
    ------
    ValueError
        If it is not positive and finite; Playwright reads zero as no limit.
    """
    if not 0 < float_seconds < math.inf:
        raise ValueError("a timeout must be positive and finite")
    return float_seconds * _INT_MILLISECONDS


@contextmanager
@type_checker
def portal_step(str_step: str) -> Generator[None]:
    """Name the step in any error the browser raises inside the block.

    Parameters
    ----------
    str_step : str
        What the block does.

    Yields
    ------
    None
        Control, once.

    Raises
    ------
    PortalError
        If the browser fails or times out.
    """
    try:
        yield
    except Error as err:
        list_codes = re.findall(r"net::(ERR_[A-Z_]+)", str(err))
        str_reason = ", ".join(list_codes[:1]) or type(err).__name__
        _raise_without_context(PortalError(str_step, reason=str_reason))


@type_checker
def _raise_without_context(cls_error: PortalError) -> NoReturn:
    """Raise an error that keeps no link to the browser's one, which can quote the password.

    ``from None`` only hides the link from the traceback.

    Parameters
    ----------
    cls_error : PortalError
        The error to raise.

    Raises
    ------
    PortalError
        Always.
    """
    try:
        raise cls_error
    except PortalError:
        cls_error.__context__ = None
        raise


@contextmanager
@type_checker
def open_page(float_timeout: float, *, bool_headless: bool) -> Generator[Page]:
    """Open Chrome with an empty profile, and close it at the end.

    Parameters
    ----------
    float_timeout : float
        Seconds each action can take.
    bool_headless : bool
        Open without a window.

    Yields
    ------
    playwright.sync_api.Page
        A blank page.

    Raises
    ------
    PortalError
        If the browser does not open.
    """
    float_milliseconds = to_milliseconds(float_timeout)
    with portal_step("start the browser driver"):
        cls_manager = sync_playwright()
        cls_playwright = cls_manager.start()
    try:
        with portal_step("open Chrome, which must be installed"):
            cls_browser = _launch(cls_playwright, bool_headless=bool_headless)
            cls_context = cls_browser.new_context()
            cls_context.set_default_timeout(float_milliseconds)
            cls_page = cls_context.new_page()
        yield cls_page
    finally:
        cls_playwright.stop()


@type_checker
def _launch(cls_playwright: Playwright, *, bool_headless: bool) -> Browser:
    """Start the installed Chrome.

    Parameters
    ----------
    cls_playwright : playwright.sync_api.Playwright
        The running driver.
    bool_headless : bool
        Start without a window.

    Returns
    -------
    playwright.sync_api.Browser
        The browser.
    """
    return cls_playwright.chromium.launch(channel="chrome", headless=bool_headless)
