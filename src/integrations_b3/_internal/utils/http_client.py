"""HTTP seam: the only module that talks to ``requests``.

TLS is always verified, nothing is retried, and an answer outside 2xx is an error. Amounts are
read as ``Decimal`` straight from the JSON text, and a ``Decimal`` is written to it digit by
digit, so no value passes through a float.
"""

from __future__ import annotations

from collections.abc import Mapping
from decimal import Decimal
from functools import partial, reduce
from http import HTTPStatus
import json
import re
from urllib.parse import quote
from uuid import uuid4

import requests

from integrations_b3._internal.utils.typing import type_checker
from integrations_b3.errors import AuthenticationError, RequestError


_SET_AUTH_STATUS = frozenset({HTTPStatus.UNAUTHORIZED, HTTPStatus.FORBIDDEN})
_INT_MESSAGE_LIMIT = 300
INT_EXPONENT_LIMIT = 50
_RANGE_SUCCESS = range(200, 300)


@type_checker
def request_json(  # noqa: PLR0913 -- one keyword per part of an HTTP request
    str_method: str,
    *,
    str_url: str,
    float_timeout: float,
    dict_headers: Mapping[str, str] | None = None,
    dict_params: Mapping[str, str] | None = None,
    dict_form: Mapping[str, str] | None = None,
    json_body: object = None,
    tuple_secrets: tuple[str, ...] = (),
    tuple_cert: tuple[str, str] | None = None,
) -> object:
    """Send one request and return its JSON body.

    Parameters
    ----------
    str_method : str
        HTTP method.
    str_url : str
        Full URL.
    float_timeout : float
        Seconds to wait for the connection, and again for each read.
    dict_headers : Mapping[str, str] or None, optional
        Headers besides ``Accept``.
    dict_params : Mapping[str, str] or None, optional
        Query string.
    dict_form : Mapping[str, str] or None, optional
        Form body.
    json_body : object, optional
        JSON body; ``None`` sends none. A ``Decimal`` in it is written as a number with the
        same digits.
    tuple_secrets : tuple of str, optional
        Non-empty texts that are masked when B3's refusal quotes them.
    tuple_cert : tuple of (str, str) or None, optional
        Paths of the client certificate and of its key, for mutual TLS. The server is verified
        either way.

    Returns
    -------
    object
        The parsed body, with every decimal number as ``Decimal``; ``None`` when it is empty.

    Raises
    ------
    AuthenticationError
        If the answer is 401 or 403.
    RequestError
        If there is no answer, the status is another refusal, or the body is not JSON.
    TypeError
        If the body holds a value JSON cannot take, such as a ``Decimal`` that is not finite
        or has an exponent beyond 50.
    """
    dict_content, obj_data = _encode_body(dict_form, json_body=json_body)
    try:
        cls_response = requests.request(
            str_method,
            str_url,
            headers={"Accept": "application/json", **dict_content, **(dict_headers or {})},
            params=dict_params,
            data=obj_data,
            timeout=float_timeout,
            allow_redirects=False,
            auth=_no_ambient_auth,
            cert=tuple_cert,
        )
    except requests.RequestException as err:
        raise RequestError(f"{str_method} {str_url}: {type(err).__name__}") from None
    _require_success(cls_response, str_call=f"{str_method} {str_url}", tuple_secrets=tuple_secrets)
    return _parse_json(cls_response, str_call=f"{str_method} {str_url}")


@type_checker
def _encode_body(
    dict_form: Mapping[str, str] | None, *, json_body: object
) -> tuple[dict[str, str], Mapping[str, str] | bytes | None]:
    """Return the content headers and the body to send.

    A ``Decimal`` is written between marks no caller can guess, whose quotes are then removed.

    Parameters
    ----------
    dict_form : Mapping[str, str] or None
        Form body.
    json_body : object
        JSON body, or ``None``.

    Returns
    -------
    tuple of (dict[str, str], Mapping[str, str] or bytes or None)
        The headers and the body.
    """
    if json_body is None:
        return {}, dict_form
    str_mark = uuid4().hex
    str_text = json.dumps(
        json_body, allow_nan=False, default=partial(_encode_extra, str_mark=str_mark)
    )
    str_body = re.sub(f'"{str_mark}([^"]*)"', r"\1", str_text)
    return {"Content-Type": "application/json"}, str_body.encode()


