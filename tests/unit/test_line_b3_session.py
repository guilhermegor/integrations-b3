"""Tests of the LINE 5.0 session: login, renewal, errors and hidden secrets."""

from contextlib import suppress
from decimal import Decimal
import time
from urllib.parse import parse_qs

import pytest
import requests
import responses

from integrations_b3.errors import AuthenticationError, RequestError
from integrations_b3.line_b3._transport import LineSession, _send
from integrations_b3.line_b3.session import open_session


_STR_BASE = "https://api.line.trd.cert.bvmfnet.com.br/api"
_STR_USER = "planted-user"
_STR_PASSWORD = "dummy&pass word"  # noqa: S105 -- invented
_DICT_LOGIN = {
    "password": _STR_PASSWORD,
    "participant_code": "0001",
    "category_code": "01",
    "environment": "certification",
}
_STR_TOKENS = (
    '{"access_token": "dummy-access-1", "token_type": "bearer",'
    ' "refresh_token": "dummy-refresh-1",'
    ' "expires_in": 600, "scope": "read write trust"}'
)


def _add_login(str_tokens: str = _STR_TOKENS) -> None:
    """Register the two calls of a login.

    Parameters
    ----------
    str_tokens : str
        Body of the token answer.
    """
    responses.get(f"{_STR_BASE}/v1.0/token/authorization", body='{"header": "basic-1"}')
    responses.post(f"{_STR_BASE}/oauth/token", body=str_tokens)


def _enter(**dict_change: str) -> LineSession:
    """Open a session and leave it at once.

    Parameters
    ----------
    **dict_change : str
        Login fields to replace.

    Returns
    -------
    LineSession
        The closed session.
    """
    with open_session(_STR_USER, **{**_DICT_LOGIN, **dict_change}) as session:
        return session


@pytest.mark.parametrize(
    ("str_environment", "str_host"),
    [
        ("production", "api.line.bvmfnet.com.br"),
        ("certification", "api.line.trd.cert.bvmfnet.com.br"),
    ],
)
@responses.activate
def test_open_session_logs_in_at_the_host_of_the_environment(
    *, str_environment: str, str_host: str
) -> None:
    """Each environment has its own host.

    Parameters
    ----------
    str_environment : str
        Environment.
    str_host : str
        Host expected.
    """
    responses.get(f"https://{str_host}/api/v1.0/token/authorization", body='{"header": "basic-1"}')
    responses.post(f"https://{str_host}/api/oauth/token", body=_STR_TOKENS)
    _enter(environment=str_environment)
    assert [cls_call.request.url for cls_call in responses.calls] == [
        f"https://{str_host}/api/v1.0/token/authorization",
        f"https://{str_host}/api/oauth/token",
    ]


@responses.activate
def test_open_session_sends_the_credentials_in_the_body_of_the_token_call() -> None:
    """The URL has no query, and the form carries the login."""
    _add_login()
    _enter()
    cls_request = responses.calls[1].request
    assert (
        cls_request.url,
        cls_request.headers["Authorization"],
        cls_request.headers["Content-Type"],
        parse_qs(cls_request.body),
    ) == (
        f"{_STR_BASE}/oauth/token",
        "Basic basic-1",
        "application/x-www-form-urlencoded",
        {
            "grant_type": ["password"],
            "username": [_STR_USER],
            "password": [_STR_PASSWORD],
            "brokerCode": ["0001"],
            "categoryCode": ["01"],
        },
    )


def test_open_session_without_environment_raises() -> None:
    """No environment is assumed."""
    with (
        pytest.raises(TypeError, match="environment"),
        open_session(
            _STR_USER, password=_STR_PASSWORD, participant_code="0001", category_code="01"
        ),
    ):
        pass


@pytest.mark.parametrize("str_environment", ["", "Production", "cert", "https://evil.example"])
def test_open_session_unknown_environment_raises(*, str_environment: str) -> None:
    """Only the two environments exist.

    Parameters
    ----------
    str_environment : str
        Environment.
    """
    with pytest.raises(ValueError, match="environment is one of"):
        _enter(environment=str_environment)


