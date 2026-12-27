"""Client of B3's public margin simulator (CORE), which needs no login.

The simulator computes the margin of a hypothetical portfolio with the clearing house's own
risk engine, on the prices and scenarios of the last session.

References
----------
.. [1] B3. *Margin simulator*. https://simulador.b3.com.br/
"""

from __future__ import annotations

from collections.abc import Iterator, Mapping, Sequence
from dataclasses import dataclass, fields
from decimal import Decimal
from typing import TypeVar, cast, get_type_hints

from integrations_b3._internal.utils.http_client import request_json
from integrations_b3._internal.utils.typing import TypeChecker, type_checker
from integrations_b3._internal.utils.typing.validate import validate_type
from integrations_b3.errors import RequestError, SimulationError


MAX_POSITIONS = 20
_STR_BASE_URL = "https://simulador.b3.com.br/api/cors-app/web/V1.0"
_FLOAT_TIMEOUT = 30.0
_INT_STATUS_OK = 0
_STR_REFUSED = "calculation refused"
_T = TypeVar("_T")


@dataclass(frozen=True)
class SymbolGroup(metaclass=TypeChecker):
    """Symbols the simulator accepts for one kind of position.

    Attributes
    ----------
    position_type : int
        ``0`` for a position, ``1`` for an asset deposited as collateral.
    security_type : int
        B3's code for the kind of instrument.
    symbols : tuple of str
        Trading codes.
    """

    position_type: int
    security_type: int
    symbols: tuple[str, ...]


@dataclass(frozen=True)
class ReferenceData(metaclass=TypeChecker):
    """What the simulator needs before a calculation.

    Attributes
    ----------
    token : str
        Identifies the session of prices; a calculation is refused without a current one.
    liquidity_resource_limit : decimal.Decimal
        Largest liquidity resource a calculation accepts.
    groups : tuple of SymbolGroup
        Accepted symbols.
    """

    token: str
    liquidity_resource_limit: Decimal
    groups: tuple[SymbolGroup, ...]


@dataclass(frozen=True)
class RiskPosition(metaclass=TypeChecker):
    """One line of the portfolio.

    Attributes
    ----------
    symbol : str
        Trading code, such as ``DI1F29``.
    long_quantity : int
        Contracts or shares bought.
    short_quantity : int
        Contracts or shares sold.
    position_type : int
        See :class:`SymbolGroup`.
    long_price : decimal.Decimal
        Price of the bought side; zero uses B3's.
    short_price : decimal.Decimal
        Price of the sold side; zero uses B3's.
    """

    symbol: str
    long_quantity: int = 0
    short_quantity: int = 0
    position_type: int = 0
    long_price: Decimal = Decimal(0)
    short_price: Decimal = Decimal(0)

    def __post_init__(self) -> None:
        """Refuse a field of another type, which the generated constructor would accept."""
        dict_hints = get_type_hints(type(self))
        for cls_field in fields(self):
            validate_type(
                getattr(self, cls_field.name),
                expected_type=dict_hints[cls_field.name],
                param_name=cls_field.name,
            )


@dataclass(frozen=True)
class MarginResult(metaclass=TypeChecker):
    """Margin of a portfolio, in reais.

    Attributes
    ----------
    risk_without_collateral : decimal.Decimal
        Margin required before any collateral, as a positive amount.
    total_collateral_value : decimal.Decimal
        Value given to the collateral.
    total_deficit_surplus : decimal.Decimal
        Collateral minus margin: negative is a margin call.
    liquidity_resource : decimal.Decimal
        Liquidity resource used.
    scenario_id : int
        B3's identifier of the worst scenario.
    """

    risk_without_collateral: Decimal
    total_collateral_value: Decimal
    total_deficit_surplus: Decimal
    liquidity_resource: Decimal
    scenario_id: int


@type_checker
def fetch_reference_data(*, timeout: float = _FLOAT_TIMEOUT) -> ReferenceData:
    """Fetch the current token and the accepted symbols.

    Parameters
    ----------
    timeout : float, optional
        Seconds to wait for each part of the answer.

    Returns
    -------
    ReferenceData
        Pass it to :func:`calculate_risk` to run several calculations with one token.

    Raises
    ------
    RequestError
        If the simulator refuses the call or answers in another format.
    """
    dict_data = _section(
        request_json("GET", str_url=f"{_STR_BASE_URL}/ReferenceData", float_timeout=timeout),
        str_name="ReferenceData",
    )
    return ReferenceData(
        token=_field(dict_data, str_name="referenceDataToken", cls_type=str),
        liquidity_resource_limit=_amount(dict_data, str_name="liquidityResourceLimit"),
        groups=tuple(_read_groups(_field(dict_data, str_name="SecurityGroupList", cls_type=list))),
    )