@type_checker
def _encode_extra(obj_value: object, *, str_mark: str) -> str | dict[object, object]:
    """Return what ``json`` writes for a type it does not know: a mapping or a ``Decimal``.

    Parameters
    ----------
    obj_value : object
        A value ``json`` cannot write by itself.
    str_mark : str
        Mark to put before the digits of a ``Decimal``.

    Returns
    -------
    str or dict[object, object]
        The mapping as a ``dict``, or the marked digits.
    """
    if isinstance(obj_value, Mapping):
        return dict(obj_value)
    return _mark_decimal(obj_value, str_mark=str_mark)


@type_checker
def _mark_decimal(obj_value: object, *, str_mark: str) -> str:
    """Return the marked text of a ``Decimal``.

    Parameters
    ----------
    obj_value : object
        The value.
    str_mark : str
        Mark to put before the digits.

    Returns
    -------
    str
        The mark and the digits, without an exponent.

    Raises
    ------
    TypeError
        If the value is of another type, or a ``Decimal`` that is not finite or whose exponent
        would write a text of unbounded size.
    """
    if not (
        isinstance(obj_value, Decimal)
        and obj_value.is_finite()
        and abs(int(obj_value.as_tuple().exponent)) <= INT_EXPONENT_LIMIT
    ):
        raise TypeError(f"a JSON body cannot hold this {type(obj_value).__name__}")
    return f"{str_mark}{obj_value:f}"


@type_checker
def _no_ambient_auth(cls_request: requests.PreparedRequest) -> requests.PreparedRequest:
    """Send the request as built, so that ``requests`` does not read a ``.netrc`` file.

    Parameters
    ----------
    cls_request : requests.PreparedRequest
        The request about to be sent.

    Returns
    -------
    requests.PreparedRequest
        The same request.
    """
    return cls_request


@type_checker
def _require_success(
    cls_response: requests.Response, *, str_call: str, tuple_secrets: tuple[str, ...]
) -> None:
    """Raise the error that matches a refused answer.

    Parameters
    ----------
    cls_response : requests.Response
        The answer.
    str_call : str
        Method and URL, for the message.
    tuple_secrets : tuple of str
        Texts to mask in the quoted answer, before it is cut, so no part of one is left. Each
        is also masked as JSON and as a URL would write it.

    Raises
    ------
    AuthenticationError
        If the status is 401 or 403.
    RequestError
        If the status is another refusal.
    """
    if cls_response.status_code in _RANGE_SUCCESS:
        return
    int_status = cls_response.status_code
    cls_error = {True: AuthenticationError, False: RequestError}[int_status in _SET_AUTH_STATUS]
    str_masked = reduce(
        lambda str_text, str_secret: str_text.replace(str_secret, "***"),
        [
            str_form
            for str_secret in sorted(tuple_secrets, key=len, reverse=True)
            for str_form in (str_secret, json.dumps(str_secret)[1:-1], quote(str_secret, safe=""))
        ],
        cls_response.text.strip(),
    )
    str_detail = str_masked[:_INT_MESSAGE_LIMIT]
    raise cls_error(f"{str_call}: {int_status} {str_detail}", status=int_status)


@type_checker
def _parse_json(cls_response: requests.Response, *, str_call: str) -> object:
    """Return the JSON body, ``None`` when the body is empty.

    Parameters
    ----------
    cls_response : requests.Response
        The answer.
    str_call : str
        Method and URL, for the message.

    Returns
    -------
    object
        The parsed body.

    Raises
    ------
    RequestError
        If the body is not JSON.
    """
    try:
        return json.loads(cls_response.text or "null", parse_float=Decimal)
    except (ValueError, ArithmeticError):
        raise RequestError(
            f"{str_call}: the answer is not JSON", status=cls_response.status_code
        ) from None
