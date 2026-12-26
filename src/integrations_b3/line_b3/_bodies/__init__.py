"""The write bodies guide v5 describes field by field, and the check made before sending one.

The names are B3's own. A subject package exports the types its functions take.

References
----------
.. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, sections 2, 5.2, 5.4, 5.5 and 5.7,
   p. 5-6, 19-21, 25-27, 32-33 and 38-40.
   https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from decimal import Decimal
from typing import TypedDict

from integrations_b3._internal.utils.http_client import INT_EXPONENT_LIMIT
from integrations_b3._internal.utils.typing import type_checker


SpxiLmt = TypedDict(  # noqa: UP013 -- a class would break N815 on B3's camelCase
    "SpxiLmt",
    {
        "instrumentId": int,
        "symbol": str,
        "spci": Decimal | int,
        "spvi": Decimal | int,
        "isRemoved": bool,
    },
)
TmoxLmt = TypedDict(  # noqa: UP013 -- a class would break N815 on B3's camelCase
    "TmoxLmt",
    {
        "instrumentId": int,
        "symbol": str,
        "tmoc": Decimal | int,
        "tmov": Decimal | int,
        "isRemoved": bool,
    },
)
BrpxLmt = TypedDict(  # noqa: UP013 -- a class would break N815 on B3's camelCase
    "BrpxLmt",
    {
        "instrumentId": int,
        "symbol": str,
        "brpc": Decimal | int,
        "brpv": Decimal | int,
        "isRemoved": bool,
    },
)
StdLmt = TypedDict(  # noqa: UP013 -- a class would break N815 on B3's camelCase
    "StdLmt",
    {
        "instrumentId": int,
        "instrumentSymbol": str,
        "stdBroker": Decimal | int,
        "isRemoved": bool,
    },
)
MktaLmt = TypedDict(  # noqa: UP013 -- a class would break N815 on B3's camelCase
    "MktaLmt",
    {
        "authorized": int,
        "groupId": int,
        "tmoc": Decimal | int,
        "tmov": Decimal | int,
        "brpc": Decimal | int,
        "brpv": Decimal | int,
        "spci": Decimal | int,
        "spvi": Decimal | int,
    },
)
Lmt = TypedDict(  # noqa: UP013 -- a class would break N815 on B3's camelCase
    "Lmt",
    {
        "sfd": Decimal | int,
        "sdp": Decimal | int,
        "rmkt": Decimal | int,
        "rmktn": Decimal | int,
        "irmkt": Decimal | int,
        "spvd": Decimal | int,
        "sfdCap": Decimal | int,
        "sdpCap": Decimal | int,
        "rmktCap": Decimal | int,
        "rmktnCap": Decimal | int,
        "spvdCap": Decimal | int,
        "sfdCarrying": Decimal | int,
        "sdpCarrying": Decimal | int,
        "rmktCarrying": Decimal | int,
        "rmktnCarrying": Decimal | int,
        "spvdCarrying": Decimal | int,
        "sfdProfile": Decimal | int,
        "sdpProfile": Decimal | int,
        "rmktProfile": Decimal | int,
        "rmktnProfile": Decimal | int,
        "irmktProfile": Decimal | int,
        "spvdProfile": Decimal | int,
        "sfdCapAggregated": Decimal | int,
        "sdpCapAggregated": Decimal | int,
        "rmktCapAggregated": Decimal | int,
        "rmktnCapAggregated": Decimal | int,
        "spvdCapAggregated": Decimal | int,
        "rma": Decimal | int,
        "rmaBrk": Decimal | int,
        "rmaCap": Decimal | int,
        "rmaProfile": Decimal | int,
        "rmaBrkProfile": Decimal | int,
        "rmaCapAggregated": Decimal | int,
    },
    total=False,
)

_DICT_FITS = {
    bool: lambda obj_value: type(obj_value) is bool,
    int: lambda obj_value: type(obj_value) is int,
    str: lambda obj_value: type(obj_value) is str and bool(obj_value.strip()),
    Decimal | int: lambda obj_value: (
        type(obj_value) is int
        or (
            isinstance(obj_value, Decimal)
            and obj_value.is_finite()
            and abs(int(obj_value.as_tuple().exponent)) <= INT_EXPONENT_LIMIT
        )
    ),
}


@type_checker
def _checked_body(limit: Mapping[str, object], *, cls_body: type) -> dict[str, object]:
    """Return a copy of one body, refused when a name or a value is not the guide's.

    Parameters
    ----------
    limit : Mapping[str, object]
        The body.
    cls_body : type
        The ``TypedDict`` it must follow.

    Returns
    -------
    dict[str, object]
        The body to send.

    Raises
    ------
    ValueError
        If it is empty, has an unknown field, lacks a required one or a value has another type.
        The message names the field and never its value.
    """
    if not limit:
        raise ValueError(f"{cls_body.__name__}: empty, so it sets nothing")
    _refuse_names(limit, cls_body=cls_body)
    _refuse_values(limit, cls_body=cls_body)
    return dict(limit)


@type_checker
def _refuse_names(limit: Mapping[str, object], *, cls_body: type) -> None:
    """Refuse a field the body does not have, or the lack of one it requires.

    Parameters
    ----------
    limit : Mapping[str, object]
        The body.
    cls_body : type
        The ``TypedDict`` it must follow.

    Raises
    ------
    ValueError
        If a name is unknown or a required one is missing.
    """
    list_problems = [
        f"unknown field {str_name!r}"
        for str_name in sorted(set(limit) - set(cls_body.__annotations__))
    ] + [
        f"missing field {str_name!r}"
        for str_name in sorted(cls_body.__dict__["__required_keys__"] - set(limit))
    ]
    if list_problems:
        raise ValueError(f"{cls_body.__name__}: {', '.join(list_problems)}")


@type_checker
def _refuse_values(limit: Mapping[str, object], *, cls_body: type) -> None:
    """Refuse a value of another type than the field takes.

    Parameters
    ----------
    limit : Mapping[str, object]
        A body whose names were already checked.
    cls_body : type
        The ``TypedDict`` it must follow.

    Raises
    ------
    ValueError
        If a value has another type; the message never quotes it.
    """
    dict_hints = cls_body.__annotations__
    list_wrong = [
        repr(str_name)
        for str_name, obj_value in limit.items()
        if not _DICT_FITS[dict_hints[str_name]](obj_value)
    ]
    if list_wrong:
        raise ValueError(
            f"{cls_body.__name__}: field {', '.join(list_wrong)} has a value of the wrong type "
            "(amounts are a finite Decimal or an int, never a float)"
        )


@type_checker
def _checked_bodies(
    limits: Sequence[Mapping[str, object]], *, cls_body: type
) -> list[dict[str, object]]:
    """Check every body of a list before any of them is sent.

    Parameters
    ----------
    limits : Sequence[Mapping[str, object]]
        The bodies.
    cls_body : type
        The ``TypedDict`` they must follow.

    Returns
    -------
    list[dict[str, object]]
        The bodies to send.

    Raises
    ------
    ValueError
        If the list is empty or one body is refused.
    """
    if not limits:
        raise ValueError(f"{cls_body.__name__}: an empty list names nothing to change")
    return [_checked_body(limit, cls_body=cls_body) for limit in limits]
