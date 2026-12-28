"""The one entry point of the RCF simulator: a session that logs in and forgets its token.

p. 7 writes `corsapp` in the token URLs; the request examples of p. 9, the diagram of p. 7 and
every other URL of the manual write `cors-app`, so p. 9 is followed to the letter.

References
----------
.. [1] B3. *Manual Webservice, API RCF (Risco de Capital de Fundo)*, version 1.0, January 2025,
   sections 2.1-2.5, p. 5-10.
   https://www.b3.com.br/lumis/portal/file/fileDownload.jsp?fileId=8AE490CA93CEEB9201953D2DD6962A0F
"""

from __future__ import annotations

from collections.abc import Generator
from contextlib import contextmanager
from pathlib import Path

from integrations_b3._internal.utils.typing import type_checker
from integrations_b3.rcf_simulator._transport import RcfSession, _request_token


_DICT_URLS = {
    "production": (
        "https://api-listados.b3.com.br/cors-app/api/oauth/token",
        "https://api-listados.b3.com.br/api/cors-app/v2",
    ),
    "certification": (
        "https://api-listados-cert.b3.com.br/api/cors-app/oauth/token",
        "https://api-listados-cert.b3.com.br/api/cors-app/v2",
    ),
}


@contextmanager
@type_checker
def open_session(  # noqa: PLR0913 -- one keyword per part of the access package
    *,
    client_id: str,
    client_secret: str,
    certificate_path: str | Path,
    key_path: str | Path,
    environment: str,
    timeout: float = 30.0,
) -> Generator[RcfSession]:
    """Log in with mutual TLS and OAuth client credentials, and forget the token at the end.

    The manual (sections 2.1-2.5, p. 5-10) documents no logout or revocation, so none is called:
    the token stays valid at B3 until it expires (3600 seconds in the example of p. 10). It is not
    renewed: after that, calls raise ``AuthenticationError`` and a new session is needed.

    Parameters
    ----------
    client_id : str
        From the access package.
    client_secret : str
        From the access package.
    certificate_path : str or Path
        The ``.cer`` file, in PEM.
    key_path : str or Path
        The ``.key`` file, in PEM and **without a password**.
    environment : str
        ``"production"`` or ``"certification"``; there is no default.
    timeout : float, optional
        Seconds to wait for each part of an answer.

    Yields
    ------
    RcfSession
        The session.

    Raises
    ------
    ValueError
        If the environment is another one, or the key has a password.
    OSError
        If the certificate or the key cannot be read: ``FileNotFoundError`` when it is not there.
    AuthenticationError
        If B3 refuses the credentials.
    RequestError
        If there is no answer or it is in another format.
    """
    if environment not in _DICT_URLS:
        raise ValueError(f"environment is one of {sorted(_DICT_URLS)}, got {environment!r}")
    str_token_url, str_base_url = _DICT_URLS[environment]
    session = RcfSession(
        base_url=str_base_url,
        certificate=_certificate(Path(certificate_path), path_key=Path(key_path)),
        timeout=timeout,
    )
    session.access_token = _request_token(
        session,
        str_url=str_token_url,
        dict_form={
            "grant_type": "client_credentials",
            "client_id": client_id,
            "client_secret": client_secret,
        },
    )
    try:
        yield session
    finally:
        session.access_token = ""


@type_checker
def _certificate(path_certificate: Path, *, path_key: Path) -> tuple[str, str]:
    """Return the pair of paths for mutual TLS, refusing what would fail or hang later.

    Parameters
    ----------
    path_certificate : Path
        Certificate.
    path_key : Path
        Key.

    Returns
    -------
    tuple of (str, str)
        Both paths.

    Raises
    ------
    OSError
        If one cannot be read: ``FileNotFoundError`` when it is not there.
    ValueError
        If the key has a password, which OpenSSL would ask for on the terminal.
    """
    path_certificate.read_bytes()
    if b"ENCRYPTED" in path_key.read_bytes():
        raise ValueError(f"the key at {path_key} is encrypted: give one without a password")
    return str(path_certificate), str(path_key)