@type_checker
def calculate_risk(
    positions: Sequence[RiskPosition],
    *,
    reference_data: ReferenceData | None = None,
    liquidity_resource: int = 0,
    timeout: float = _FLOAT_TIMEOUT,
) -> MarginResult:
    """Calculate the margin of a portfolio.

    Parameters
    ----------
    positions : Sequence[RiskPosition]
        The portfolio, with 1 to :data:`MAX_POSITIONS` lines.
    reference_data : ReferenceData or None, optional
        Reuses a token already fetched; ``None`` fetches one.
    liquidity_resource : int, optional
        Liquidity resource, in reais.
    timeout : float, optional
        Seconds to wait for each part of the answer.

    Returns
    -------
    MarginResult
        The margin, with ``Decimal`` amounts.

    Raises
    ------
    ValueError
        If the portfolio has no line or too many, or a price has more digits than JSON keeps.
    SimulationError
        If the simulator answers without calculating, as for an unknown symbol. The message is
        B3's.
    RequestError
        If the simulator refuses the call or answers in another format.
    """
    if not 1 <= len(positions) <= MAX_POSITIONS:
        raise ValueError(f"a portfolio has 1 to {MAX_POSITIONS} positions, got {len(positions)}")
    cls_reference = reference_data or fetch_reference_data(timeout=timeout)
    obj_answer = request_json(
        "POST",
        str_url=f"{_STR_BASE_URL}/RiskCalculation",
        float_timeout=timeout,
        json_body={
            "ReferenceData": {"referenceDataToken": cls_reference.token},
            "LiquidityResource": {"value": liquidity_resource},
            "RiskPositionList": [_position_body(cls_position) for cls_position in positions],
        },
    )
    return _read_result(obj_answer)


@type_checker
def _position_body(cls_position: RiskPosition) -> dict[str, dict[str, object]]:
    """Return one position in the simulator's format.

    Parameters
    ----------
    cls_position : RiskPosition
        One line of the portfolio.

    Returns
    -------
    dict[str, dict[str, object]]
        The body of that line.
    """
    return {
        "Security": {"symbol": cls_position.symbol},
        "SecurityGroup": {"positionTypeCode": cls_position.position_type},
        "Position": {
            "longQuantity": cls_position.long_quantity,
            "shortQuantity": cls_position.short_quantity,
            "longPrice": _json_number(cls_position.long_price),
            "shortPrice": _json_number(cls_position.short_price),
        },
    }


@type_checker
def _json_number(decimal_price: Decimal) -> float:
    """Convert a price for the JSON body, refused when a digit would be lost.

    Parameters
    ----------
    decimal_price : Decimal
        The price.

    Returns
    -------
    float
        A number that is written with the same digits.

    Raises
    ------
    ValueError
        If the price is not finite or has more digits than a ``float`` keeps.
    """
    float_price = float(decimal_price)
    if not decimal_price.is_finite() or Decimal(repr(float_price)) != decimal_price:
        raise ValueError(f"price {decimal_price} cannot be sent exactly, quantize it first")
    return float_price


@type_checker
def _section(obj_answer: object, *, str_name: str) -> Mapping[str, object]:
    """Return one named object of an answer.

    Parameters
    ----------
    obj_answer : object
        The parsed answer.
    str_name : str
        Name of the object.

    Returns
    -------
    Mapping[str, object]
        That object.

    Raises
    ------
    RequestError
        If the answer does not have it.
    """
    obj_section = obj_answer.get(str_name) if isinstance(obj_answer, dict) else None
    if not isinstance(obj_section, dict):
        raise RequestError(f"{str_name}: missing from the simulator's answer")
    return obj_section


