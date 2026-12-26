"""Tests of ``line_b3.document``: the exact request of each function and its answer."""

from collections.abc import Callable
from decimal import Decimal
import re

import pytest
import responses

from integrations_b3.errors import RequestError
from integrations_b3.line_b3._transport import LineSession
from integrations_b3.line_b3.document import (
    delete_document_forward_balance,
    delete_document_limits,
    delete_document_markets,
    delete_document_spxi,
    fetch_document,
    fetch_document_forward_balance,
    fetch_document_limits,
    fetch_document_markets,
    fetch_document_spxi,
    fetch_documents,
    register_document_forward_balance,
    register_document_limits,
    register_document_markets,
    register_document_spxi,
    set_document_blocked,
    update_document,
)


_STR_BASE = "https://api.line.trd.cert.bvmfnet.com.br/api"
_RE_ANY = re.compile(r".*")


@pytest.mark.parametrize(
    ("fn_call", "dict_kwargs", "str_method", "str_path", "bytes_body", "str_answer"),
    [
        (fetch_documents, {"filters": {"k": "v w"}}, "GET", "/v1.0/document?k=v+w", None, "[]"),
        (fetch_document, {"document_id": "a/b 1"}, "GET", "/v1.0/document/a%2Fb%201", None, "{}"),
        (
            update_document,
            {"document_id": "a/b 1", "body": [{"value": Decimal("10.50")}]},
            "POST",
            "/v1.0/document/a%2Fb%201",
            b'[{"value": 10.50}]',
            "",
        ),
        (
            fetch_document_limits,
            {"document_id": "a/b 1"},
            "GET",
            "/v1.0/document/a%2Fb%201/lmt",
            None,
            "[]",
        ),
        (
            register_document_limits,
            {"document_id": "a/b 1", "body": [{"value": Decimal("10.50")}]},
            "POST",
            "/v1.0/document/a%2Fb%201/lmt",
            b'[{"value": 10.50}]',
            "",
        ),
        (
            delete_document_limits,
            {"document_id": "a/b 1"},
            "DELETE",
            "/v1.0/document/a%2Fb%201/lmt",
            None,
            "",
        ),
        (
            fetch_document_markets,
            {"document_id": "a/b 1"},
            "GET",
            "/v1.0/document/a%2Fb%201/lmt/mkta",
            None,
            "[]",
        ),
        (
            register_document_markets,
            {"document_id": "a/b 1", "body": [{"value": Decimal("10.50")}]},
            "POST",
            "/v1.0/document/a%2Fb%201/lmt/mkta",
            b'[{"value": 10.50}]',
            "",
        ),
        (
            delete_document_markets,
            {"document_id": "a/b 1"},
            "DELETE",
            "/v1.0/document/a%2Fb%201/lmt/mkta",
            None,
            "",
        ),
        (
            fetch_document_spxi,
            {"document_id": "a/b 1"},
            "GET",
            "/v1.0/document/a%2Fb%201/lmt/spxi",
            None,
            "[]",
        ),
        (
            register_document_spxi,
            {"document_id": "a/b 1", "body": [{"value": Decimal("10.50")}]},
            "POST",
            "/v1.0/document/a%2Fb%201/lmt/spxi",
            b'[{"value": 10.50}]',
            "",
        ),
        (
            delete_document_spxi,
            {"document_id": "a/b 1", "body": [{"value": Decimal("10.50")}]},
            "DELETE",
            "/v1.0/document/a%2Fb%201/lmt/spxi",
            b'[{"value": 10.50}]',
            "",
        ),
        (
            fetch_document_forward_balance,
            {"document_id": "a/b 1"},
            "GET",
            "/v1.0/document/a%2Fb%201/lmt/std",
            None,
            "[]",
        ),
        (
            register_document_forward_balance,
            {"document_id": "a/b 1", "body": [{"value": Decimal("10.50")}]},
            "POST",
            "/v1.0/document/a%2Fb%201/lmt/std",
            b'[{"value": 10.50}]',
            "",
        ),
        (
            delete_document_forward_balance,
            {"document_id": "a/b 1"},
            "DELETE",
            "/v1.0/document/a%2Fb%201/lmt/std",
            None,
            "",
        ),
    ],
)
@responses.activate
def test_document_function_sends_the_request_of_its_endpoint(  # noqa: PLR0913
    *,
    line_session: LineSession,
    fn_call: Callable[..., object],
    dict_kwargs: dict[str, object],
    str_method: str,
    str_path: str,
    bytes_body: bytes | None,
    str_answer: str,
) -> None:
    """Method, URL, token and body are the ones of the endpoint.

    Parameters
    ----------
    line_session : LineSession
        An open session.
    fn_call : Callable[..., object]
        Function under test.
    dict_kwargs : dict[str, object]
        Its keyword arguments.
    str_method : str
        HTTP method expected.
    str_path : str
        Path and query expected.
    bytes_body : bytes | None
        Body expected.
    str_answer : str
        What the fake B3 answers.
    """
    responses.add(str_method, _RE_ANY, body=str_answer)
    fn_call(line_session, **dict_kwargs)
    cls_request = responses.calls[0].request
    assert (
        cls_request.method,
        cls_request.url,
        cls_request.headers["Authorization"],
        cls_request.body,
    ) == (str_method, f"{_STR_BASE}{str_path}", "Bearer dummy-access", bytes_body)


