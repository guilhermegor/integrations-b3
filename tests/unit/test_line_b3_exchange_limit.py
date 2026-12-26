"""Tests of ``line_b3.exchange_limit``: the exact request of each function and its answer."""

from collections.abc import Callable
import re

import pytest
import responses

from integrations_b3.errors import RequestError
from integrations_b3.line_b3._transport import LineSession
from integrations_b3.line_b3.exchange_limit import (
    fetch_authorized_market_groups,
    fetch_exchange_limits,
    fetch_group_instruments,
)


_STR_BASE = "https://api.line.trd.cert.bvmfnet.com.br/api"
_RE_ANY = re.compile(r".*")


@pytest.mark.parametrize(
    ("fn_call", "dict_kwargs", "str_method", "str_path", "bytes_body", "str_answer"),
    [
        (fetch_exchange_limits, {}, "GET", "/v1.0/exchangeLimits/spxi/0001", None, "[]"),
        (
            fetch_authorized_market_groups,
            {},
            "GET",
            "/v1.0/exchangeLimits/autorizedMarkets",
            None,
            "[]",
        ),
        (
            fetch_group_instruments,
            {"group_id": 7},
            "POST",
            "/v1.0/exchangeLimits/findInstruments",
            b'{"authorizedMarketGroupId": 7, "isLimitSetted": "true"}',
            "[]",
        ),
    ],
)
@responses.activate
def test_exchange_limit_function_sends_the_request_of_its_endpoint(  # noqa: PLR0913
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
        (fetch_exchange_limits, {}, "{}"),
        (fetch_authorized_market_groups, {}, "{}"),
        (fetch_group_instruments, {"group_id": 7}, "{}"),
    ],
)
@responses.activate
def test_exchange_limit_query_answered_in_another_shape_raises(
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