@type_checker
def _read_groups(list_groups: list[object]) -> Iterator[SymbolGroup]:
    """Yield the accepted symbols, one group at a time.

    Parameters
    ----------
    list_groups : list[object]
        The list the simulator sent.

    Yields
    ------
    SymbolGroup
        One group.
    """
    for obj_group in list_groups:
        dict_group = _typed(obj_group, cls_type=dict, str_name="SecurityGroupList")
        list_symbols = _field(dict_group, str_name="symbolList", cls_type=list)
        yield SymbolGroup(
            position_type=_field(dict_group, str_name="positionTypeCode", cls_type=int),
            security_type=_field(dict_group, str_name="securityTypeCode", cls_type=int),
            symbols=tuple(_typed(s, cls_type=str, str_name="symbolList") for s in list_symbols),
        )


@type_checker
def _read_result(obj_answer: object) -> MarginResult:
    """Return the margin, or raise B3's reason for not calculating it.

    Parameters
    ----------
    obj_answer : object
        The parsed answer.

    Returns
    -------
    MarginResult
        The margin.

    Raises
    ------
    SimulationError
        If B3 did not calculate it.
    """
    dict_risk = _section(obj_answer, str_name="Risk")
    if _field(dict_risk, str_name="calculationStatus", cls_type=int) != _INT_STATUS_OK:
        raise SimulationError(_refusal(cast("dict[str, object]", obj_answer)))
    return _margin(dict_risk)


@type_checker
def _margin(dict_risk: Mapping[str, object]) -> MarginResult:
    """Read the amounts of a calculation that ran.

    Parameters
    ----------
    dict_risk : Mapping[str, object]
        The ``Risk`` object of the answer.

    Returns
    -------
    MarginResult
        The margin.

    """
    return MarginResult(
        risk_without_collateral=_amount(dict_risk, str_name="riskWithoutCollateral"),
        total_collateral_value=_amount(dict_risk, str_name="totalCollateralValue"),
        total_deficit_surplus=_amount(dict_risk, str_name="totalDeficitSurplus"),
        liquidity_resource=_amount(dict_risk, str_name="liquidityResource"),
        scenario_id=_field(dict_risk, str_name="scenarioId", cls_type=int),
    )


@type_checker
def _typed(obj_value: object, *, cls_type: type[_T], str_name: str) -> _T:
    """Return a value of the answer, refused when its type is another one.

    Parameters
    ----------
    obj_value : object
        The value.
    cls_type : type[_T]
        The exact type it must have, so that ``True`` is not an ``int``.
    str_name : str
        Its name, for the message.

    Returns
    -------
    _T
        The same value.

    Raises
    ------
    RequestError
        If the type is another one.
    """
    if type(obj_value) is not cls_type:
        raise RequestError(f"{str_name}: unexpected value in the simulator's answer")
    return obj_value


@type_checker
def _field(dict_section: Mapping[str, object], *, str_name: str, cls_type: type[_T]) -> _T:
    """Return one field of the answer, refused when it is missing or has another type.

    Parameters
    ----------
    dict_section : Mapping[str, object]
        The object that has the field.
    str_name : str
        Name of the field.
    cls_type : type[_T]
        The exact type it must have.

    Returns
    -------
    _T
        The value.
    """
    return _typed(dict_section.get(str_name), cls_type=cls_type, str_name=str_name)


@type_checker
def _amount(dict_section: Mapping[str, object], *, str_name: str) -> Decimal:
    """Return one amount of the answer, which the JSON may bring without decimals.

    Parameters
    ----------
    dict_section : Mapping[str, object]
        The object that has the amount.
    str_name : str
        Name of the field.

    Returns
    -------
    Decimal
        The exact amount.
    """
    obj_value = dict_section.get(str_name)
    if type(obj_value) is int:
        return Decimal(obj_value)
    return _typed(obj_value, cls_type=Decimal, str_name=str_name)


@type_checker
def _refusal(dict_answer: Mapping[str, object]) -> str:
    """Join the messages B3 sends with a calculation it did not run.

    Parameters
    ----------
    dict_answer : Mapping[str, object]
        The parsed answer.

    Returns
    -------
    str
        The messages, or a generic one when B3 sent none.
    """
    str_name = "BusinessStatusList"
    obj_status = dict_answer.get(str_name)
    obj_list = [] if obj_status is None else obj_status
    list_status = _typed(obj_list, cls_type=list, str_name=str_name)
    list_dicts = [_typed(d, cls_type=dict, str_name=str_name) for d in list_status]
    return (
        "; ".join(_field(d, str_name="description", cls_type=str) for d in list_dicts)
        or _STR_REFUSED
    )
