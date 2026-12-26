"""Tests of the HTTP seam: what a refused, missing or malformed answer becomes."""

from decimal import Decimal
from pathlib import Path
from types import MappingProxyType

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


@pytest.mark.parametrize("str_number", ["1e9999999999999999999999", "9" * 5000])
@responses.activate
def test_request_json_number_python_cannot_read_raises(*, str_number: str) -> None:
    """A number out of range is an error of the package.

    Parameters
    ----------
    str_number : str
        The number.
    """
    responses.get(_STR_URL, body=f'{{"value": {str_number}}}')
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


@responses.activate
def test_request_json_redirect_is_refused() -> None:
    """The data is never sent on to another address."""
    responses.post(_STR_URL, status=307, headers={"Location": "https://other.example/"})
    with pytest.raises(RequestError, match="307"):
        request_json("POST", str_url=_STR_URL, float_timeout=1.0, json_body={})


@responses.activate
def test_request_json_ignores_netrc(*, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Credentials of the machine are never attached to a call.

    Parameters
    ----------
    tmp_path : Path
        Holds the planted file.
    monkeypatch : pytest.MonkeyPatch
        Points ``requests`` at it.
    """
    path_netrc = tmp_path / "netrc"
    path_netrc.write_text("machine b3.example login user password planted", encoding="utf-8")
    monkeypatch.setenv("NETRC", str(path_netrc))
    cls_call = responses.get(_STR_URL, body="{}")
    request_json("GET", str_url=_STR_URL, float_timeout=1.0)
    assert "Authorization" not in cls_call.calls[0].request.headers


@pytest.mark.parametrize(
    ("obj_body", "str_sent"),
    [
        ({"value": Decimal("0.1000000000000000055")}, '{"value": 0.1000000000000000055}'),
        ([Decimal("10.50")], "[10.50]"),
        ({"a": [{"b": Decimal("1E+3")}]}, '{"a": [{"b": 1000}]}'),
        ({"value": Decimal("-1E-7")}, '{"value": -0.0000001}'),
        ({"text": "10.5", "flag": True}, '{"text": "10.5", "flag": true}'),
        (MappingProxyType({"a": MappingProxyType({"b": 1})}), '{"a": {"b": 1}}'),
    ],
)
@responses.activate
def test_request_json_body_writes_each_decimal_digit(*, obj_body: object, str_sent: str) -> None:
    """A ``Decimal`` is sent as a number with the same digits, never through a float.

    Parameters
    ----------
    obj_body : object
        The body.
    str_sent : str
        Exact text on the wire.
    """
    cls_call = responses.post(_STR_URL, body="{}")
    request_json("POST", str_url=_STR_URL, float_timeout=1.0, json_body=obj_body)
    cls_request = cls_call.calls[0].request
    assert (cls_request.body, cls_request.headers["Content-Type"]) == (
        str_sent.encode(),
        "application/json",
    )


@pytest.mark.parametrize(
    "obj_value", [Decimal("NaN"), Decimal("Infinity"), Decimal("1E+100000000"), object()]
)
def test_request_json_body_that_json_cannot_hold_raises(*, obj_value: object) -> None:
    """Nothing is sent when a value has no JSON form.

    Parameters
    ----------
    obj_value : object
        The value.
    """
    with pytest.raises(TypeError, match="cannot hold"):
        request_json("POST", str_url=_STR_URL, float_timeout=1.0, json_body=[obj_value])


@responses.activate
def test_request_json_refusal_masks_the_secrets_before_cutting() -> None:
    """A secret B3 echoes never reaches the message, not even cut in half."""
    responses.get(_STR_URL, body=f"{'x' * 290} planted-secret-token", status=401)
    with pytest.raises(AuthenticationError, match=r"x \*\*\*$"):
        request_json(
            "GET",
            str_url=_STR_URL,
            float_timeout=1.0,
            tuple_secrets=("planted-secret-token",),
        )


@pytest.mark.parametrize(
    "str_echo", ['pla"nted/secret+', 'pla\\"nted/secret+', "pla%22nted%2Fsecret%2B"]
)
@responses.activate
def test_request_json_refusal_masks_an_encoded_secret(*, str_echo: str) -> None:
    """A secret echoed as JSON or as a URL writes it is masked too.

    Parameters
    ----------
    str_echo : str
        One form of the secret.
    """
    responses.get(_STR_URL, body=str_echo, status=401)
    with pytest.raises(AuthenticationError, match=r"401 \*\*\*$"):
        request_json(
            "GET", str_url=_STR_URL, float_timeout=1.0, tuple_secrets=('pla"nted/secret+',)
        )


@responses.activate
def test_request_json_refusal_masks_a_secret_that_contains_another() -> None:
    """The longer secret is masked first, so no part of it is left."""
    responses.get(_STR_URL, body="planted-secret-token", status=401)
    with pytest.raises(AuthenticationError, match=r"401 \*\*\*$"):
        request_json(
            "GET",
            str_url=_STR_URL,
            float_timeout=1.0,
            tuple_secrets=("secret", "planted-secret-token"),
        )
