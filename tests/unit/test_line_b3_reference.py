"""Tests of ``line_b3.reference``: the exact request of each function and its refusals."""

from collections.abc import Callable
import re

import pytest
import responses

from integrations_b3.errors import RequestError
from integrations_b3.line_b3 import LineSession
from integrations_b3.line_b3.reference import (
    fetch_authorized_markets,
    fetch_entity_types,
    fetch_find_instruments,
    fetch_instruments,
    fetch_irmkt,
    fetch_maturities,
    fetch_metric_types,
    fetch_participant,
    fetch_participants,
    fetch_profile_types,
    fetch_spxi,
    fetch_spxi_instruments,
    fetch_symbol,
    fetch_symbols,
    fetch_terms,
    fetch_tmox_instruments,
    fetch_user,
)


_STR_BASE = "https://api.line.trd.cert.bvmfnet.com.br/api"
_RE_ANY = re.compile(r".*")


@pytest.mark.parametrize(
    (
        "fn_call",
        "dict_kwargs",
        "str_method",
        "str_path",
        "bytes_body",
        "str_content",
        "str_answer",
    ),
    [
        (
            fetch_authorized_markets,
            {},
            "GET",
            "/v1.0/exchangeLimits/autorizedMarkets",
            None,
            None,
            "[]",
        ),
        (fetch_maturities, {}, "GET", "/v1.0/exchangeLimits/maturities", None, None, "[]"),
        (fetch_instruments, {}, "GET", "/v1.0/exchangeLimits/instruments", None, None, "[]"),
        (
            fetch_spxi_instruments,
            {"symbol": "XXXX"},
            "GET",
            "/v1.0/exchangeLimits/lmt/spxi/instruments",
            (b'{"symbol": "XXXX"}'),
            "application/json",
            "[]",
        ),
        (
            fetch_tmox_instruments,
            {"symbol": "XXXX"},
            "GET",
            "/v1.0/exchangeLimits/lmt/tmox/instruments",
            (b'{"symbol": "XXXX"}'),
            "application/json",
            "[]",
        ),
        (
            fetch_terms,
            {"symbol": "XXXX"},
            "GET",
            "/v1.0/exchangeLimits/terms",
            (b'{"symbol": "XXXX"}'),
            "application/json",
            "[]",
        ),
        (fetch_irmkt, {}, "GET", "/v1.0/exchangeLimits/irmkt", None, None, "[]"),
        (fetch_participants, {}, "GET", "/v1.0/exchangeLimits/participant", None, None, "[]"),
        (
            fetch_spxi,
            {"participant_code": "a/b 1"},
            "GET",
            "/v1.0/exchangeLimits/spxi/a%2Fb%201",
            None,
            None,
            "[]",
        ),
        (
            fetch_participant,
            {"participant_code": "a/b 1"},
            "GET",
            "/v1.0/exchangeLimits/participant/a%2Fb%201",
            None,
            None,
            "{}",
        ),
        (
            fetch_find_instruments,
            {"body": {"name": "x"}},
            "POST",
            "/v1.0/exchangeLimits/findInstruments",
            (b'{"name": "x"}'),
            "application/json",
            "[]",
        ),
        (fetch_metric_types, {}, "GET", "/v1.0/metricType", None, None, "[]"),
        (fetch_profile_types, {}, "GET", "/v1.0/profileType", None, None, "[]"),
        (fetch_entity_types, {}, "GET", "/v1.0/lineEntityType", None, None, "[]"),
        (fetch_user, {}, "GET", "/v1.0/user", None, None, "{}"),
        (fetch_symbols, {}, "GET", "/v1.0/symbol", None, None, "[]"),
        (fetch_symbol, {"symbol": "a/b 1"}, "GET", "/v1.0/symbol/a%2Fb%201", None, None, "{}"),
    ],
)
@responses.activate
def test_reference_function_sends_the_request_of_its_endpoint(  # noqa: PLR0913
    *,
    line_session: LineSession,
    fn_call: Callable[..., object],
    dict_kwargs: dict[str, object],
    str_method: str,
    str_path: str,
    bytes_body: bytes | None,
    str_content: str | None,
    str_answer: str,
) -> None:
    """Method, URL, headers and body are the ones of the endpoint.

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
    str_content : str | None
        Content type expected.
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
        cls_request.headers.get("Content-Type"),
        cls_request.body,
    ) == (str_method, f"{_STR_BASE}{str_path}", "Bearer dummy-access", str_content, bytes_body)


@pytest.mark.parametrize(
    ("fn_call", "dict_kwargs", "str_answer"),
    [
        (fetch_authorized_markets, {}, "{}"),
        (fetch_maturities, {}, "{}"),
        (fetch_instruments, {}, "{}"),
        (fetch_spxi_instruments, {"symbol": "XXXX"}, "{}"),
        (fetch_tmox_instruments, {"symbol": "XXXX"}, "{}"),
        (fetch_terms, {"symbol": "XXXX"}, "{}"),
        (fetch_irmkt, {}, "{}"),
        (fetch_participants, {}, "{}"),
        (fetch_spxi, {"participant_code": "a/b 1"}, "{}"),
        (fetch_participant, {"participant_code": "a/b 1"}, "[]"),
        (fetch_find_instruments, {"body": {"name": "x"}}, "{}"),
        (fetch_metric_types, {}, "{}"),
        (fetch_profile_types, {}, "{}"),
        (fetch_entity_types, {}, "{}"),
        (fetch_user, {}, "[]"),
        (fetch_symbols, {}, "{}"),
        (fetch_symbol, {"symbol": "a/b 1"}, "[]"),
    ],
)
@responses.activate
def test_reference_query_answered_in_another_shape_raises(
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
        An answer of another shape.
    """
    responses.add(responses.GET, _RE_ANY, body=str_answer)
    responses.add(responses.POST, _RE_ANY, body=str_answer)
    with pytest.raises(RequestError, match="answer is not a"):
        fn_call(line_session, **dict_kwargs)


@pytest.mark.parametrize("str_code", ["", " ", ".", ".."])
@pytest.mark.parametrize(
    "fn_call",
    [
        lambda session, str_code: fetch_spxi(session, participant_code=str_code, **{}),
        lambda session, str_code: fetch_participant(session, participant_code=str_code, **{}),
        lambda session, str_code: fetch_symbol(session, symbol=str_code, **{}),
    ],
)
def test_reference_unsafe_identifier_raises_before_any_call(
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