@pytest.mark.parametrize(
    ("int_status", "cls_error"),
    [
        (400, AuthenticationError),
        (401, AuthenticationError),
        (403, AuthenticationError),
        (500, RequestError),
    ],
)
@responses.activate
def test_open_session_refused_login_hides_what_b3_echoes(
    *, int_status: int, cls_error: type[RequestError]
) -> None:
    """The message has the status, never B3's text, which can repeat the credentials.

    Parameters
    ----------
    int_status : int
        Status of the answer.
    cls_error : type[RequestError]
        Error expected.
    """
    responses.get(f"{_STR_BASE}/v1.0/token/authorization", body='{"header": "basic-1"}')
    responses.post(
        f"{_STR_BASE}/oauth/token", body=f"Invalid user {_STR_PASSWORD}", status=int_status
    )
    with pytest.raises(cls_error, match=rf"oauth/token: {int_status} \(B3's text is left out"):
        _enter()


@responses.activate
def test_open_session_token_call_without_answer_is_a_request_error() -> None:
    """A timeout at login is not a refused password."""
    responses.get(f"{_STR_BASE}/v1.0/token/authorization", body='{"header": "basic-1"}')
    responses.post(f"{_STR_BASE}/oauth/token", body=requests.Timeout())
    with pytest.raises(RequestError, match="no answer"):
        _enter()


@pytest.mark.parametrize(
    "str_tokens",
    [
        "[]",
        "{}",
        '{"access_token": "", "refresh_token": "dummy-r", "expires_in": 600}',
        '{"access_token": "dummy-a", "expires_in": 600}',
        '{"access_token": "dummy-a", "refresh_token": "dummy-r", "expires_in": "600"}',
    ],
)
@responses.activate
def test_open_session_token_answer_in_another_format_raises(*, str_tokens: str) -> None:
    """A session is never half open.

    Parameters
    ----------
    str_tokens : str
        Body of the token answer.
    """
    _add_login(str_tokens)
    with pytest.raises(RequestError, match="token answer"):
        _enter()


@pytest.mark.parametrize("str_secret", ["dummy", "dummy-access-1", "dummy-refresh-1"])
@responses.activate
def test_line_session_repr_hides_the_secrets(*, str_secret: str) -> None:
    """Neither a token nor the password shows.

    Parameters
    ----------
    str_secret : str
        Text that must not appear.
    """
    _add_login()
    with open_session(_STR_USER, **_DICT_LOGIN) as session:
        assert str_secret not in repr(session)


@responses.activate
def test_open_session_forgets_the_tokens_at_the_end() -> None:
    """A session cannot be used after its block."""
    _add_login()
    session = _enter()
    with pytest.raises(AuthenticationError, match="closed"):
        _send(session, str_method="GET", str_path="/v1.0/user")


@responses.activate
def test_send_refusal_masks_the_tokens_b3_echoes() -> None:
    """A 401 that quotes the token does not put it in the message."""
    _add_login()
    responses.get(
        f"{_STR_BASE}/v1.0/user", body="Invalid access token: dummy-access-1", status=401
    )
    with (
        pytest.raises(AuthenticationError, match=r"Invalid access token: \*\*\*$"),
        open_session(_STR_USER, **_DICT_LOGIN) as session,
    ):
        _send(session, str_method="GET", str_path="/v1.0/user")


