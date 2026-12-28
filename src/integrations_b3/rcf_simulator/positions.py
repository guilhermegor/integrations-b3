"""The lines of a portfolio, shaped as B3's JSON, so the same types are read and sent.

References
----------
.. [1] B3. *Manual Webservice, API RCF (Risco de Capital de Fundo)*, version 1.0, January 2025,
   section 3.1.5, p. 19-20.
   https://www.b3.com.br/lumis/portal/file/fileDownload.jsp?fileId=8AE490CA93CEEB9201953D2DD6962A0F
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from typing import get_type_hints

from integrations_b3._internal.utils.typing import TypeChecker, type_checker
from integrations_b3._internal.utils.typing.validate import validate_type


class _Checked(metaclass=TypeChecker):
    """Base of the request data: refuses a field of another type."""

    def __post_init__(self) -> None:
        """Check each field, which the generated constructor would accept as it comes."""
        for str_name, obj_hint in get_type_hints(type(self)).items():
            _require_type(getattr(self, str_name), obj_hint=obj_hint, str_name=str_name)


@type_checker
def _require_type(obj_value: object, *, obj_hint: object, str_name: str) -> None:
    """Refuse a value of another type, and a ``datetime`` where a date goes.

    A ``datetime`` is a ``date`` to the checker, and would be sent with its time.

    Parameters
    ----------
    obj_value : object
        The value.
    obj_hint : object
        The annotation of the field.
    str_name : str
        Name of the field.

    Raises
    ------
    TypeError
        If the value is of another type.
    """
    validate_type(obj_value, expected_type=obj_hint, param_name=str_name)
    if isinstance(obj_value, datetime):
        raise TypeError(f"{str_name}: give a date, not a datetime")


@dataclass(frozen=True)
class Security(_Checked):
    """``security`` of a position (manual, section 3.1.5, p. 19).

    Attributes
    ----------
    symbol : str or None
        Trading code.
    """

    symbol: str | None = None


@dataclass(frozen=True)
class SecurityGroup(_Checked):
    """``securityGroup`` of a position (manual, section 3.1.5, p. 19).

    Attributes
    ----------
    position_type_id : int or None
        Kind of position, as in :class:`InstrumentGroup`.
    """

    position_type_id: int | None = None


@dataclass(frozen=True)
class Collateral(_Checked):
    """``collateral`` of a position (manual, section 3.1.5, p. 19).

    Attributes
    ----------
    position_quantity : decimal.Decimal or None
        Quantity deposited.
    """

    position_quantity: Decimal | None = None


@dataclass(frozen=True)
class Position(_Checked):
    """``position`` of a portfolio line, field by field (manual, section 3.1.5, p. 19-20).

    Attributes
    ----------
    position_identification : int or None
        Identifies a copied position, so it can be excluded.
    eligible_for_collateral_indicator : bool or None
        As B3 names it.
    covered_quantity : decimal.Decimal or None
        Covered quantity.
    trade_date : datetime.date or None
        Trade date.
    finality_code : int or None
        As B3 names it.
    long_price : decimal.Decimal or None
        Price of the bought side.
    long_quantity : decimal.Decimal or None
        Quantity bought.
    maturity_date : datetime.date or None
        Maturity.
    short_price : decimal.Decimal or None
        Price of the sold side.
    short_quantity : decimal.Decimal or None
        Quantity sold.
    side_indicator : bool or None
        As B3 names it.
    start_date : datetime.date or None
        Start date.
    """

    position_identification: int | None = None
    eligible_for_collateral_indicator: bool | None = None
    covered_quantity: Decimal | None = None
    trade_date: date | None = None
    finality_code: int | None = None
    long_price: Decimal | None = None
    long_quantity: Decimal | None = None
    maturity_date: date | None = None
    short_price: Decimal | None = None
    short_quantity: Decimal | None = None
    side_indicator: bool | None = None
    start_date: date | None = None


@dataclass(frozen=True)
class SwapLeg(_Checked):
    """One leg of a swap (manual, section 3.1.5, p. 20).

    Attributes
    ----------
    current_value : decimal.Decimal or None
        Current value.
    leg_additive_spread_value : decimal.Decimal or None
        Additive spread.
    leg_percentage : decimal.Decimal or None
        Percentage.
    otc_indicator_code : str or None
        Indicator, such as ``PRE``.
    start_price : decimal.Decimal or None
        Start price.
    swap_leg_type : int or None
        As B3 names it.
    """

    current_value: Decimal | None = None
    leg_additive_spread_value: Decimal | None = None
    leg_percentage: Decimal | None = None
    otc_indicator_code: str | None = None
    start_price: Decimal | None = None
    swap_leg_type: int | None = None


@dataclass(frozen=True)
class OptionBarrier(_Checked):
    """One barrier of an option (manual, section 3.1.5, p. 20).

    Attributes
    ----------
    barrier_type : int or None
        As B3 names it.
    barrier_value : decimal.Decimal or None
        Barrier.
    """

    barrier_type: int | None = None
    barrier_value: Decimal | None = None


@dataclass(frozen=True)
class Option(_Checked):
    """``option`` of an OTC contract (manual, section 3.1.5, p. 20).

    Attributes
    ----------
    rebate_price : decimal.Decimal or None
        Rebate.
    strike_price : decimal.Decimal or None
        Strike.
    """

    rebate_price: Decimal | None = None
    strike_price: Decimal | None = None


@dataclass(frozen=True)
class OtcContract(_Checked):
    """``otcContract`` of a position (manual, section 3.1.5, p. 20).

    Attributes
    ----------
    start_price : decimal.Decimal or None
        Start price.
    notional_value : decimal.Decimal or None
        Notional.
    underlying_symbol : str or None
        Underlying.
    contract_code : str or None
        Contract.
    swap_legs : tuple of SwapLeg
        Legs of a swap.
    option_barriers : tuple of OptionBarrier
        Barriers of an option.
    option : Option or None
        Option.
    """

    start_price: Decimal | None = None
    notional_value: Decimal | None = None
    underlying_symbol: str | None = None
    contract_code: str | None = None
    swap_legs: tuple[SwapLeg, ...] = ()
    option_barriers: tuple[OptionBarrier, ...] = ()
    option: Option | None = None


@dataclass(frozen=True)
class SecurityLending(_Checked):
    """``securityLending`` of a position (manual, section 3.1.5, p. 20).

    Attributes
    ----------
    antecipated_position_indicator : bool or None
        As B3 spells it.
    unlock_date : datetime.date or None
        Unlock date.
    underlying_symbol : str or None
        Underlying.
    """

    antecipated_position_indicator: bool | None = None
    unlock_date: date | None = None
    underlying_symbol: str | None = None


@dataclass(frozen=True)
class RiskPosition(_Checked):
    """One line of a portfolio, shaped as B3's JSON (manual, section 3.1.5, p. 19-20).

    Which parts each kind of instrument needs is not in the manual: B3 judges it.

    Attributes
    ----------
    security : Security or None
        Instrument.
    security_group : SecurityGroup or None
        Kind of position.
    collateral : Collateral or None
        Deposited as collateral.
    position : Position or None
        Quantities and prices.
    otc_contract : OtcContract or None
        OTC derivative.
    security_lending : SecurityLending or None
        Securities lending.
    """

    security: Security | None = None
    security_group: SecurityGroup | None = None
    collateral: Collateral | None = None
    position: Position | None = None
    otc_contract: OtcContract | None = None
    security_lending: SecurityLending | None = None
