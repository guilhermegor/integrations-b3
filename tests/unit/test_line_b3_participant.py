"""Tests of ``line_b3.participant``: the exact request of each function and its refusals."""

from collections.abc import Callable
import re

import pytest
import responses

from integrations_b3.errors import RequestError
from integrations_b3.line_b3 import LineSession
from integrations_b3.line_b3.participant import (
    fetch,
    fetch_all,
    fetch_base,
    fetch_link,
    fetch_lmt_cap_b3,
    fetch_pco,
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
        (fetch_all, {"filters": {"k": "v w"}}, "GET", "/v1.0/participant?k=v+w", None, None, "[]"),
        (
            fetch,
            {"participant_id": "a/b 1"},
            "GET",
            "/v1.0/participant/a%2Fb%201",
            None,
            None,
            "{}",
        ),
        (fetch_base, {}, "GET", "/v1.0/participant/base", None, None, "[]"),
        (
            fetch_pco,
            {"filters": {"k": "v w"}},
            "GET",
            "/v1.0/participant/pco?k=v+w",
            None,
            None,
            "[]",
        ),
        (
            fetch_link,
            {"filters": {"k": "v w"}},
            "GET",
            "/v1.0/participant/link?k=v+w",
            None,
            None,
            "[]",
        ),
        (
            fetch_lmt_cap_b3,
            {"participant_code": "a/b 1"},
            "GET",
            "/v2.0/participant/a%2Fb%201/lmt/capB3",
            None,
            None,
            "[]",
        ),
    ],
)
@responses.activate
def test_participant_function_sends_the_request_of_its_endpoint(  # noqa: PLR0913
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
        (fetch, {"participant_id": "a/b 1"}, "[]"),
        (fetch_base, {}, "7"),
        (fetch_pco, {"filters": {"k": "v w"}}, "{}"),
        (fetch_link, {"filters": {"k": "v w"}}, "{}"),
        (fetch_lmt_cap_b3, {"participant_code": "a/b 1"}, "7"),
    ],
)
@responses.activate
def test_participant_query_answered_in_another_shape_raises(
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
        lambda session, str_code: fetch(session, participant_id=str_code, **{}),
        lambda session, str_code: fetch_lmt_cap_b3(session, participant_code=str_code, **{}),
    ],
)
def test_participant_unsafe_identifier_raises_before_any_call(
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
