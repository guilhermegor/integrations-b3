"""Tests of ``line_b3.risk_profile``: the exact request of each function and its refusals."""

from collections.abc import Callable
from contextlib import suppress
from decimal import Decimal
import re

import pytest
import responses

from integrations_b3.errors import RequestError
from integrations_b3.line_b3 import LineSession
from integrations_b3.line_b3.risk_profile import (
    create,
    delete,
    fetch,
    fetch_all,
    fetch_brpx,
    fetch_enty,
    fetch_enty_all,
    fetch_lmt,
    fetch_mkta,
    fetch_spxi,
    fetch_std,
    fetch_tmox,
    register,
    register_brpx,
    register_enty,
    register_lmt,
    register_mkta,
    register_spxi,
    register_std,
    register_tmox,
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
        (fetch_all, {"filters": {"k": "v w"}}, "GET", "/v1.0/riskProfile?k=v+w", None, None, "[]"),
        (
            create,
            {"participant_code": 7, "body": {"name": "x"}},
            "POST",
            "/v1.0/riskProfile?participantCode=7",
            (b'{"name": "x"}'),
            "application/json",
            "",
        ),
        (fetch, {"profile_id": "a/b 1"}, "GET", "/v1.0/riskProfile/a%2Fb%201", None, None, "{}"),
        (
            register,
            {"profile_id": "a/b 1", "body": {"name": "x"}},
            "POST",
            "/v1.0/riskProfile/a%2Fb%201",
            (b'{"name": "x"}'),
            "application/json",
            "",
        ),
        (delete, {"profile_id": "a/b 1"}, "DELETE", "/v1.0/riskProfile/a%2Fb%201", None, None, ""),
        (
            fetch_enty_all,
            {"participant_code": 7, "profile_id": 7},
            "GET",
            "/v1.0/riskProfile/enty?participantCode=7&id=7",
            None,
            None,
            "[]",
        ),
        (
            fetch_enty,
            {"profile_id": "a/b 1"},
            "GET",
            "/v1.0/riskProfile/a%2Fb%201/enty",
            None,
            None,
            "[]",
        ),
        (
            register_enty,
            {"profile_id": "a/b 1", "body": {"name": "x"}},
            "POST",
            "/v1.0/riskProfile/a%2Fb%201/enty",
            (b'{"name": "x"}'),
            "application/json",
            "",
        ),
        (
            fetch_lmt,
            {"profile_id": "a/b 1"},
            "GET",
            "/v1.0/riskProfile/a%2Fb%201/lmt",
            None,
            None,
            "{}",
        ),
        (
            register_lmt,
            {"profile_id": "a/b 1", "limits": {"sfd": Decimal("10.50"), "sdpCap": 0}},
            "POST",
            "/v1.0/riskProfile/a%2Fb%201/lmt",
            (b'{"sfd": 10.50, "sdpCap": 0}'),
            "application/json",
            "",
        ),
        (
            fetch_mkta,
            {"profile_id": "a/b 1"},
            "GET",
            "/v1.0/riskProfile/a%2Fb%201/lmt/mkta",
            None,
            None,
            "[]",
        ),
        (
            register_mkta,
            {
                "profile_id": "a/b 1",
                "limits": [
                    {
                        "authorized": 3,
                        "groupId": 70,
                        "tmoc": Decimal("20.50"),
                        "tmov": 20,
                        "brpc": 20,
                        "brpv": 20,
                        "spci": 20,
                        "spvi": 20,
                    }
                ],
            },
            "POST",
            "/v1.0/riskProfile/a%2Fb%201/lmt/mkta",
            (
                b'[{"authorized": 3, "groupId": 70, "tmoc": 20.50, "tmov": 20,'
                b' "brpc": 20, "brpv": 20, "spci": 20, "spvi": 20}]'
            ),
            "application/json",
            "",
        ),
        (
            fetch_spxi,
            {"profile_id": "a/b 1"},
            "GET",
            "/v1.0/riskProfile/a%2Fb%201/lmt/spxi",
            None,
            None,
            "[]",
        ),
        (
            register_spxi,
            {
                "profile_id": "a/b 1",
                "limits": [
                    {
                        "instrumentId": 2877,
                        "symbol": "XXXX",
                        "spci": Decimal("20.50"),
                        "spvi": 20,
                        "isRemoved": False,
                    }
                ],
            },
            "POST",
            "/v1.0/riskProfile/a%2Fb%201/lmt/spxi",
            (
                b'[{"instrumentId": 2877, "symbol": "XXXX", "spci": 20.50, "sp'
                b'vi": 20, "isRemoved": false}]'
            ),
            "application/json",
            "",
        ),
        (
            fetch_std,
            {"profile_id": "a/b 1"},
            "GET",
            "/v1.0/riskProfile/a%2Fb%201/lmt/std",
            None,
            None,
            "[]",
        ),
        (
            register_std,
            {
                "profile_id": "a/b 1",
                "limits": [
                    {
                        "instrumentId": 2877,
                        "instrumentSymbol": "XXXX",
                        "stdBroker": Decimal("20.50"),
                        "isRemoved": False,
                    }
                ],
            },
            "POST",
            "/v1.0/riskProfile/a%2Fb%201/lmt/std",
            (
                b'[{"instrumentId": 2877, "instrumentSymbol": "XXXX", "stdBrok'
                b'er": 20.50, "isRemoved": false}]'
            ),
            "application/json",
            "",
        ),
        (
            fetch_tmox,
            {"profile_id": "a/b 1"},
            "GET",
            "/v1.0/riskProfile/a%2Fb%201/lmt/tmox",
            None,
            None,
            "[]",
        ),
        (
            register_tmox,
            {
                "profile_id": "a/b 1",
                "limits": [
                    {
                        "instrumentId": 2877,
                        "symbol": "XXXX",
                        "tmoc": Decimal("20.50"),
                        "tmov": 20,
                        "isRemoved": False,
                    }
                ],
            },
            "POST",
            "/v1.0/riskProfile/a%2Fb%201/lmt/tmox",
            (
                b'[{"instrumentId": 2877, "symbol": "XXXX", "tmoc": 20.50, "tm'
                b'ov": 20, "isRemoved": false}]'
            ),
            "application/json",
            "",
        ),
        (
            fetch_brpx,
            {"profile_id": "a/b 1"},
            "GET",
            "/v1.0/riskProfile/a%2Fb%201/lmt/brpx",
            None,
            None,
            "[]",
        ),
        (
            register_brpx,
            {
                "profile_id": "a/b 1",
                "limits": [
                    {
                        "instrumentId": 2877,
                        "symbol": "XXXX",
                        "brpc": Decimal("20.50"),
                        "brpv": 30,
                        "isRemoved": False,
                    }
                ],
            },
            "POST",
            "/v1.0/riskProfile/a%2Fb%201/lmt/brpx",
            (
                b'[{"instrumentId": 2877, "symbol": "XXXX", "brpc": 20.50, "br'
                b'pv": 30, "isRemoved": false}]'
            ),
            "application/json",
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
        (fetch_all, {"filters": {"k": "v w"}}, "{}"),
        (fetch, {"profile_id": "a/b 1"}, "[]"),
        (fetch_enty_all, {"participant_code": 7, "profile_id": 7}, "7"),
        (fetch_enty, {"profile_id": "a/b 1"}, "{}"),
        (fetch_lmt, {"profile_id": "a/b 1"}, "[]"),
        (fetch_mkta, {"profile_id": "a/b 1"}, "{}"),
        (fetch_spxi, {"profile_id": "a/b 1"}, "{}"),
        (fetch_std, {"profile_id": "a/b 1"}, "{}"),
        (fetch_tmox, {"profile_id": "a/b 1"}, "{}"),
        (fetch_brpx, {"profile_id": "a/b 1"}, "{}"),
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
        lambda session, str_code: fetch(session, profile_id=str_code, **{}),
        lambda session, str_code: register(
            session, profile_id=str_code, **{"body": {"name": "x"}}
        ),
        lambda session, str_code: delete(session, profile_id=str_code, **{}),
        lambda session, str_code: fetch_enty(session, profile_id=str_code, **{}),
        lambda session, str_code: register_enty(
            session, profile_id=str_code, **{"body": {"name": "x"}}
        ),
        lambda session, str_code: fetch_lmt(session, profile_id=str_code, **{}),
        lambda session, str_code: register_lmt(
            session, profile_id=str_code, **{"limits": {"sfd": Decimal("10.50"), "sdpCap": 0}}
        ),
        lambda session, str_code: fetch_mkta(session, profile_id=str_code, **{}),
        lambda session, str_code: register_mkta(
            session,
            profile_id=str_code,
            **{
                "limits": [
                    {
                        "authorized": 3,
                        "groupId": 70,
                        "tmoc": Decimal("20.50"),
                        "tmov": 20,
                        "brpc": 20,
                        "brpv": 20,
                        "spci": 20,
                        "spvi": 20,
                    }
                ]
            },
        ),
        lambda session, str_code: fetch_spxi(session, profile_id=str_code, **{}),
        lambda session, str_code: register_spxi(
            session,
            profile_id=str_code,
            **{
                "limits": [
                    {
                        "instrumentId": 2877,
                        "symbol": "XXXX",
                        "spci": Decimal("20.50"),
                        "spvi": 20,
                        "isRemoved": False,
                    }
                ]
            },
        ),
        lambda session, str_code: fetch_std(session, profile_id=str_code, **{}),
        lambda session, str_code: register_std(
            session,
            profile_id=str_code,
            **{
                "limits": [
                    {
                        "instrumentId": 2877,
                        "instrumentSymbol": "XXXX",
                        "stdBroker": Decimal("20.50"),
                        "isRemoved": False,
                    }
                ]
            },
        ),
        lambda session, str_code: fetch_tmox(session, profile_id=str_code, **{}),
        lambda session, str_code: register_tmox(
            session,
            profile_id=str_code,
            **{
                "limits": [
                    {
                        "instrumentId": 2877,
                        "symbol": "XXXX",
                        "tmoc": Decimal("20.50"),
                        "tmov": 20,
                        "isRemoved": False,
                    }
                ]
            },
        ),
        lambda session, str_code: fetch_brpx(session, profile_id=str_code, **{}),
        lambda session, str_code: register_brpx(
            session,
            profile_id=str_code,
            **{
                "limits": [
                    {
                        "instrumentId": 2877,
                        "symbol": "XXXX",
                        "brpc": Decimal("20.50"),
                        "brpv": 30,
                        "isRemoved": False,
                    }
                ]
            },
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


_REFUSED_LIMITS = pytest.mark.parametrize(
    ("fn_call", "dict_kwargs", "limits"),
    [
        (register_lmt, {"profile_id": "a/b 1"}, {}),
        (register_lmt, {"profile_id": "a/b 1"}, {"sfdd": 1}),
        (register_lmt, {"profile_id": "a/b 1"}, {"sfd": 1.5}),
        (register_lmt, {"profile_id": "a/b 1"}, {"sfd": Decimal("NaN")}),
        (register_mkta, {"profile_id": "a/b 1"}, []),
        (
            register_mkta,
            {"profile_id": "a/b 1"},
            [
                {
                    "authorized": 3,
                    "groupId": 70,
                    "tmoc": 20,
                    "tmov": 20,
                    "brpc": 20,
                    "brpv": 20,
                    "spci": 20,
                    "spvi": 20,
                    "planted": 1,
                }
            ],
        ),
        (
            register_mkta,
            {"profile_id": "a/b 1"},
            [
                {
                    "authorized": 3,
                    "groupId": 70,
                    "tmov": 20,
                    "brpc": 20,
                    "brpv": 20,
                    "spci": 20,
                    "spvi": 20,
                }
            ],
        ),
        (
            register_mkta,
            {"profile_id": "a/b 1"},
            [
                {
                    "authorized": 3,
                    "groupId": 70,
                    "tmoc": 1.5,
                    "tmov": 20,
                    "brpc": 20,
                    "brpv": 20,
                    "spci": 20,
                    "spvi": 20,
                }
            ],
        ),
        (
            register_mkta,
            {"profile_id": "a/b 1"},
            [
                {
                    "authorized": 3,
                    "groupId": 70,
                    "tmoc": 20,
                    "tmov": 20,
                    "brpc": 20,
                    "brpv": 20,
                    "spci": 20,
                    "spvi": 20,
                },
                {
                    "authorized": 3,
                    "groupId": 70,
                    "tmoc": Decimal("Infinity"),
                    "tmov": 20,
                    "brpc": 20,
                    "brpv": 20,
                    "spci": 20,
                    "spvi": 20,
                },
            ],
        ),
        (register_spxi, {"profile_id": "a/b 1"}, []),
        (
            register_spxi,
            {"profile_id": "a/b 1"},
            [
                {
                    "instrumentId": 2877,
                    "symbol": "XXXX",
                    "spci": 20,
                    "spvi": 20,
                    "isRemoved": False,
                    "planted": 1,
                }
            ],
        ),
        (
            register_spxi,
            {"profile_id": "a/b 1"},
            [{"instrumentId": 2877, "symbol": "XXXX", "spvi": 20, "isRemoved": False}],
        ),
        (
            register_spxi,
            {"profile_id": "a/b 1"},
            [
                {
                    "instrumentId": 2877,
                    "symbol": "XXXX",
                    "spci": 1.5,
                    "spvi": 20,
                    "isRemoved": False,
                }
            ],
        ),
        (
            register_spxi,
            {"profile_id": "a/b 1"},
            [
                {
                    "instrumentId": 2877,
                    "symbol": "XXXX",
                    "spci": 20,
                    "spvi": 20,
                    "isRemoved": False,
                },
                {
                    "instrumentId": 2877,
                    "symbol": "XXXX",
                    "spci": Decimal("Infinity"),
                    "spvi": 20,
                    "isRemoved": False,
                },
            ],
        ),
        (register_std, {"profile_id": "a/b 1"}, []),
        (
            register_std,
            {"profile_id": "a/b 1"},
            [
                {
                    "instrumentId": 2877,
                    "instrumentSymbol": "XXXX",
                    "stdBroker": 20,
                    "isRemoved": False,
                    "planted": 1,
                }
            ],
        ),
        (
            register_std,
            {"profile_id": "a/b 1"},
            [{"instrumentId": 2877, "instrumentSymbol": "XXXX", "isRemoved": False}],
        ),
        (
            register_std,
            {"profile_id": "a/b 1"},
            [
                {
                    "instrumentId": 2877,
                    "instrumentSymbol": "XXXX",
                    "stdBroker": 1.5,
                    "isRemoved": False,
                }
            ],
        ),
        (
            register_std,
            {"profile_id": "a/b 1"},
            [
                {
                    "instrumentId": 2877,
                    "instrumentSymbol": "XXXX",
                    "stdBroker": 20,
                    "isRemoved": False,
                },
                {
                    "instrumentId": 2877,
                    "instrumentSymbol": "XXXX",
                    "stdBroker": Decimal("Infinity"),
                    "isRemoved": False,
                },
            ],
        ),
        (register_tmox, {"profile_id": "a/b 1"}, []),
        (
            register_tmox,
            {"profile_id": "a/b 1"},
            [
                {
                    "instrumentId": 2877,
                    "symbol": "XXXX",
                    "tmoc": 20,
                    "tmov": 20,
                    "isRemoved": False,
                    "planted": 1,
                }
            ],
        ),
        (
            register_tmox,
            {"profile_id": "a/b 1"},
            [{"instrumentId": 2877, "symbol": "XXXX", "tmov": 20, "isRemoved": False}],
        ),
        (
            register_tmox,
            {"profile_id": "a/b 1"},
            [
                {
                    "instrumentId": 2877,
                    "symbol": "XXXX",
                    "tmoc": 1.5,
                    "tmov": 20,
                    "isRemoved": False,
                }
            ],
        ),
        (
            register_tmox,
            {"profile_id": "a/b 1"},
            [
                {
                    "instrumentId": 2877,
                    "symbol": "XXXX",
                    "tmoc": 20,
                    "tmov": 20,
                    "isRemoved": False,
                },
                {
                    "instrumentId": 2877,
                    "symbol": "XXXX",
                    "tmoc": Decimal("Infinity"),
                    "tmov": 20,
                    "isRemoved": False,
                },
            ],
        ),
        (register_brpx, {"profile_id": "a/b 1"}, []),
        (
            register_brpx,
            {"profile_id": "a/b 1"},
            [
                {
                    "instrumentId": 2877,
                    "symbol": "XXXX",
                    "brpc": 30,
                    "brpv": 30,
                    "isRemoved": False,
                    "planted": 1,
                }
            ],
        ),
        (
            register_brpx,
            {"profile_id": "a/b 1"},
            [{"instrumentId": 2877, "symbol": "XXXX", "brpv": 30, "isRemoved": False}],
        ),
        (
            register_brpx,
            {"profile_id": "a/b 1"},
            [
                {
                    "instrumentId": 2877,
                    "symbol": "XXXX",
                    "brpc": 1.5,
                    "brpv": 30,
                    "isRemoved": False,
                }
            ],
        ),
        (
            register_brpx,
            {"profile_id": "a/b 1"},
            [
                {
                    "instrumentId": 2877,
                    "symbol": "XXXX",
                    "brpc": 30,
                    "brpv": 30,
                    "isRemoved": False,
                },
                {
                    "instrumentId": 2877,
                    "symbol": "XXXX",
                    "brpc": Decimal("Infinity"),
                    "brpv": 30,
                    "isRemoved": False,
                },
            ],
        ),
    ],
)


@_REFUSED_LIMITS
@responses.activate
def test_risk_profile_refused_limit_is_never_sent(
    *,
    line_session: LineSession,
    fn_call: Callable[..., object],
    dict_kwargs: dict[str, object],
    limits: object,
) -> None:
    """A typo, a missing field, a float or an empty body stops before the call.

    Parameters
    ----------
    line_session : LineSession
        An open session.
    fn_call : Callable[..., object]
        Function under test.
    dict_kwargs : dict[str, object]
        Its other arguments.
    limits : object
        A body to refuse.
    """
    with suppress(ValueError):
        fn_call(line_session, limits=limits, **dict_kwargs)
    assert len(responses.calls) == 0


@_REFUSED_LIMITS
def test_risk_profile_refused_limit_raises_value_error(
    *,
    line_session: LineSession,
    fn_call: Callable[..., object],
    dict_kwargs: dict[str, object],
    limits: object,
) -> None:
    """The caller learns of the refusal, which is not an empty answer.

    Parameters
    ----------
    line_session : LineSession
        An open session.
    fn_call : Callable[..., object]
        Function under test.
    dict_kwargs : dict[str, object]
        Its other arguments.
    limits : object
        A body to refuse.
    """
    with pytest.raises(ValueError, match=r"^\w+Lmt: |^Lmt: "):
        fn_call(line_session, limits=limits, **dict_kwargs)
