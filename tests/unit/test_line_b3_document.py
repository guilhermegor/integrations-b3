"""Tests of ``line_b3.document``: the exact request of each function and its refusals."""

from collections.abc import Callable
from contextlib import suppress
from decimal import Decimal
import re

import pytest
import responses

from integrations_b3.errors import RequestError
from integrations_b3.line_b3 import LineSession
from integrations_b3.line_b3.document import (
    delete_lmt,
    delete_lmt_v2,
    fetch,
    fetch_all,
    fetch_all_v2,
    fetch_brpx,
    fetch_download,
    fetch_executors,
    fetch_lmt,
    fetch_lmt_cap_b3,
    fetch_mkta,
    fetch_spxi,
    fetch_spxi_exch_doc,
    fetch_std,
    fetch_std_carrying,
    fetch_tmox,
    fetch_tmox_exch_doc,
    register_brpx,
    register_lmt,
    register_lmt_v2,
    register_mkta,
    register_spxi,
    register_std,
    register_tmox,
    set_mode,
    set_profile,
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
        (fetch_all, {"filters": {"k": "v w"}}, "GET", "/v1.0/document?k=v+w", None, None, "[]"),
        (
            fetch,
            {"document_id": "a/b 1"},
            "GET",
            "/v2.0/document/v2.0/document/a%2Fb%201",
            None,
            None,
            "{}",
        ),
        (
            set_profile,
            {"document_id": 45, "profile_id": 194, "rmkt_evaluation": 0},
            "POST",
            "/v1.0/document/45",
            (b'{"id": "45", "profileFull": 194, "rmktEvaluation": 0}'),
            "application/json",
            "",
        ),
        (
            set_mode,
            {"document_id": "a/b 1", "is_protected": True, "is_blocked": False},
            "POST",
            "/v1.0/document/a%2Fb%201",
            (b'{"isProtected": true, "isBlocked": false}'),
            "application/json",
            "",
        ),
        (
            fetch_lmt,
            {"document_id": "a/b 1"},
            "GET",
            "/v1.0/document/a%2Fb%201/lmt",
            None,
            None,
            "{}",
        ),
        (
            register_lmt,
            {"document_id": "a/b 1", "limits": {"sfd": Decimal("10.50"), "sdpCap": 0}},
            "POST",
            "/v1.0/document/a%2Fb%201/lmt",
            (b'{"sfd": 10.50, "sdpCap": 0}'),
            "application/json",
            "",
        ),
        (
            delete_lmt,
            {"document_id": "a/b 1"},
            "DELETE",
            "/v1.0/document/a%2Fb%201/lmt",
            None,
            None,
            "",
        ),
        (
            fetch_mkta,
            {"document_id": "a/b 1"},
            "GET",
            "/v1.0/document/a%2Fb%201/lmt/mkta",
            None,
            None,
            "[]",
        ),
        (
            register_mkta,
            {
                "document_id": "a/b 1",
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
            "/v1.0/document/a%2Fb%201/lmt/mkta",
            (
                b'[{"authorized": 3, "groupId": 70, "tmoc": 20.50, "tmov": 20,'
                b' "brpc": 20, "brpv": 20, "spci": 20, "spvi": 20}]'
            ),
            "application/json",
            "",
        ),
        (
            fetch_spxi,
            {"document_id": "a/b 1"},
            "GET",
            "/v1.0/document/a%2Fb%201/lmt/spxi",
            None,
            None,
            "[]",
        ),
        (
            register_spxi,
            {
                "document_id": "a/b 1",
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
            "/v1.0/document/a%2Fb%201/lmt/spxi",
            (
                b'[{"instrumentId": 2877, "symbol": "XXXX", "spci": 20.50, "sp'
                b'vi": 20, "isRemoved": false}]'
            ),
            "application/json",
            "",
        ),
        (
            fetch_std,
            {"document_id": "a/b 1"},
            "GET",
            "/v1.0/document/a%2Fb%201/lmt/std",
            None,
            None,
            "[]",
        ),
        (
            register_std,
            {
                "document_id": "a/b 1",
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
            "/v1.0/document/a%2Fb%201/lmt/std",
            (
                b'[{"instrumentId": 2877, "instrumentSymbol": "XXXX", "stdBrok'
                b'er": 20.50, "isRemoved": false}]'
            ),
            "application/json",
            "",
        ),
        (
            fetch_tmox,
            {"document_id": "a/b 1"},
            "GET",
            "/v1.0/document/a%2Fb%201/lmt/tmox",
            None,
            None,
            "[]",
        ),
        (
            register_tmox,
            {
                "document_id": "a/b 1",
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
            "/v1.0/document/a%2Fb%201/lmt/tmox",
            (
                b'[{"instrumentId": 2877, "symbol": "XXXX", "tmoc": 20.50, "tm'
                b'ov": 20, "isRemoved": false}]'
            ),
            "application/json",
            "",
        ),
        (
            fetch_brpx,
            {"document_id": "a/b 1"},
            "GET",
            "/v1.0/document/a%2Fb%201/lmt/brpx",
            None,
            None,
            "[]",
        ),
        (
            register_brpx,
            {
                "document_id": "a/b 1",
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
            "/v1.0/document/a%2Fb%201/lmt/brpx",
            (
                b'[{"instrumentId": 2877, "symbol": "XXXX", "brpc": 20.50, "br'
                b'pv": 30, "isRemoved": false}]'
            ),
            "application/json",
            "",
        ),
        (
            fetch_std_carrying,
            {"document_id": "a/b 1"},
            "GET",
            "/v1.0/document/a%2Fb%201/lmt/std/carrying",
            None,
            None,
            "[]",
        ),
        (fetch_all_v2, {"filters": {"k": "v w"}}, "GET", "/v2.0/document?k=v+w", None, None, "[]"),
        (
            register_lmt_v2,
            {"document_id": "a/b 1", "limits": {"sfd": Decimal("10.50"), "sdpCap": 0}},
            "POST",
            "/v2.0/document/a%2Fb%201/lmt",
            (b'{"sfd": 10.50, "sdpCap": 0}'),
            "application/json",
            "",
        ),
        (
            delete_lmt_v2,
            {"document_id": "a/b 1"},
            "DELETE",
            "/v2.0/document/a%2Fb%201/lmt",
            None,
            None,
            "",
        ),
        (
            fetch_lmt_cap_b3,
            {"document_id": "a/b 1"},
            "GET",
            "/v2.0/document/a%2Fb%201/lmt/capB3",
            None,
            None,
            "[]",
        ),
        (
            fetch_spxi_exch_doc,
            {"document_id": "a/b 1"},
            "GET",
            "/v2.0/document/a%2Fb%201/lmt/spxiExchDoc",
            None,
            None,
            "[]",
        ),
        (
            fetch_tmox_exch_doc,
            {"document_id": "a/b 1"},
            "GET",
            "/v2.0/document/a%2Fb%201/lmt/tmoxExchDoc",
            None,
            None,
            "[]",
        ),
        (
            fetch_download,
            {"filters": {"k": "v w"}},
            "GET",
            "/v2.0/document/download?k=v+w",
            None,
            None,
            "[]",
        ),
        (
            fetch_executors,
            {"document_id": "a/b 1"},
            "GET",
            "/v2.0/document/a%2Fb%201/executors",
            None,
            None,
            "[]",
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
        (fetch_lmt, {"document_id": "a/b 1"}, "[]"),
        (fetch_mkta, {"document_id": "a/b 1"}, "{}"),
        (fetch_spxi, {"document_id": "a/b 1"}, "{}"),
        (fetch_std, {"document_id": "a/b 1"}, "{}"),
        (fetch_tmox, {"document_id": "a/b 1"}, "{}"),
        (fetch_brpx, {"document_id": "a/b 1"}, "{}"),
        (fetch_std_carrying, {"document_id": "a/b 1"}, "7"),
        (fetch_all_v2, {"filters": {"k": "v w"}}, "{}"),
        (fetch_lmt_cap_b3, {"document_id": "a/b 1"}, "7"),
        (fetch_spxi_exch_doc, {"document_id": "a/b 1"}, "7"),
        (fetch_tmox_exch_doc, {"document_id": "a/b 1"}, "7"),
        (fetch_download, {"filters": {"k": "v w"}}, "7"),
        (fetch_executors, {"document_id": "a/b 1"}, "{}"),
        (fetch, {"document_id": "a/b 1"}, "[]"),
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
        lambda session, str_code: set_mode(
            session, document_id=str_code, **{"is_protected": True, "is_blocked": False}
        ),
        lambda session, str_code: fetch_lmt(session, document_id=str_code, **{}),
        lambda session, str_code: fetch(session, document_id=str_code, **{}),
        lambda session, str_code: set_profile(
            session, document_id=str_code, **{"profile_id": 194, "rmkt_evaluation": 0}
        ),
        lambda session, str_code: register_lmt(
            session, document_id=str_code, **{"limits": {"sfd": Decimal("10.50"), "sdpCap": 0}}
        ),
        lambda session, str_code: delete_lmt(session, document_id=str_code, **{}),
        lambda session, str_code: fetch_mkta(session, document_id=str_code, **{}),
        lambda session, str_code: register_mkta(
            session,
            document_id=str_code,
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
        lambda session, str_code: fetch_spxi(session, document_id=str_code, **{}),
        lambda session, str_code: register_spxi(
            session,
            document_id=str_code,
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
        lambda session, str_code: fetch_std(session, document_id=str_code, **{}),
        lambda session, str_code: register_std(
            session,
            document_id=str_code,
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
        lambda session, str_code: fetch_tmox(session, document_id=str_code, **{}),
        lambda session, str_code: register_tmox(
            session,
            document_id=str_code,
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
        lambda session, str_code: fetch_brpx(session, document_id=str_code, **{}),
        lambda session, str_code: register_brpx(
            session,
            document_id=str_code,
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
        lambda session, str_code: fetch_std_carrying(session, document_id=str_code, **{}),
        lambda session, str_code: register_lmt_v2(
            session, document_id=str_code, **{"limits": {"sfd": Decimal("10.50"), "sdpCap": 0}}
        ),
        lambda session, str_code: delete_lmt_v2(session, document_id=str_code, **{}),
        lambda session, str_code: fetch_lmt_cap_b3(session, document_id=str_code, **{}),
        lambda session, str_code: fetch_spxi_exch_doc(session, document_id=str_code, **{}),
        lambda session, str_code: fetch_tmox_exch_doc(session, document_id=str_code, **{}),
        lambda session, str_code: fetch_executors(session, document_id=str_code, **{}),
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


_REFUSED_LIMITS = pytest.mark.parametrize(
    ("fn_call", "dict_kwargs", "limits"),
    [
        (register_lmt, {"document_id": "a/b 1"}, {}),
        (register_lmt, {"document_id": "a/b 1"}, {"sfdd": 1}),
        (register_lmt, {"document_id": "a/b 1"}, {"sfd": 1.5}),
        (register_lmt, {"document_id": "a/b 1"}, {"sfd": Decimal("NaN")}),
        (register_mkta, {"document_id": "a/b 1"}, []),
        (
            register_mkta,
            {"document_id": "a/b 1"},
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
            {"document_id": "a/b 1"},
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
            {"document_id": "a/b 1"},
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
            {"document_id": "a/b 1"},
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
        (register_spxi, {"document_id": "a/b 1"}, []),
        (
            register_spxi,
            {"document_id": "a/b 1"},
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
            {"document_id": "a/b 1"},
            [{"instrumentId": 2877, "symbol": "XXXX", "spvi": 20, "isRemoved": False}],
        ),
        (
            register_spxi,
            {"document_id": "a/b 1"},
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
            {"document_id": "a/b 1"},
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
        (register_std, {"document_id": "a/b 1"}, []),
        (
            register_std,
            {"document_id": "a/b 1"},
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
            {"document_id": "a/b 1"},
            [{"instrumentId": 2877, "instrumentSymbol": "XXXX", "isRemoved": False}],
        ),
        (
            register_std,
            {"document_id": "a/b 1"},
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
            {"document_id": "a/b 1"},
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
        (register_tmox, {"document_id": "a/b 1"}, []),
        (
            register_tmox,
            {"document_id": "a/b 1"},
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
            {"document_id": "a/b 1"},
            [{"instrumentId": 2877, "symbol": "XXXX", "tmov": 20, "isRemoved": False}],
        ),
        (
            register_tmox,
            {"document_id": "a/b 1"},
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
            {"document_id": "a/b 1"},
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
        (register_brpx, {"document_id": "a/b 1"}, []),
        (
            register_brpx,
            {"document_id": "a/b 1"},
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
            {"document_id": "a/b 1"},
            [{"instrumentId": 2877, "symbol": "XXXX", "brpv": 30, "isRemoved": False}],
        ),
        (
            register_brpx,
            {"document_id": "a/b 1"},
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
            {"document_id": "a/b 1"},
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
        (register_lmt_v2, {"document_id": "a/b 1"}, {}),
        (register_lmt_v2, {"document_id": "a/b 1"}, {"sfdd": 1}),
        (register_lmt_v2, {"document_id": "a/b 1"}, {"sfd": 1.5}),
        (register_lmt_v2, {"document_id": "a/b 1"}, {"sfd": Decimal("NaN")}),
    ],
)


@_REFUSED_LIMITS
@responses.activate
def test_document_refused_limit_is_never_sent(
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
def test_document_refused_limit_raises_value_error(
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


@pytest.mark.parametrize(
    "dict_flags",
    [{"is_protected": True}, {"is_blocked": True}, {"is_protected": 1, "is_blocked": True}],
)
def test_document_set_mode_needs_both_flags_as_bool(
    *, line_session: LineSession, dict_flags: dict[str, object]
) -> None:
    """Neither flag has a default, and only a bool is taken.

    Parameters
    ----------
    line_session : LineSession
        An open session.
    dict_flags : dict[str, object]
        Flags given.
    """
    with pytest.raises(TypeError, match="is_"):
        set_mode(line_session, document_id="1", **dict_flags)
