"""Tests of ``line_b3.risk_profile``: the exact request of each function and its answer."""

from collections.abc import Callable
from decimal import Decimal
import re

import pytest
import responses

from integrations_b3.errors import RequestError
from integrations_b3.line_b3._transport import LineSession
from integrations_b3.line_b3.risk_profile import (
    delete_risk_profile,
    delete_risk_profile_forward_balance,
    delete_risk_profile_limits,
    delete_risk_profile_markets,
    delete_risk_profile_spxi,
    fetch_risk_profile,
    fetch_risk_profile_entities,
    fetch_risk_profile_forward_balance,
    fetch_risk_profile_limits,
    fetch_risk_profile_markets,
    fetch_risk_profile_spxi,
    fetch_risk_profile_tmox,
    fetch_risk_profiles,
    register_risk_profile,
    register_risk_profile_entity,
    register_risk_profile_forward_balance,
    register_risk_profile_limits,
    register_risk_profile_markets,
    register_risk_profile_spxi,
    register_risk_profile_tmox,
    register_risk_profiles,
)


_STR_BASE = "https://api.line.trd.cert.bvmfnet.com.br/api"
_RE_ANY = re.compile(r".*")


@pytest.mark.parametrize(
    ("fn_call", "dict_kwargs", "str_method", "str_path", "bytes_body", "str_answer"),
    [
        (
            fetch_risk_profiles,
            {"filters": {"k": "v w"}},
            "GET",
            "/v1.0/riskProfile?k=v+w",
            None,
            "[]",
        ),
        (
            register_risk_profiles,
            {"body": [{"value": Decimal("10.50")}]},
            "POST",
            "/v1.0/riskProfile",
            b'[{"value": 10.50}]',
            "",
        ),
        (
            fetch_risk_profile,
            {"profile_id": "a/b 1"},
            "GET",
            "/v1.0/riskProfile/a%2Fb%201",
            None,
            "{}",
        ),
        (
            register_risk_profile,
            {"profile_id": "a/b 1", "body": [{"value": Decimal("10.50")}]},
            "POST",
            "/v1.0/riskProfile/a%2Fb%201",
            b'[{"value": 10.50}]',
            "",
        ),
        (
            delete_risk_profile,
            {"profile_id": "a/b 1"},
            "DELETE",
            "/v1.0/riskProfile/a%2Fb%201",
            None,
            "",
        ),
        (
            fetch_risk_profile_entities,
            {"profile_id": "a/b 1"},
            "GET",
            "/v1.0/riskProfile/a%2Fb%201/enty",
            None,
            "[]",
        ),
        (
            register_risk_profile_entity,
            {"profile_id": "a/b 1", "body": [{"value": Decimal("10.50")}]},
            "POST",
            "/v1.0/riskProfile/a%2Fb%201/enty",
            b'[{"value": 10.50}]',
            "",
        ),
        (
            fetch_risk_profile_limits,
            {"profile_id": "a/b 1"},
            "GET",
            "/v1.0/riskProfile/a%2Fb%201/lmt",
            None,
            "[]",
        ),
        (
            register_risk_profile_limits,
            {"profile_id": "a/b 1", "body": [{"value": Decimal("10.50")}]},
            "POST",
            "/v1.0/riskProfile/a%2Fb%201/lmt",
            b'[{"value": 10.50}]',
            "",
        ),
        (
            delete_risk_profile_limits,
            {"profile_id": "a/b 1"},
            "DELETE",
            "/v1.0/riskProfile/a%2Fb%201/lmt",
            None,
            "",
        ),
        (
            fetch_risk_profile_markets,
            {"profile_id": "a/b 1"},
            "GET",
            "/v1.0/riskProfile/a%2Fb%201/lmt/mktas",
            None,
            "[]",
        ),
        (
            register_risk_profile_markets,
            {"profile_id": "a/b 1", "body": [{"value": Decimal("10.50")}]},
            "POST",
            "/v1.0/riskProfile/a%2Fb%201/lmt/mktas",
            b'[{"value": 10.50}]',
            "",
        ),
        (
            delete_risk_profile_markets,
            {"profile_id": "a/b 1"},
            "DELETE",
            "/v1.0/riskProfile/a%2Fb%201/lmt/mktas",
            None,
            "",
        ),
        (
            fetch_risk_profile_spxi,
            {"profile_id": "a/b 1"},
            "GET",
            "/v1.0/riskProfile/a%2Fb%201/lmt/spxis",
            None,
            "[]",
        ),
        (
            register_risk_profile_spxi,
            {"profile_id": "a/b 1", "body": [{"value": Decimal("10.50")}]},
            "POST",
            "/v1.0/riskProfile/a%2Fb%201/lmt/spxis",
            b'[{"value": 10.50}]',
            "",
        ),
        (
            delete_risk_profile_spxi,
            {"profile_id": "a/b 1", "body": [{"value": Decimal("10.50")}]},
            "DELETE",
            "/v1.0/riskProfile/a%2Fb%201/lmt/spxis",
            b'[{"value": 10.50}]',
            "",
        ),
        (
            fetch_risk_profile_forward_balance,
            {"profile_id": "a/b 1"},
            "GET",
            "/v1.0/riskProfile/a%2Fb%201/lmt/stds",
            None,
            "[]",
        ),
        (
            register_risk_profile_forward_balance,
            {"profile_id": "a/b 1", "body": [{"value": Decimal("10.50")}]},
            "POST",
            "/v1.0/riskProfile/a%2Fb%201/lmt/stds",
            b'[{"value": 10.50}]',
            "",
        ),
        (
            delete_risk_profile_forward_balance,
            {"profile_id": "a/b 1"},
            "DELETE",
            "/v1.0/riskProfile/a%2Fb%201/lmt/stds",
            None,
            "",
        ),
        (
            fetch_risk_profile_tmox,
            {"profile_id": "a/b 1"},
            "GET",
            "/v1.0/riskProfile/a%2Fb%201/lmt/tmox",
            None,
            "[]",
        ),
        (
            register_risk_profile_tmox,
            {"profile_id": "a/b 1", "body": [{"value": Decimal("10.50")}]},
            "POST",
            "/v1.0/riskProfile/a%2Fb%201/lmt/tmox",
            b'[{"value": 10.50}]',
            "",
        ),
    ],
)
@responses.activate
def test_risk_profile_function_sends_the_request_of_its_endpoint(  # noqa: PLR0913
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
        (fetch_risk_profiles, {"filters": {"k": "v w"}}, "{}"),
        (fetch_risk_profile, {"profile_id": "a/b 1"}, "[]"),
        (fetch_risk_profile_entities, {"profile_id": "a/b 1"}, "{}"),
        (fetch_risk_profile_limits, {"profile_id": "a/b 1"}, "{}"),
        (fetch_risk_profile_markets, {"profile_id": "a/b 1"}, "{}"),
        (fetch_risk_profile_spxi, {"profile_id": "a/b 1"}, "{}"),
        (fetch_risk_profile_forward_balance, {"profile_id": "a/b 1"}, "{}"),
        (fetch_risk_profile_tmox, {"profile_id": "a/b 1"}, "{}"),
    ],
)
@responses.activate
def test_risk_profile_query_answered_in_another_shape_raises(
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
        lambda session, str_code: fetch_risk_profile(session, **{"profile_id": str_code}),
        lambda session, str_code: register_risk_profile(
            session, **{"profile_id": str_code, "body": {}}
        ),
        lambda session, str_code: delete_risk_profile(session, **{"profile_id": str_code}),
        lambda session, str_code: fetch_risk_profile_entities(session, **{"profile_id": str_code}),
        lambda session, str_code: register_risk_profile_entity(
            session, **{"profile_id": str_code, "body": {}}
        ),
        lambda session, str_code: fetch_risk_profile_limits(session, **{"profile_id": str_code}),
        lambda session, str_code: register_risk_profile_limits(
            session, **{"profile_id": str_code, "body": {}}
        ),
        lambda session, str_code: delete_risk_profile_limits(session, **{"profile_id": str_code}),
        lambda session, str_code: fetch_risk_profile_markets(session, **{"profile_id": str_code}),
        lambda session, str_code: register_risk_profile_markets(
            session, **{"profile_id": str_code, "body": {}}
        ),
        lambda session, str_code: delete_risk_profile_markets(session, **{"profile_id": str_code}),
        lambda session, str_code: fetch_risk_profile_spxi(session, **{"profile_id": str_code}),
        lambda session, str_code: register_risk_profile_spxi(
            session, **{"profile_id": str_code, "body": {}}
        ),
        lambda session, str_code: delete_risk_profile_spxi(
            session, **{"profile_id": str_code, "body": {}}
        ),
        lambda session, str_code: fetch_risk_profile_forward_balance(
            session, **{"profile_id": str_code}
        ),
        lambda session, str_code: register_risk_profile_forward_balance(
            session, **{"profile_id": str_code, "body": {}}
        ),
        lambda session, str_code: delete_risk_profile_forward_balance(
            session, **{"profile_id": str_code}
        ),
        lambda session, str_code: fetch_risk_profile_tmox(session, **{"profile_id": str_code}),
        lambda session, str_code: register_risk_profile_tmox(
            session, **{"profile_id": str_code, "body": {}}
        ),
    ],
)
def test_risk_profile_unsafe_identifier_raises_before_any_call(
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
