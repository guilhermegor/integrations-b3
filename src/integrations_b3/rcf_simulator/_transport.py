"""The session state and every call made with it: the token, the pages and the status checks.

References
----------
.. [1] B3. *Manual Webservice, API RCF (Risco de Capital de Fundo)*, version 1.0, January 2025,
   sections 2.5 and 3.1, p. 9-27.
   https://www.b3.com.br/lumis/portal/file/fileDownload.jsp?fileId=8AE490CA93CEEB9201953D2DD6962A0F
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from http import HTTPStatus

from integrations_b3._internal.utils.http_client import request_json
from integrations_b3._internal.utils.typing import TypeChecker, type_checker
from integrations_b3.errors import AuthenticationError, RequestError, SimulationError
from integrations_b3.rcf_simulator._codec import _object, _read, _read_all, _require, _text


_INT_STATUS_OK = 0
_INT_MESSAGE_LIMIT = 300
_SET_REFUSED_LOGIN = frozenset(
    {HTTPStatus.BAD_REQUEST, HTTPStatus.UNAUTHORIZED, HTTPStatus.FORBIDDEN}
)


@dataclass
class RcfSession(metaclass=TypeChecker):
    """A logged-in session; pass it on, do not build it.

    Attributes
    ----------
    base_url : str
        Address of the API, ending in ``/v2``.
    certificate : tuple of (str, str)
        Paths of the certificate and of its key.
    timeout : float
        Seconds to wait for each part of an answer.
    access_token : str
        Bearer token, empty once the session is closed. Left out of ``repr``.
    """

    base_url: str
    certificate: tuple[str, str]
    timeout: float
    access_token: str = field(default="", repr=False)


@dataclass(frozen=True)
class _Query(metaclass=TypeChecker):
    """One paged ``GET``.

    Attributes
    ----------
    str_route : str
        Path after ``/v2`` as the errors name it.
    str_records : str
        Name of the paged list inside ``data``.
    str_path : str
        Path to call, which differs from the route when it has a token in it.
    dict_params : Mapping[str, str]
        Query string besides ``Page``.
    """

    str_route: str
    str_records: str
    str_path: str
    dict_params: Mapping[str, str]


@dataclass(frozen=True)
class _Page(metaclass=TypeChecker):
    """One page of an answer.

    Attributes
    ----------
    dict_head : dict[str, object]
        ``data`` without the paged list, the same on every page.
    int_pages : int
        ``meta.totalPages``.
    int_records : int
        ``meta.totalRecords``.
    list_records : list
        This page of the list.
    """

    dict_head: dict[str, object]
    int_pages: int
    int_records: int
    list_records: list[object]


@type_checker
def _cause(err: RequestError) -> str:
    """Return why a call failed, without B3's text, the URL or a token.

    Parameters
    ----------
    err : RequestError
        The error of the HTTP seam, which ends in the exception class or in the reason.

    Returns
    -------
    str
        The exception class when there was no answer, else the status, saying when the
        answer was not JSON.
    """
    str_message = str(err)
    if err.status is None:
        return str_message.rsplit(": ", 1)[-1]
    str_reason = " the answer is not JSON" if str_message.endswith("is not JSON") else ""
    return f"{err.status}{str_reason}"


@type_checker
def _request_token(session: RcfSession, *, str_url: str, dict_form: Mapping[str, str]) -> str:
    """Ask for the access token, keeping B3's text out of the error.

    Parameters
    ----------
    session : RcfSession
        The session.
    str_url : str
        Token URL.
    dict_form : Mapping[str, str]
        Form body.

    Returns
    -------
    str
        ``access_token``.

    Raises
    ------
    AuthenticationError
        If B3 refuses the credentials.
    RequestError
        If the call fails in another way.
    """
    try:
        obj_answer = request_json(
            "POST",
            str_url=str_url,
            float_timeout=session.timeout,
            dict_form=dict_form,
            tuple_cert=session.certificate,
        )
    except RequestError as err:
        cls_error = {True: AuthenticationError, False: RequestError}[
            err.status in _SET_REFUSED_LOGIN
        ]
        raise cls_error(f"POST {str_url}: {_cause(err)}", status=err.status) from None
    return _text(obj_answer, str_name="access_token", str_route=f"POST {str_url}")


@type_checker
def _require_open(session: RcfSession) -> None:
    """Refuse a call after the session ended.

    Parameters
    ----------
    session : RcfSession
        The session.

    Raises
    ------
    AuthenticationError
        If it has no token.
    """
    if not session.access_token:
        raise AuthenticationError("the RCF session is closed")


@type_checker
def _send(
    session: RcfSession,
    *,
    str_method: str,
    str_route: str,
    str_path: str,
    dict_params: Mapping[str, str] | None = None,
    json_body: object = None,
) -> object:
    """Send one call with the access token, once.

    An error names the route and the cause only, never B3's text or a token.

    Parameters
    ----------
    session : RcfSession
        An open session.
    str_method : str
        HTTP method.
    str_route : str
        Path after ``/v2`` as the errors name it.
    str_path : str
        Path to call.
    dict_params : Mapping[str, str] or None, optional
        Query string.
    json_body : object, optional
        JSON body.

    Returns
    -------
    object
        The parsed answer.

    Raises
    ------
    AuthenticationError
        If the session is closed or B3 refuses the token.
    RequestError
        If there is no answer, B3 refuses the call or the answer is not JSON.
    """
    _require_open(session)
    try:
        return request_json(
            str_method,
            str_url=f"{session.base_url}{str_path}",
            float_timeout=session.timeout,
            dict_headers={
                "Authorization": f"Bearer {session.access_token}",
                "Content-Type": "application/json",
            },
            dict_params=dict_params,
            json_body=json_body,
            tuple_cert=session.certificate,
        )
    except RequestError as err:
        raise type(err)(f"{str_method} {str_route}: {_cause(err)}", status=err.status) from None


@type_checker
def _fetch_pages(
    session: RcfSession,
    *,
    str_route: str,
    str_records: str,
    str_path: str | None = None,
    dict_params: Mapping[str, str] | None = None,
    is_counted: bool = True,
) -> tuple[dict[str, object], list[object]]:
    """Read every page of a query, from ``Page=1`` to ``meta.totalPages`` (p. 13).

    Parameters
    ----------
    session : RcfSession
        An open session.
    str_route : str
        Path after ``/v2`` as the errors name it.
    str_records : str
        Name of the paged list inside ``data``.
    str_path : str or None, optional
        Path to call, when the route has a token in it.
    dict_params : Mapping[str, str] or None, optional
        Query string besides ``Page``.
    is_counted : bool, optional
        Whether ``meta.totalRecords`` counts that list; the manual does not say what a record of
        the reference data is.

    Returns
    -------
    tuple of (dict[str, object], list[object])
        The rest of ``data``, the same on every page, and the whole list.

    Raises
    ------
    RequestError
        If a page is missing, empty before the last one, or disagrees with the first, or records
        come with no page total.
    SimulationError
        If a page reports an error status.
    """
    cls_query = _Query(str_route, str_records, str_path or str_route, dict_params or {})
    cls_first = _fetch_page(session, cls_query=cls_query, int_page=1)
    _require(
        cls_first.int_pages > 0 or not cls_first.list_records,
        str_message=f"{str_route}: records came with totalPages {cls_first.int_pages}",
    )
    list_records = list(cls_first.list_records)
    list_last = cls_first.list_records
    for int_page in range(2, cls_first.int_pages + 1):
        list_last = _fetch_next(
            session,
            cls_query=cls_query,
            int_page=int_page,
            cls_first=cls_first,
            list_last=list_last,
        )
        list_records += list_last
    _require(
        not is_counted or len(list_records) == cls_first.int_records,
        str_message=f"{str_route}: {len(list_records)} of {cls_first.int_records} records came",
    )
    _require(is_counted or bool(list_last), str_message=f"{str_route}: the last page is empty")
    return cls_first.dict_head, list_records


@type_checker
def _fetch_next(
    session: RcfSession,
    *,
    cls_query: _Query,
    int_page: int,
    cls_first: _Page,
    list_last: list[object],
) -> list[object]:
    """Fetch a page after the first, refused when it does not continue the first.

    Parameters
    ----------
    session : RcfSession
        An open session.
    cls_query : _Query
        The query.
    int_page : int
        Page number.
    cls_first : _Page
        The first page.
    list_last : list[object]
        Records of the page before this one.

    Returns
    -------
    list[object]
        Records of this page.
    """
    _require(
        bool(list_last),
        str_message=f"{cls_query.str_route}: page {int_page - 1} is empty before the last one",
    )
    cls_page = _fetch_page(session, cls_query=cls_query, int_page=int_page)
    _require(
        (cls_page.dict_head, cls_page.int_pages, cls_page.int_records)
        == (cls_first.dict_head, cls_first.int_pages, cls_first.int_records),
        str_message=f"{cls_query.str_route}: the answer changed between pages",
    )
    return cls_page.list_records


@type_checker
def _fetch_page(session: RcfSession, *, cls_query: _Query, int_page: int) -> _Page:
    """Fetch and split one page.

    Parameters
    ----------
    session : RcfSession
        An open session.
    cls_query : _Query
        The query.
    int_page : int
        Page number, from 1.

    Returns
    -------
    _Page
        The page.

    Raises
    ------
    SimulationError
        If the page reports an error status, checked before the list is asked for.
    """
    str_route = cls_query.str_route
    obj_answer = _send(
        session,
        str_method="GET",
        str_route=str_route,
        str_path=cls_query.str_path,
        dict_params={**cls_query.dict_params, "Page": str(int_page)},
    )
    dict_data = dict(_object(obj_answer, str_name="data", str_route=str_route))
    if "status" in dict_data:
        _require_ok_status(dict_data, str_route=str_route)
    dict_meta = _object(obj_answer, str_name="meta", str_route=str_route)
    list_records = _read(
        list,
        obj_value=dict_data.pop(cls_query.str_records, None),
        str_name=f"{str_route}: {cls_query.str_records}",
    )
    return _Page(
        dict_head=dict_data,
        int_pages=_read(int, obj_value=dict_meta.get("totalPages"), str_name=str_route),
        int_records=_read(int, obj_value=dict_meta.get("totalRecords"), str_name=str_route),
        list_records=list_records,
    )


@type_checker
def _require_ok_status(dict_data: Mapping[str, object], *, str_route: str) -> tuple[str, ...]:
    """Refuse a result B3 marks as not calculated (manual, section 3.1.6, p. 24).

    The manual lists no codes. ``requestStatus`` ``0`` is success even with a message, as in the
    manual's own example: refusing it would lose a result the caller paid for.

    Parameters
    ----------
    dict_data : Mapping[str, object]
        The ``data`` object, which has ``status``.
    str_route : str
        Route, for the messages.

    Returns
    -------
    tuple of str
        ``messageStatus``, empty when B3 sends none.

    Raises
    ------
    RequestError
        If ``status`` is missing or in another format.
    SimulationError
        If it reports an error.
    """
    dict_status = _object(dict_data, str_name="status", str_route=str_route)
    int_code = _read(int, obj_value=dict_status.get("requestStatus"), str_name=str_route)
    tuple_messages = _read_all(
        str, obj_value=dict_status.get("messageStatus") or [], str_name=str_route
    )
    if int_code != _INT_STATUS_OK:
        str_messages = "; ".join(tuple_messages)[:_INT_MESSAGE_LIMIT]
        raise SimulationError(f"requestStatus {int_code}: {str_messages}")
    return tuple_messages
