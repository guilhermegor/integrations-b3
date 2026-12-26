"""Tests of ``line_b3.trader``: the exact request of each function and its answer."""

from collections.abc import Callable
from decimal import Decimal
import re

import pytest
import responses

from integrations_b3.errors import RequestError
from integrations_b3.line_b3._transport import LineSession
from integrations_b3.line_b3.trader import (
    delete_trader_forward_balance,
    delete_trader_limits,
    delete_trader_markets,
    delete_trader_spxi,
    fetch_trader,
    fetch_trader_codes,
    fetch_trader_forward_balance,
    fetch_trader_limits,
    fetch_trader_markets,
    fetch_trader_spxi,
    fetch_traders,
    register_trader,
    register_trader_forward_balance,
    register_trader_limits,
    register_trader_markets,
    register_trader_spxi,
)


_STR_BASE = "https://api.line.trd.cert.bvmfnet.com.br/api"
_RE_ANY = re.compile(r".*")


@pytest.mark.parametrize(
    ("fn_call", "dict_kwargs", "str_method", "str_path", "bytes_body", "str_answer"),
    [
        (
            fetch_traders,
            {"filters": {"k": "v w"}},
            "GET",
            "/v1.0/operationsProfessionalParticipant?k=v+w",
            None,
            "[]",
        ),
        (
            fetch_trader_codes,
            {"filters": {"k": "v w"}},
            "GET",
            "/v1.0/operationsProfessionalParticipant/code?k=v+w",
            None,
            "[]",
        ),
        (
            fetch_trader,
            {"trader_id": "a/b 1"},
            "GET",
            "/v1.0/operationsProfessionalParticipant/a%2Fb%201",
            None,
            "{}",
        ),
        (
            register_trader,
            {"trader_id": "a/b 1", "body": [{"value": Decimal("10.50")}]},
            "POST",
            "/v1.0/operationsProfessionalParticipant/a%2Fb%201",
            b'[{"value": 10.50}]',
            "",
        ),
        (
            fetch_trader_limits,
            {"trader_id": "a/b 1"},
            "GET",
            "/v1.0/operationsProfessionalParticipant/a%2Fb%201/lmt",
            None,
            "[]",
        ),
        (
            register_trader_limits,
            {"trader_id": "a/b 1", "body": [{"value": Decimal("10.50")}]},
            "POST",
            "/v1.0/operationsProfessionalParticipant/a%2Fb%201/lmt",
            b'[{"value": 10.50}]',
            "",
        ),
        (
            delete_trader_limits,
            {"trader_id": "a/b 1"},
            "DELETE",
            "/v1.0/operationsProfessionalParticipant/a%2Fb%201/lmt",
            None,
            "",
        ),
        (
            fetch_trader_markets,
            {"trader_id": "a/b 1"},
            "GET",
            "/v1.0/operationsProfessionalParticipant/a%2Fb%201/lmt/mkta",
            None,
            "[]",
        ),
        (
            register_trader_markets,
            {"trader_id": "a/b 1", "body": [{"value": Decimal("10.50")}]},
            "POST",
            "/v1.0/operationsProfessionalParticipant/a%2Fb%201/lmt/mkta",
            b'[{"value": 10.50}]',
            "",
        ),
        (
            delete_trader_markets,
            {"trader_id": "a/b 1"},
            "DELETE",
            "/v1.0/operationsProfessionalParticipant/a%2Fb%201/lmt/mkta",
            None,
            "",
        ),
        (
            fetch_trader_spxi,
            {"trader_id": "a/b 1"},
            "GET",
            "/v1.0/operationsProfessionalParticipant/a%2Fb%201/lmt/spxi",
            None,
            "[]",
        ),
        (
            register_trader_spxi,
            {"trader_id": "a/b 1", "body": [{"value": Decimal("10.50")}]},
            "POST",
            "/v1.0/operationsProfessionalParticipant/a%2Fb%201/lmt/spxi",
            b'[{"value": 10.50}]',
            "",
        ),
        (
            delete_trader_spxi,
            {"trader_id": "a/b 1", "body": [{"value": Decimal("10.50")}]},
            "DELETE",
            "/v1.0/operationsProfessionalParticipant/a%2Fb%201/lmt/spxi",
            b'[{"value": 10.50}]',
            "",
        ),
        (
            fetch_trader_forward_balance,
            {"trader_id": "a/b 1"},
            "GET",
            "/v1.0/operationsProfessionalParticipant/a%2Fb%201/lmt/std",
            None,
            "[]",
        ),
        (
            register_trader_forward_balance,
            {"trader_id": "a/b 1", "body": [{"value": Decimal("10.50")}]},
            "POST",
            "/v1.0/operationsProfessionalParticipant/a%2Fb%201/lmt/std",
            b'[{"value": 10.50}]',
            "",
        ),
        (
            delete_trader_forward_balance,
            {"trader_id": "a/b 1"},
            "DELETE",
            "/v1.0/operationsProfessionalParticipant/a%2Fb%201/lmt/std",
            None,
            "",
        ),
    ],
)
@responses.activate
def test_trader_function_sends_the_request_of_its_endpoint(  # noqa: PLR0913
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
        (fetch_traders, {"filters": {"k": "v w"}}, "{}"),
        (fetch_trader_codes, {"filters": {"k": "v w"}}, "{}"),
        (fetch_trader, {"trader_id": "a/b 1"}, "[]"),
        (fetch_trader_limits, {"trader_id": "a/b 1"}, "{}"),
        (fetch_trader_markets, {"trader_id": "a/b 1"}, "{}"),
        (fetch_trader_spxi, {"trader_id": "a/b 1"}, "{}"),
        (fetch_trader_forward_balance, {"trader_id": "a/b 1"}, "{}"),
    ],
)
@responses.activate
def test_trader_query_answered_in_another_shape_raises(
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
        lambda session, str_code: fetch_trader(session, **{"trader_id": str_code}),
        lambda session, str_code: register_trader(session, **{"trader_id": str_code, "body": {}}),
        lambda session, str_code: fetch_trader_limits(session, **{"trader_id": str_code}),
        lambda session, str_code: register_trader_limits(
            session, **{"trader_id": str_code, "body": {}}
        ),
        lambda session, str_code: delete_trader_limits(session, **{"trader_id": str_code}),
        lambda session, str_code: fetch_trader_markets(session, **{"trader_id": str_code}),
        lambda session, str_code: register_trader_markets(
            session, **{"trader_id": str_code, "body": {}}
        ),
        lambda session, str_code: delete_trader_markets(session, **{"trader_id": str_code}),
        lambda session, str_code: fetch_trader_spxi(session, **{"trader_id": str_code}),
        lambda session, str_code: register_trader_spxi(
            session, **{"trader_id": str_code, "body": {}}
        ),
        lambda session, str_code: delete_trader_spxi(
            session, **{"trader_id": str_code, "body": {}}
        ),
        lambda session, str_code: fetch_trader_forward_balance(session, **{"trader_id": str_code}),
        lambda session, str_code: register_trader_forward_balance(
            session, **{"trader_id": str_code, "body": {}}
        ),
        lambda session, str_code: delete_trader_forward_balance(
            session, **{"trader_id": str_code}
        ),
    ],
)
def test_trader_unsafe_identifier_raises_before_any_call(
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
