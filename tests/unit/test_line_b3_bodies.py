"""Tests of the check made on a typed write body before it is sent."""

from decimal import Decimal

import pytest

from integrations_b3.line_b3._bodies import (
    Lmt,
    SpxiLmt,
    _checked_bodies,
    _checked_body,
)


_DICT_SPXI = {
    "instrumentId": 2877,
    "symbol": "XXXX",
    "spci": Decimal("20.5"),
    "spvi": 20,
    "isRemoved": False,
}


def test_checked_bodies_returns_the_fields_as_given() -> None:
    """A body with the guide's names and types is sent unchanged."""
    assert _checked_bodies([_DICT_SPXI], cls_body=SpxiLmt) == [_DICT_SPXI]


def test_checked_body_partial_global_limits_keeps_only_what_was_given() -> None:
    """The global limits are all optional, and none is added."""
    assert _checked_body({"sfd": 1}, cls_body=Lmt) == {"sfd": 1}


@pytest.mark.parametrize(
    ("dict_change", "str_message"),
    [
        ({"spcl": 1}, "unknown field 'spcl'"),
        ({"spci": 1.5}, "field 'spci' has a value"),
        ({"spci": True}, "field 'spci' has a value"),
        ({"spci": Decimal("NaN")}, "field 'spci' has a value"),
        ({"spvi": Decimal("-Infinity")}, "field 'spvi' has a value"),
        ({"spvi": Decimal("1E+51")}, "field 'spvi' has a value"),
        ({"spvi": "20"}, "field 'spvi' has a value"),
        ({"instrumentId": "2877"}, "field 'instrumentId' has a value"),
        ({"symbol": " "}, "field 'symbol' has a value"),
        ({"isRemoved": 0}, "field 'isRemoved' has a value"),
    ],
)
def test_checked_bodies_wrong_field_raises_naming_it(
    *, dict_change: dict[str, object], str_message: str
) -> None:
    """One wrong field refuses the whole list, even after a good body.

    Parameters
    ----------
    dict_change : dict[str, object]
        Fields to change in a good body.
    str_message : str
        Part of the message expected.
    """
    with pytest.raises(ValueError, match=str_message):
        _checked_bodies([_DICT_SPXI, {**_DICT_SPXI, **dict_change}], cls_body=SpxiLmt)


@pytest.mark.parametrize("str_field", list(_DICT_SPXI))
def test_checked_bodies_missing_field_raises_naming_it(*, str_field: str) -> None:
    """Every field of an instrument limit is required.

    Parameters
    ----------
    str_field : str
        Field left out.
    """
    dict_body = {key: value for key, value in _DICT_SPXI.items() if key != str_field}
    with pytest.raises(ValueError, match=f"missing field '{str_field}'"):
        _checked_bodies([dict_body], cls_body=SpxiLmt)


def test_checked_bodies_refusal_never_quotes_the_value() -> None:
    """A wrong amount is not repeated in the message."""
    with pytest.raises(
        ValueError,
        match=r"^SpxiLmt: field 'spci' has a value of the wrong type \(amounts are a finite "
        r"Decimal or an int, never a float\)$",
    ):
        _checked_bodies([{**_DICT_SPXI, "spci": "planted-amount"}], cls_body=SpxiLmt)


@pytest.mark.parametrize(("limits", "str_message"), [([], "empty list"), ([{}], "empty, so")])
def test_checked_bodies_nothing_to_change_raises(
    *, limits: list[dict[str, object]], str_message: str
) -> None:
    """An empty list or an empty body is never sent.

    Parameters
    ----------
    limits : list[dict[str, object]]
        The bodies.
    str_message : str
        Part of the message expected.
    """
    with pytest.raises(ValueError, match=str_message):
        _checked_bodies(limits, cls_body=Lmt)
