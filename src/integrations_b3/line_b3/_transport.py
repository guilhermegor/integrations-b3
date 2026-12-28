"""The session state and every call made with it: login, token renewal and the answer checks.

The package page `LINE 5.0` lists where B3's guide contradicts itself and what was chosen.

References
----------
.. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, sections 3 and 4, p. 7-11.
   https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from http import HTTPStatus
import time
from typing import TypeVar
from urllib.parse import quote

from integrations_b3._internal.utils.http_client import request_json
from integrations_b3._internal.utils.typing import TypeChecker, type_checker
from integrations_b3.errors import AuthenticationError, RequestError


_FLOAT_RENEW_MARGIN = 60.0
_SET_REFUSED_LOGIN = frozenset(
    {HTTPStatus.BAD_REQUEST, HTTPStatus.UNAUTHORIZED, HTTPStatus.FORBIDDEN}
)
_SET_UNSAFE_CODES = frozenset({"", ".", ".."})
_T = TypeVar("_T")


@dataclass
class LineSession(metaclass=TypeChecker):
    """A logged-in LINE session; pass it on, do not build it.

    It is not safe to share between threads: a renewal replaces the tokens.

    Attributes
    ----------
    base_url : str
        Address of the environment, ending in ``/api``.
    participant_code : str
        Trading participant code of the login.
    category_code : str
        Category code of the participant.
    timeout : float
        Seconds to wait for each part of an answer.
    access_token : str
        Bearer token, empty once the session is closed. Left out of ``repr``.
    refresh_token : str
        Token that renews the other one. Left out of ``repr``.
    expires_at : float
        Reading of ``time.monotonic`` when the access token expires.
    """

    base_url: str
    participant_code: str
    category_code: str
    timeout: float
    access_token: str = field(default="", repr=False)
    refresh_token: str = field(default="", repr=False)
    expires_at: float = 0.0


@type_checker
def _log_in(session: LineSession, *, user: str, password: str) -> None:
    """Get the first pair of tokens.

    Parameters
    ----------
    session : LineSession
        A session without tokens.
    user : str
        Login.
    password : str
        Password.

    Raises
    ------
    AuthenticationError
        If B3 refuses the login.
    RequestError
        If there is no answer or it is in another format.
    """
    _store_tokens(
        session,
        str_header_path="/v1.0/token/authorization",
        dict_grant={"grant_type": "password", "username": user, "password": password},
    )


@type_checker
def _send(
    session: LineSession,
    *,
    str_method: str,
    str_path: str,
    params: Mapping[str, str] | None = None,
    body: Mapping[str, object] | Sequence[Mapping[str, object]] | None = None,
) -> object:
    """Send one call with the access token, once, renewing the token first when it is expiring.

    Parameters
    ----------
    session : LineSession
        An open session.
    str_method : str
        HTTP method.
    str_path : str
        Path after ``/api``, with its codes already encoded.
    params : Mapping[str, str] or None, optional
        Query string.
    body : Mapping[str, object] or Sequence[Mapping[str, object]] or None, optional
        JSON body.

    Returns
    -------
    object
        The parsed answer, ``None`` when it is empty.

    Raises
    ------
    AuthenticationError
        If the session is closed, or B3 refuses the token.
    RequestError
        If there is no answer, B3 refuses the call or the answer is not JSON.
    """
    _require_open(session)
    _renew_if_expiring(session)
    return request_json(
        str_method,
        str_url=f"{session.base_url}{str_path}",
        float_timeout=session.timeout,
        dict_headers={"Authorization": f"Bearer {session.access_token}"},
        dict_params=params,
        json_body=body,
        tuple_secrets=(session.access_token, session.refresh_token),
    )


@type_checker
def _fetch_list(
    session: LineSession,
    *,
    str_path: str,
    str_method: str = "GET",
    params: Mapping[str, str] | None = None,
    body: Mapping[str, object] | Sequence[Mapping[str, object]] | None = None,
) -> list[object]:
    """Send a query whose answer is a list.

    Parameters
    ----------
    session : LineSession
        An open session.
    str_path : str
        Path after ``/api``.
    str_method : str, optional
        ``POST`` for the queries that take a body.
    params : Mapping[str, str] or None, optional
        Query string.
    body : Mapping[str, object] or Sequence[Mapping[str, object]] or None, optional
        JSON body.

    Returns
    -------
    list[object]
        The answer as B3 sends it.
    """
    obj_answer = _send(session, str_method=str_method, str_path=str_path, params=params, body=body)
    return _expect(obj_answer, cls_type=list, str_path=str_path)


@type_checker
def _fetch_object(session: LineSession, *, str_path: str) -> dict[str, object]:
    """Send a query whose answer is one object.

    Parameters
    ----------
    session : LineSession
        An open session.
    str_path : str
        Path after ``/api``.

    Returns
    -------
    dict[str, object]
        The answer as B3 sends it.
    """
    return _expect(
        _send(session, str_method="GET", str_path=str_path), cls_type=dict, str_path=str_path
    )


@type_checker
def _fetch_any(
    session: LineSession,
    *,
    str_path: str,
    params: Mapping[str, str] | None = None,
    body: Mapping[str, object] | None = None,
) -> list[object] | dict[str, object]:
    """Send a query whose guide does not show if the answer is a list or an object.

    Parameters
    ----------
    session : LineSession
        An open session.
    str_path : str
        Path after ``/api``.
    params : Mapping[str, str] or None, optional
        Query string.
    body : Mapping[str, object] or None, optional
        JSON body.

    Returns
    -------
    list[object] or dict[str, object]
        The answer as B3 sends it.

    Raises
    ------
    RequestError
        If the answer is neither.
    """
    obj_answer = _send(session, str_method="GET", str_path=str_path, params=params, body=body)
    if not isinstance(obj_answer, list | dict):
        raise RequestError(f"{str_path}: B3's answer is not a list or a dict")
    return obj_answer


@type_checker
def _quote_code(code: str | int) -> str:
    """Percent-encode one identifier for a path.

    Parameters
    ----------
    code : str or int
        The identifier.

    Returns
    -------
    str
        It, with every reserved character encoded.

    Raises
    ------
    ValueError
        If it is blank or a dot segment, which would address another resource.
    """
    str_code = str(code)
    if str_code.strip() in _SET_UNSAFE_CODES:
        raise ValueError(f"an identifier cannot be {str_code!r}")
    return quote(str_code, safe="")


@type_checker
def _require_open(session: LineSession) -> None:
    """Refuse a call after the session ended.

    Parameters
    ----------
    session : LineSession
        The session.

    Raises
    ------
    AuthenticationError
        If it has no token.
    """
    if not session.access_token:
        raise AuthenticationError("the LINE session is closed")


@type_checker
def _renew_if_expiring(session: LineSession) -> None:
    """Replace the tokens shortly before the access token expires.

    Parameters
    ----------
    session : LineSession
        An open session.
    """
    if time.monotonic() >= session.expires_at - _FLOAT_RENEW_MARGIN:
        _store_tokens(
            session,
            str_header_path="/v1.0/token/authorization",
            dict_grant={"grant_type": "refresh_token", "refresh_token": session.refresh_token},
        )


@type_checker
def _store_tokens(
    session: LineSession, *, str_header_path: str, dict_grant: Mapping[str, str]
) -> None:
    """Run the two steps that give tokens, and keep them.

    Parameters
    ----------
    session : LineSession
        The session to fill.
    str_header_path : str
        Path that gives the ``Basic`` header of this grant.
    dict_grant : Mapping[str, str]
        Form fields of this grant.
    """
    obj_header = request_json(
        "GET", str_url=f"{session.base_url}{str_header_path}", float_timeout=session.timeout
    )
    str_header = _token_text(obj_header, str_name="header")
    float_asked = time.monotonic()
    obj_tokens = _post_token(
        session,
        str_header=str_header,
        dict_form={
            **dict_grant,
            "brokerCode": session.participant_code,
            "categoryCode": session.category_code,
        },
    )
    str_access = _token_text(obj_tokens, str_name="access_token")
    str_refresh = _token_text(obj_tokens, str_name="refresh_token")
    session.expires_at = float_asked + _lifetime(obj_tokens)
    session.access_token, session.refresh_token = str_access, str_refresh


@type_checker
def _post_token(session: LineSession, *, str_header: str, dict_form: Mapping[str, str]) -> object:
    """Ask for tokens, keeping B3's text out of the error.

    Parameters
    ----------
    session : LineSession
        The session.
    str_header : str
        ``Basic`` header value.
    dict_form : Mapping[str, str]
        Form body.

    Returns
    -------
    object
        The parsed answer.

    Raises
    ------
    AuthenticationError
        If B3 refuses the credentials.
    RequestError
        If the call fails in another way.
    """
    str_url = f"{session.base_url}/oauth/token"
    try:
        return request_json(
            "POST",
            str_url=str_url,
            float_timeout=session.timeout,
            dict_headers={"Authorization": f"Basic {str_header}"},
            dict_form=dict_form,
        )
    except RequestError as err:
        cls_error = AuthenticationError if err.status in _SET_REFUSED_LOGIN else RequestError
        raise cls_error(
            f"POST {str_url}: {err.status or 'no answer'} (B3's text is left out, because it can "
            "repeat the credentials)",
            status=err.status,
        ) from None


@type_checker
def _token_text(obj_answer: object, *, str_name: str) -> str:
    """Return one text of a token answer.

    Parameters
    ----------
    obj_answer : object
        The parsed answer.
    str_name : str
        Name of the field.

    Returns
    -------
    str
        The text.

    Raises
    ------
    RequestError
        If it is missing or empty.
    """
    obj_value = obj_answer.get(str_name) if isinstance(obj_answer, dict) else None
    if not (isinstance(obj_value, str) and obj_value):
        raise RequestError(f"{str_name}: missing from B3's token answer")
    return obj_value


@type_checker
def _lifetime(obj_answer: object) -> int:
    """Return the seconds the access token lasts.

    Parameters
    ----------
    obj_answer : object
        The parsed token answer.

    Returns
    -------
    int
        ``expires_in``.

    Raises
    ------
    RequestError
        If it is not a whole number.
    """
    obj_value = obj_answer.get("expires_in") if isinstance(obj_answer, dict) else None
    if type(obj_value) is not int:
        raise RequestError("expires_in: missing from B3's token answer")
    return obj_value


@type_checker
def _expect(obj_answer: object, *, cls_type: type[_T], str_path: str) -> _T:
    """Return an answer whose top level has the expected shape.

    Parameters
    ----------
    obj_answer : object
        The parsed answer.
    cls_type : type[_T]
        ``list`` or ``dict``.
    str_path : str
        Path of the call, for the message.

    Returns
    -------
    _T
        The same answer.

    Raises
    ------
    RequestError
        If the shape is another one.
    """
    if not isinstance(obj_answer, cls_type):
        raise RequestError(f"{str_path}: B3's answer is not a {cls_type.__name__}")
    return obj_answer
