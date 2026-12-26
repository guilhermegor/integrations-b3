"""Tests of what this package changed in the runtime type checker."""

import pytest

from integrations_b3._internal.utils.typing import type_checker


@type_checker
def _log_in(password: str, *, timeout: float = 1.0) -> float:
    """Stand for a function that takes a password.

    Parameters
    ----------
    password : str
        Password.
    timeout : float, optional
        Seconds.

    Returns
    -------
    float
        The timeout.
    """
    return timeout


@pytest.mark.parametrize("password", [20261226, b"20261226", ["20261226"]])
def test_type_checker_wrong_type_never_quotes_the_value(password: object) -> None:
    """A password read from YAML can be a number.

    Parameters
    ----------
    password : object
        A password of the wrong type.
    """
    with pytest.raises(TypeError, match=r"\Apassword has the wrong type\Z"):
        _log_in(password)


def test_type_checker_float_accepts_a_whole_number() -> None:
    """``timeout=60`` is natural."""
    assert _log_in("x", timeout=60) == 60


def test_type_checker_float_refuses_a_bool() -> None:
    """``True`` is not a number of seconds."""
    with pytest.raises(TypeError, match="timeout has the wrong type"):
        _log_in("x", timeout=True)
