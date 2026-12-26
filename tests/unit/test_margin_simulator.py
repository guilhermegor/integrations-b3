"""Tests of the margin simulator client, on answers recorded from the live service."""

from decimal import Decimal
import json

import pytest
import responses

from integrations_b3.errors import RequestError, SimulationError
from integrations_b3.margin_simulator import (
    MAX_POSITIONS,
    ReferenceData,
    RiskPosition,
    SymbolGroup,
    calculate_risk,
    fetch_reference_data,
)


_STR_BASE_URL = "https://simulador.b3.com.br/api/cors-app/web/V1.0"
_STR_REFERENCE = (
    '{"ReferenceData": {"referenceDataToken": "token-1", "liquidityResourceLimit": 7500000000,'
    ' "SecurityGroupList": [{"positionTypeCode": 0, "securityTypeCode": 0,'
    ' "symbolList": ["DI1F29", "WING27"]}]}}'
)
_STR_RISK = (
    '{"Risk": {"totalDeficitSurplus": -3334.3050812451256, "worstCaseSubPortfolio": 0,'
    ' "totalCollateralValue": 0.0, "riskWithoutCollateral": 3334.3050812451256,'
    ' "liquidityResource": 0.0, "calculationStatus": 0, "scenarioId": 8525},'
    ' "BusinessStatusList": null}'
)
_STR_REFUSED = (
    '{"Risk": {"riskWithoutCollateral": null, "calculationStatus": 1, "scenarioId": null},'
    ' "BusinessStatusList": [{"description": "XXXX99[1] is not ok: symbol invalid"}]}'
)
_CLS_REFERENCE = ReferenceData(
    token="t",  # noqa: S106 -- a price-session id, not a credential
    liquidity_resource_limit=Decimal(0),
    groups=(),
)
_LIST_ONE = [RiskPosition("DI1F29", long_quantity=1)]


@responses.activate
def test_fetch_reference_data_reads_token_limit_and_symbols() -> None:
    """The answer becomes typed data."""
    responses.get(f"{_STR_BASE_URL}/ReferenceData", body=_STR_REFERENCE)
    assert fetch_reference_data() == ReferenceData(
        token="token-1",  # noqa: S106 -- a price-session id, not a credential
        liquidity_resource_limit=Decimal(7500000000),
        groups=(SymbolGroup(position_type=0, security_type=0, symbols=("DI1F29", "WING27")),),
    )


@pytest.mark.parametrize("str_body", ["[]", "{}", '{"ReferenceData": {}}'])
@responses.activate
def test_fetch_reference_data_unknown_format_raises(*, str_body: str) -> None:
    """An answer in another format is an error, never partial data.

    Parameters
    ----------
    str_body : str
        Body of the answer.
    """
    responses.get(f"{_STR_BASE_URL}/ReferenceData", body=str_body)
    with pytest.raises(RequestError, match="[Rr]eferenceData"):
        fetch_reference_data()


@pytest.mark.parametrize(
    ("str_field", "expected"),
    [
        ("risk_without_collateral", Decimal("3334.3050812451256")),
        ("total_deficit_surplus", Decimal("-3334.3050812451256")),
        ("scenario_id", 8525),
    ],
)
@responses.activate
def test_calculate_risk_reads_the_margin_exactly(
    *, str_field: str, expected: Decimal | int
) -> None:
    """Amounts keep every digit B3 sends.

    Parameters
    ----------
    str_field : str
        Field of the result.
    expected : Decimal | int
        Its value.
    """
    responses.post(f"{_STR_BASE_URL}/RiskCalculation", body=_STR_RISK)
    cls_result = calculate_risk(_LIST_ONE, reference_data=_CLS_REFERENCE)
    assert getattr(cls_result, str_field) == expected


@responses.activate
def test_calculate_risk_sends_the_portfolio_in_the_format_of_b3() -> None:
    """The body has the token and one entry per position."""
    cls_call = responses.post(f"{_STR_BASE_URL}/RiskCalculation", body=_STR_RISK)
    calculate_risk([RiskPosition("PETR4", short_quantity=100)], reference_data=_CLS_REFERENCE)
    assert json.loads(cls_call.calls[0].request.body) == {
        "ReferenceData": {"referenceDataToken": "t"},
        "LiquidityResource": {"value": 0},
        "RiskPositionList": [
            {
                "Security": {"symbol": "PETR4"},
                "SecurityGroup": {"positionTypeCode": 0},
                "Position": {
                    "longQuantity": 0,
                    "shortQuantity": 100,
                    "longPrice": 0.0,
                    "shortPrice": 0.0,
                },
            }
        ],
    }


@responses.activate
def test_calculate_risk_without_reference_data_fetches_it() -> None:
    """A single calculation needs nothing but the portfolio."""
    responses.get(f"{_STR_BASE_URL}/ReferenceData", body=_STR_REFERENCE)
    cls_call = responses.post(f"{_STR_BASE_URL}/RiskCalculation", body=_STR_RISK)
    calculate_risk(_LIST_ONE)
    assert b'"referenceDataToken": "token-1"' in cls_call.calls[0].request.body


@responses.activate
def test_calculate_risk_refused_symbol_raises_the_reason_of_b3() -> None:
    """B3 answers 200 for an unknown symbol; the client raises instead of returning blanks."""
    responses.post(f"{_STR_BASE_URL}/RiskCalculation", body=_STR_REFUSED)
    with pytest.raises(SimulationError, match="XXXX99.* symbol invalid"):
        calculate_risk([RiskPosition("XXXX99", long_quantity=1)], reference_data=_CLS_REFERENCE)