@pytest.mark.parametrize(
    ("float_elapsed", "list_paths"),
    [
        (0.0, ["/v1.0/user"]),
        (539.0, ["/v1.0/user"]),
        (540.0, ["/v1.0/token/authorization", "/oauth/token", "/v1.0/user"]),
        (9999.0, ["/v1.0/token/authorization", "/oauth/token", "/v1.0/user"]),
    ],
)
@responses.activate
def test_send_renews_the_token_only_when_it_is_expiring(
    *, float_elapsed: float, list_paths: list[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    """A token of 600 seconds is renewed from the last minute on.

    Parameters
    ----------
    float_elapsed : float
        Seconds between the login and the call.
    list_paths : list[str]
        Calls expected after the login.
    monkeypatch : pytest.MonkeyPatch
        Holds the monotonic clock.
    """
    _add_login()
    responses.get(f"{_STR_BASE}/v1.0/token/authorization", body='{"header": "basic-2"}')
    responses.get(f"{_STR_BASE}/v1.0/user", body="{}")
    monkeypatch.setattr(time, "monotonic", lambda: 100.0)
    with open_session(_STR_USER, **_DICT_LOGIN) as session:
        monkeypatch.setattr(time, "monotonic", lambda: 100.0 + float_elapsed)
        _send(session, str_method="GET", str_path="/v1.0/user")
    assert [cls_call.request.url for cls_call in responses.calls][2:] == [
        f"{_STR_BASE}{str_path}" for str_path in list_paths
    ]


@responses.activate
def test_send_renewal_uses_the_refresh_token_and_the_new_access_token() -> None:
    """The renewal posts the refresh grant, and the call that follows carries the new token."""
    _add_login(_STR_TOKENS.replace("600", "0"))
    responses.get(f"{_STR_BASE}/v1.0/token/authorization", body='{"header": "basic-2"}')
    responses.replace(
        responses.POST,
        f"{_STR_BASE}/oauth/token",
        body=_STR_TOKENS.replace("600", "0"),
    )
    responses.post(f"{_STR_BASE}/oauth/token", body=_STR_TOKENS.replace("-1", "-2"))
    responses.get(f"{_STR_BASE}/v1.0/user", body="{}")
    with open_session(_STR_USER, **_DICT_LOGIN) as session:
        _send(session, str_method="GET", str_path="/v1.0/user")
    assert (
        responses.calls[3].request.headers["Authorization"],
        parse_qs(responses.calls[3].request.body),
        responses.calls[4].request.headers["Authorization"],
    ) == (
        "Basic basic-2",
        {
            "grant_type": ["refresh_token"],
            "refresh_token": ["dummy-refresh-1"],
            "brokerCode": ["0001"],
            "categoryCode": ["01"],
        },
        "Bearer dummy-access-2",
    )


@pytest.mark.parametrize(
    ("obj_answer", "int_status"),
    [
        (requests.Timeout(), 200),
        ("", 401),
        ("", 500),
    ],
)
@responses.activate
def test_send_write_that_fails_is_sent_once(*, obj_answer: object, int_status: int) -> None:
    """A write is never repeated, not after a timeout and not after a 401.

    Parameters
    ----------
    obj_answer : object
        Body, or the exception of the transport.
    int_status : int
        Status of the answer.
    """
    _add_login()
    cls_write = responses.post(f"{_STR_BASE}/v1.0/account/1", body=obj_answer, status=int_status)
    with open_session(_STR_USER, **_DICT_LOGIN) as session, suppress(RequestError):
        _send(
            session,
            str_method="POST",
            str_path="/v1.0/account/1",
            body={"value": Decimal("1.5")},
        )
    assert cls_write.call_count == 1


@pytest.mark.parametrize(
    ("obj_answer", "int_status"),
    [
        (requests.Timeout(), 200),
        ("", 401),
        ("", 500),
    ],
)
@responses.activate
def test_send_write_that_fails_raises(*, obj_answer: object, int_status: int) -> None:
    """The caller always learns that a write failed.

    Parameters
    ----------
    obj_answer : object
        Body, or the exception of the transport.
    int_status : int
        Status of the answer.
    """
    _add_login()
    responses.post(f"{_STR_BASE}/v1.0/account/1", body=obj_answer, status=int_status)
    with open_session(_STR_USER, **_DICT_LOGIN) as session, pytest.raises(RequestError):
        _send(
            session,
            str_method="POST",
            str_path="/v1.0/account/1",
            body={"value": Decimal("1.5")},
        )
