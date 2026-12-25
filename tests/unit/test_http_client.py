"""Tests of the HTTP seam: what a refused, missing or malformed answer becomes."""

from decimal import Decimal

import pytest
import requests
import responses

from integrations_b3._internal.utils.http_client import request_json
from integrations_b3.errors import AuthenticationError, RequestError


_STR_URL = "https://b3.example/resource"


@responses.activate
def test_request_json_decimal_number_is_read_exactly() -> None:
    """A decimal number keeps every digit of the text."""
    responses.get(_STR_URL, body='{"value": 0.1000000000000000055}')
    assert request_json("GET", str_url=_STR_URL, float_timeout=1.0) == {
        "value": Decimal("0.1000000000000000055")
    }


@responses.activate
def test_request_json_empty_body_is_none() -> None:
    """A success without a body is ``None``."""
    responses.delete(_STR_URL, body="", status=204)
    assert request_json("DELETE", str_url=_STR_URL, float_timeout=1.0) is None


@pytest.mark.parametrize(
    ("int_status", "cls_error"),
    [(401, AuthenticationError), (403, AuthenticationError), (404, RequestError)],
)
@responses.activate
def test_request_json_refused_status_raises_the_matching_error(
    *, int_status: int, cls_error: type[RequestError]
) -> None:
    """A refused status raises, and carries the status.

    Parameters
    ----------
    int_status : int
        Status of the answer.
    cls_error : type[RequestError]
        Error expected.
    """
    responses.get(_STR_URL, body="refused by B3", status=int_status)
    with pytest.raises(cls_error, match=f"{int_status} refused by B3"):
        request_json("GET", str_url=_STR_URL, float_timeout=1.0)


@responses.activate
def test_request_json_body_that_is_not_json_raises() -> None:
    """An HTML page with status 200 is an error, not data."""
    responses.get(_STR_URL, body="<html>maintenance</html>")
    with pytest.raises(RequestError, match="not JSON"):
        request_json("GET", str_url=_STR_URL, float_timeout=1.0)


@responses.activate
def test_request_json_no_answer_never_shows_what_was_sent() -> None:
    """A connection error names the call without its query, form or headers."""
    responses.post(_STR_URL, body=requests.ConnectionError("password=planted-secret"))
    with pytest.raises(
        RequestError, match=r"^POST https://b3\.example/resource: ConnectionError$"
    ):
        request_json(
            "POST", str_url=_STR_URL, float_timeout=1.0, dict_form={"password": "planted-secret"}
        )