@pytest.mark.parametrize(
    ("fn_call", "dict_kwargs", "str_answer"),
    [
        (fetch_documents, {"filters": {"k": "v w"}}, "{}"),
        (fetch_document, {"document_id": "a/b 1"}, "[]"),
        (fetch_document_limits, {"document_id": "a/b 1"}, "{}"),
        (fetch_document_markets, {"document_id": "a/b 1"}, "{}"),
        (fetch_document_spxi, {"document_id": "a/b 1"}, "{}"),
        (fetch_document_forward_balance, {"document_id": "a/b 1"}, "{}"),
    ],
)
@responses.activate
def test_document_query_answered_in_another_shape_raises(
    *,
    line_session: LineSession,
    fn_call: Callable[..., object],
    dict_kwargs: dict[str, object],
    str_answer: str,
) -> None:
    """A changed shape is an error, never data.

    Parameters
    ----------
    line_session : LineSession
        An open session.
    fn_call : Callable[..., object]
        Function under test.
    dict_kwargs : dict[str, object]
        Its keyword arguments.
    str_answer : str
        An answer of the other shape.
    """
    responses.add(responses.GET, _RE_ANY, body=str_answer)
    responses.add(responses.POST, _RE_ANY, body=str_answer)
    with pytest.raises(RequestError, match="answer is not a"):
        fn_call(line_session, **dict_kwargs)


@pytest.mark.parametrize("str_code", ["", " ", ".", ".."])
@pytest.mark.parametrize(
    "fn_call",
    [
        lambda session, str_code: fetch_document(session, **{"document_id": str_code}),
        lambda session, str_code: update_document(
            session, **{"document_id": str_code, "body": {}}
        ),
        lambda session, str_code: fetch_document_limits(session, **{"document_id": str_code}),
        lambda session, str_code: register_document_limits(
            session, **{"document_id": str_code, "body": {}}
        ),
        lambda session, str_code: delete_document_limits(session, **{"document_id": str_code}),
        lambda session, str_code: fetch_document_markets(session, **{"document_id": str_code}),
        lambda session, str_code: register_document_markets(
            session, **{"document_id": str_code, "body": {}}
        ),
        lambda session, str_code: delete_document_markets(session, **{"document_id": str_code}),
        lambda session, str_code: fetch_document_spxi(session, **{"document_id": str_code}),
        lambda session, str_code: register_document_spxi(
            session, **{"document_id": str_code, "body": {}}
        ),
        lambda session, str_code: delete_document_spxi(
            session, **{"document_id": str_code, "body": {}}
        ),
        lambda session, str_code: fetch_document_forward_balance(
            session, **{"document_id": str_code}
        ),
        lambda session, str_code: register_document_forward_balance(
            session, **{"document_id": str_code, "body": {}}
        ),
        lambda session, str_code: delete_document_forward_balance(
            session, **{"document_id": str_code}
        ),
    ],
)
def test_document_unsafe_identifier_raises_before_any_call(
    *, line_session: LineSession, fn_call: Callable[..., object], str_code: str
) -> None:
    """An identifier that would address another resource is never sent.

    Parameters
    ----------
    line_session : LineSession
        An open session.
    fn_call : Callable[..., object]
        Calls the function with the identifier.
    str_code : str
        The identifier.
    """
    with pytest.raises(ValueError, match="identifier cannot be"):
        fn_call(line_session, str_code)


@pytest.mark.parametrize(
    ("is_blocked", "bytes_body"),
    [
        (True, b'{"id": "a/b 1", "isBlocked": true}'),
        (False, b'{"id": "a/b 1", "isBlocked": false}'),
    ],
)
@responses.activate
def test_set_document_blocked_sends_the_flag_in_the_body(
    *, line_session: LineSession, is_blocked: bool, bytes_body: bytes
) -> None:
    """Blocking and unblocking post the same call with the flag given.

    Parameters
    ----------
    line_session : LineSession
        An open session.
    is_blocked : bool
        The flag.
    bytes_body : bytes
        Body expected.
    """
    responses.add(responses.POST, _RE_ANY, body="")
    set_document_blocked(line_session, document_id="a/b 1", is_blocked=is_blocked)
    cls_request = responses.calls[0].request
    assert (cls_request.url, cls_request.body) == (
        f"{_STR_BASE}/v1.0/document/a%2Fb%201",
        bytes_body,
    )


@pytest.mark.parametrize("str_code", ["", " ", ".", ".."])
def test_set_document_blocked_unsafe_identifier_raises(
    *, line_session: LineSession, str_code: str
) -> None:
    """A blank identifier is never sent.

    Parameters
    ----------
    line_session : LineSession
        An open session.
    str_code : str
        The identifier.
    """
    with pytest.raises(ValueError, match="identifier cannot be"):
        set_document_blocked(line_session, document_id=str_code, is_blocked=True)