@pytest.mark.parametrize("int_size", [0, MAX_POSITIONS + 1])
def test_calculate_risk_portfolio_size_out_of_range_raises(*, int_size: int) -> None:
    """The size is refused before any call.

    Parameters
    ----------
    int_size : int
        Number of positions.
    """
    with pytest.raises(ValueError, match=f"got {int_size}"):
        calculate_risk(_LIST_ONE * int_size)


@pytest.mark.parametrize(
    ("str_old", "str_new"),
    [
        ('"token-1"', "null"),
        ("7500000000", '"NaN"'),
        ('"positionTypeCode": 0', '"positionTypeCode": true'),
        ('["DI1F29", "WING27"]', '"DI1F29"'),
        ('["DI1F29", "WING27"]', "[null]"),
        ('[{"positionTypeCode"', '[1, {"positionTypeCode"'),
    ],
)
@responses.activate
def test_fetch_reference_data_value_of_another_type_raises(*, str_old: str, str_new: str) -> None:
    """A wrong type inside the answer is an error, never a half-filled result.

    Parameters
    ----------
    str_old : str
        Text of the recorded answer to replace.
    str_new : str
        The wrong value.
    """
    responses.get(f"{_STR_BASE_URL}/ReferenceData", body=_STR_REFERENCE.replace(str_old, str_new))
    with pytest.raises(RequestError, match="unexpected value"):
        fetch_reference_data()


@pytest.mark.parametrize(
    ("str_old", "str_new"),
    [
        ("8525", "null"),
        ('"calculationStatus": 0', '"calculationStatus": false'),
        ('"riskWithoutCollateral": 3334.3050812451256', '"riskWithoutCollateral": NaN'),
        ('"riskWithoutCollateral": 3334.3050812451256', '"riskWithoutCollateral": "Infinity"'),
    ],
)
@responses.activate
def test_calculate_risk_value_of_another_type_raises(*, str_old: str, str_new: str) -> None:
    """An amount that is not a number, or a missing scenario, is an error.

    Parameters
    ----------
    str_old : str
        Text of the recorded answer to replace.
    str_new : str
        The wrong value.
    """
    responses.post(f"{_STR_BASE_URL}/RiskCalculation", body=_STR_RISK.replace(str_old, str_new))
    with pytest.raises(RequestError, match="unexpected value"):
        calculate_risk(_LIST_ONE, reference_data=_CLS_REFERENCE)


@responses.activate
def test_calculate_risk_amount_never_passes_through_a_float() -> None:
    """More digits than a binary float holds survive."""
    responses.post(
        f"{_STR_BASE_URL}/RiskCalculation",
        body=_STR_RISK.replace(": 3334.3050812451256", ": 3334.3050812451256789"),
    )
    cls_result = calculate_risk(_LIST_ONE, reference_data=_CLS_REFERENCE)
    assert cls_result.risk_without_collateral == Decimal("3334.3050812451256789")


@pytest.mark.parametrize(
    "str_list",
    ['"refused"', '["refused"]', '[{"description": null}]', "false", "0", '""', "{}"],
)
@responses.activate
def test_calculate_risk_malformed_refusal_stays_in_the_error_family(*, str_list: str) -> None:
    """A refusal in another format raises an error of the package.

    Parameters
    ----------
    str_list : str
        The malformed list of messages.
    """
    responses.post(
        f"{_STR_BASE_URL}/RiskCalculation",
        body=f'{{"Risk": {{"calculationStatus": 1}}, "BusinessStatusList": {str_list}}}',
    )
    with pytest.raises(RequestError, match="unexpected value"):
        calculate_risk(_LIST_ONE, reference_data=_CLS_REFERENCE)


@responses.activate
def test_calculate_risk_refusal_without_messages_has_a_generic_reason() -> None:
    """B3 may refuse without saying why."""
    responses.post(
        f"{_STR_BASE_URL}/RiskCalculation",
        body='{"Risk": {"calculationStatus": 1}, "BusinessStatusList": null}',
    )
    with pytest.raises(SimulationError, match="calculation refused"):
        calculate_risk(_LIST_ONE, reference_data=_CLS_REFERENCE)


def test_risk_position_quantity_of_another_type_raises() -> None:
    """A mistyped position is refused when it is built."""
    with pytest.raises(TypeError, match="ong_quantity value"):
        RiskPosition("DI1F29", long_quantity="1")


@responses.activate
def test_calculate_risk_sends_the_price_with_the_same_digits() -> None:
    """The price in the body is the price the caller gave."""
    cls_call = responses.post(f"{_STR_BASE_URL}/RiskCalculation", body=_STR_RISK)
    cls_position = RiskPosition("PETR4", long_quantity=100, long_price=Decimal("38.10"))
    calculate_risk([cls_position], reference_data=_CLS_REFERENCE)
    dict_body = json.loads(cls_call.calls[0].request.body, parse_float=Decimal)
    assert dict_body["RiskPositionList"][0]["Position"]["longPrice"] == Decimal("38.10")


@pytest.mark.parametrize("str_price", ["0.1000000000000000055", "NaN", "Infinity"])
def test_calculate_risk_price_that_would_change_raises(*, str_price: str) -> None:
    """A price is refused before it is rounded.

    Parameters
    ----------
    str_price : str
        The price.
    """
    cls_position = RiskPosition("PETR4", long_quantity=100, long_price=Decimal(str_price))
    with pytest.raises(ValueError, match="cannot be sent"):
        calculate_risk([cls_position], reference_data=_CLS_REFERENCE)
