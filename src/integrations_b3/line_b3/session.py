"""The one entry point of LINE 5.0: a session that logs in and forgets its tokens at the end.

References
----------
.. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 4, p. 8-11.
   https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
"""

from __future__ import annotations

from collections.abc import Generator
from contextlib import contextmanager

from integrations_b3._internal.utils.typing import type_checker
from integrations_b3.line_b3._transport import LineSession, _log_in


_DICT_HOSTS = {
    "production": "api.line.bvmfnet.com.br",
    "certification": "api.line.trd.cert.bvmfnet.com.br",
}


@contextmanager
@type_checker
def open_session(  # noqa: PLR0913 -- one keyword per field of the login
    user: str,
    *,
    password: str,
    participant_code: str,
    category_code: str,
    environment: str,
    timeout: float = 30.0,
) -> Generator[LineSession]:
    """Log in to LINE 5.0, and forget the tokens at the end even after an error.

    B3's guide documents no logout or revocation endpoint [1]_, so none is called: the tokens stay
    valid at B3 until they expire. The access token is renewed before a call that comes less than
    a minute before it expires. No call is repeated, not even after a 401.

    Parameters
    ----------
    user : str
        Login.
    password : str
        Password.
    participant_code : str
        Trading participant code.
    category_code : str
        Category code of the participant.
    environment : str
        ``"production"`` or ``"certification"``; there is no default.
    timeout : float, optional
        Seconds to wait for each part of an answer.

    Yields
    ------
    LineSession
        The session.

    Raises
    ------
    ValueError
        If the environment is another one.
    AuthenticationError
        If B3 refuses the login.
    RequestError
        If there is no answer or it is in another format.

    References
    ----------
    .. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 4, p. 8-11.
       https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
    """
    session = LineSession(
        base_url=f"https://{_host(environment)}/api",
        participant_code=participant_code,
        category_code=category_code,
        timeout=timeout,
    )
    _log_in(session, user=user, password=password)
    try:
        yield session
    finally:
        session.access_token = session.refresh_token = ""


@type_checker
def _host(str_environment: str) -> str:
    """Return the host of an environment.

    Parameters
    ----------
    str_environment : str
        ``"production"`` or ``"certification"``.

    Returns
    -------
    str
        The host.

    Raises
    ------
    ValueError
        If the environment is another one.
    """
    str_host = _DICT_HOSTS.get(str_environment)
    if str_host is None:
        raise ValueError(f"environment is one of {sorted(_DICT_HOSTS)}, got {str_environment!r}")
    return str_host
