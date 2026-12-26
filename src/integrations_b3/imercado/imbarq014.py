"""Reader of IMBARQ014, the collateral and required margin file of iMercado.

References
----------
.. [1] B3. *Layout do Relatorio IMBARQ014 - Informacoes de Garantias*, versao 1.0, 08/04/2022.
.. [2] B3. *ExternalCodeList iMercado Arquivos*, sheet ``YesOrNoIndicator``: 1 is yes, 2 is no.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from functools import partial
from pathlib import Path
import re
from typing import cast

from integrations_b3._internal.utils.fields import RecordFactory, convert_field
from integrations_b3._internal.utils.typing import TypeChecker, type_checker
from integrations_b3.errors import LayoutError


_INT_LINE_LENGTH = 1000
_STR_HEADER = "00IMBARQ014"
_STR_TRAILER = "99IMBARQ014"
_DICT_FLAGS = {"1": True, "2": False, " ": None}


@dataclass(frozen=True)
class _CollateralRecord(metaclass=TypeChecker):
    """Fields that records 18 and 31 share, at the same positions.

    The layout gives ``valued_quantity``, ``distributed_quantity`` and ``blocked_quantity`` nine
    digits before the decimal point, and B3 cuts the digits above that: in its own example an
    accepted quantity of 2870147502.59 comes with a valued quantity of 870147502.59. The digits
    are missing from the file and cannot be recovered; the accepted quantity is another field.

    Attributes
    ----------
    record_type : str
        ``Tipo de Registro``.
    requester_participant_code : str
        ``Código do Participante Solicitante``.
    requester_investor_code : str
        ``Código do Investidor Solicitante``.
    requested_participant_code : str
        ``Código do Participante Solicitado``: the full trading or settlement participant in
        record 18, the custodian in record 31.
    requested_investor_code : str
        ``Código do Investidor Solicitado``, at that participant or custodian.
    reference_date : datetime.date
        ``Data Referência``.
    collateral_type_code : str
        ``Código do tipo da garantia``.
    instrument_code : str
        ``Código Instrumento``.
    instrument_source_code : str
        ``Código Origem Identificação Instrumento``.
    exchange_code : str
        ``Código Bolsa Valor``.
    coverage_purpose_code : str
        ``Finalidade de Cobertura``.
    holder_category_code : str
        ``Código Categoria Titular (MC, PNP, PL e CL)``.
    collateral_identifier : str
        ``Identificador de garantias``.
    collateral_number : str
        ``Número Garantia``.
    is_coverage : bool or None
        ``Identificador de cobertura S/N``; ``None`` when B3 sends it blank.
    is_holder : bool or None
        ``Indicador Titularidade (S/N)``; ``None`` when B3 sends it blank.
    maturity_date : datetime.date or None
        ``Data de vencimento``.
    deposited_quantity : decimal.Decimal
        ``Quantidade Depositada``.
    accepted_quantity : decimal.Decimal
        ``Quantidade Aceita``.
    valued_quantity : decimal.Decimal
        ``Quantidade Valorizada``.
    distributed_quantity : decimal.Decimal
        ``Quantidade Distribuída``.
    blocked_quantity : decimal.Decimal
        ``Quantidade Bloqueada``.
    isin : str
        ``ISIN``.
    portfolio_code : str
        ``Carteira``.
    collateral_value : decimal.Decimal
        ``Valor Garantias``.
    value_blocked_for_withdrawal : decimal.Decimal
        ``Valor Bloqueado para Retirada``.
    """

    record_type: str
    requester_participant_code: str
    requester_investor_code: str
    requested_participant_code: str
    requested_investor_code: str
    reference_date: date
    collateral_type_code: str
    instrument_code: str
    instrument_source_code: str
    exchange_code: str
    coverage_purpose_code: str
    holder_category_code: str
    collateral_identifier: str
    collateral_number: str
    is_coverage: bool | None
    is_holder: bool | None
    maturity_date: date | None
    deposited_quantity: Decimal
    accepted_quantity: Decimal
    valued_quantity: Decimal
    distributed_quantity: Decimal
    blocked_quantity: Decimal
    isin: str
    portfolio_code: str
    collateral_value: Decimal
    value_blocked_for_withdrawal: Decimal


@dataclass(frozen=True)
class DepositedCollateral(_CollateralRecord):
    """Record 18, ``Garantias aportadas``.

    The fields shared with record 31 are described in the base class.

    Attributes
    ----------
    custodian_code : str
        ``Código do Custodiante``.
    custodian_investor_code : str
        ``Código do Investidor no Custodiante``.
    """

    custodian_code: str
    custodian_investor_code: str


@dataclass(frozen=True)
class CustodianHolding(_CollateralRecord):
    """Record 31, shares and gold of the collateral portfolio at the custodians.

    The fields shared with record 18 are described in the base class.

    Attributes
    ----------
    clearing_participant_code : str
        ``Código do Participante de Negociação Pleno ou Participante de Liquidação``.
    clearing_investor_code : str
        ``Código do Investidor no Participante de Negociação Pleno ou Participante de
        Liquidação``.
    """

    clearing_participant_code: str
    clearing_investor_code: str


@dataclass(frozen=True)
class RequiredMargin(metaclass=TypeChecker):
    """Record 19, ``Margem Requerida`` of one investor account.

    Do not confuse the two margin amounts: ``risk_without_collateral`` (``Risco sem garantias``)
    is the margin required before any collateral; ``initial_margin_call`` (the layout's initial
    ``Chamada de Margem``) is only what is still missing after the deposited collateral.
    Amounts keep the value B3 sends.

    Attributes
    ----------
    record_type : str
        ``Tipo de Registro``.
    requester_participant_code : str
        ``Código do Participante Solicitante``.
    requester_investor_code : str
        ``Código do Investidor Solicitante``.
    requested_participant_code : str
        ``Código do Participante Solicitado``.
    requested_investor_code : str
        ``Código do Investidor Solicitado``.
    movement_date : datetime.date
        ``Data de Movimento``.
    coverage_purpose_code : str
        ``Finalidade de Cobertura``.
    risk_without_collateral : decimal.Decimal
        ``Risco sem garantias``, with the ``Sinal`` before it applied.
    initial_margin_call : decimal.Decimal
        The initial ``Chamada de Margem`` of the layout, positions 97-115.
    additional_margin_value : decimal.Decimal
        ``Valor da Margem Adicional``.
    total_collateral_value : decimal.Decimal
        ``Valor Total das Garantias``.
    permanent_losses : decimal.Decimal
        ``Perdas Permanentes``.
    transitory_losses : decimal.Decimal
        ``Perdas Transitórias``.
    collateral_balance : decimal.Decimal
        ``Saldo de Garantias``, with the ``Sinal`` before it applied.
    """

    record_type: str
    requester_participant_code: str
    requester_investor_code: str
    requested_participant_code: str
    requested_investor_code: str
    movement_date: date
    coverage_purpose_code: str
    risk_without_collateral: Decimal
    initial_margin_call: Decimal
    additional_margin_value: Decimal
    total_collateral_value: Decimal
    permanent_losses: Decimal
    transitory_losses: Decimal
    collateral_balance: Decimal


@dataclass(frozen=True)
class Imbarq014(metaclass=TypeChecker):
    """Content of one IMBARQ014 file, each tuple in the order of the file.

    Attributes
    ----------
    movement_date : datetime.date
        ``Data do movimento`` of the header.
    deposited_collateral : tuple of DepositedCollateral
        Records 18.
    custodian_holdings : tuple of CustodianHolding
        Records 31.
    required_margins : tuple of RequiredMargin
        Records 19.
    """

    movement_date: date
    deposited_collateral: tuple[DepositedCollateral, ...]
    custodian_holdings: tuple[CustodianHolding, ...]
    required_margins: tuple[RequiredMargin, ...]


@type_checker
def _date(str_raw: str, *, str_pattern: str) -> date:
    """Read a date written as year, month and day.

    Parameters
    ----------
    str_raw : str
        Text of the field.
    str_pattern : str
        Regular expression with one group for each part.

    Returns
    -------
    datetime.date
        The date.

    Raises
    ------
    ValueError
        If the text is not a date in that format.
    """
    cls_match = re.fullmatch(str_pattern, str_raw)
    if cls_match is None:
        raise ValueError(f"not a date: {str_raw!r}")
    return date(*map(int, cls_match.groups()))


_FN_HEADER_DATE = partial(_date, str_pattern=r"([0-9]{4})([0-9]{2})([0-9]{2})")
_FN_DATE = partial(_date, str_pattern=r"([0-9]{4})-([0-9]{2})-([0-9]{2})")


@type_checker
def _optional_date(str_raw: str) -> date | None:
    """Read a date that may be blank.

    Parameters
    ----------
    str_raw : str
        Text of the field.

    Returns
    -------
    datetime.date or None
        The date, or ``None`` when blank.

    Raises
    ------
    ValueError
        If the text is neither blank nor a date.
    """
    return _FN_DATE(str_raw) if str_raw.strip() else None


@type_checker
def _flag(str_raw: str) -> bool | None:
    """Read a yes or no indicator.

    Parameters
    ----------
    str_raw : str
        One character.

    Returns
    -------
    bool or None
        ``None`` when blank.

    Raises
    ------
    ValueError
        If it is another character.
    """
    if str_raw not in _DICT_FLAGS:
        raise ValueError(f"not a yes (1) or no (2) indicator: {str_raw!r}")
    return _DICT_FLAGS[str_raw]


@type_checker
def _number(str_raw: str, *, int_places: int) -> Decimal:
    """Read a number with implied decimal places.

    Parameters
    ----------
    str_raw : str
        Digits of the field.
    int_places : int
        How many of the last digits are decimals.

    Returns
    -------
    decimal.Decimal
        The exact number.

    Raises
    ------
    ValueError
        If the field is not made of digits only.
    """
    if not re.fullmatch("[0-9]+", str_raw):
        raise ValueError("not a number")
    return Decimal(f"{str_raw[:-int_places]}.{str_raw[-int_places:]}")


_FN_MONEY = partial(_number, int_places=2)
_FN_PRECISE = partial(_number, int_places=7)
_FN_QUANTITY = partial(_number, int_places=10)


@type_checker
def _signed_money(str_raw: str) -> Decimal:
    """Read a sign followed by an amount with two decimals.

    Parameters
    ----------
    str_raw : str
        ``+`` or ``-`` and then the digits.

    Returns
    -------
    decimal.Decimal
        The signed amount.

    Raises
    ------
    ValueError
        If the sign or the number is malformed.
    """
    if str_raw[0] not in "+-":
        raise ValueError(f"not a sign: {str_raw[0]!r}")
    decimal_amount = _FN_MONEY(str_raw[1:])
    return decimal_amount.copy_negate() if str_raw[0] == "-" else decimal_amount


_TUPLE_PARTIES = (
    ("record_type", 1, 2, str.strip),
    ("requester_participant_code", 3, 17, str.strip),
    ("requester_investor_code", 18, 32, str.strip),
    ("requested_participant_code", 33, 47, str.strip),
    ("requested_investor_code", 48, 62, str.strip),
)
_TUPLE_COLLATERAL = (
    *_TUPLE_PARTIES,
    ("reference_date", 63, 72, _FN_DATE),
    ("collateral_type_code", 73, 76, str.strip),
    ("instrument_code", 77, 111, str.strip),
    ("instrument_source_code", 112, 146, str.strip),
    ("exchange_code", 147, 150, str.strip),
    ("coverage_purpose_code", 151, 154, str.strip),
    ("holder_category_code", 155, 158, str.strip),
    ("collateral_identifier", 159, 178, str.strip),
    ("collateral_number", 179, 197, str.strip),
    ("is_coverage", 198, 198, _flag),
    ("is_holder", 199, 199, _flag),
    ("maturity_date", 200, 209, _optional_date),
    ("deposited_quantity", 210, 237, _FN_QUANTITY),
    ("accepted_quantity", 238, 265, _FN_QUANTITY),
    ("valued_quantity", 266, 284, _FN_QUANTITY),
    ("distributed_quantity", 285, 303, _FN_QUANTITY),
    ("blocked_quantity", 304, 322, _FN_QUANTITY),
    ("isin", 323, 334, str.strip),
    ("portfolio_code", 335, 344, str.strip),
    ("collateral_value", 345, 365, _FN_MONEY),
    ("value_blocked_for_withdrawal", 366, 386, _FN_QUANTITY),
)
_TUPLE_DEPOSITED = (
    *_TUPLE_COLLATERAL,
    ("custodian_code", 387, 401, str.strip),
    ("custodian_investor_code", 402, 416, str.strip),
)
_TUPLE_HOLDING = (
    *_TUPLE_COLLATERAL,
    ("clearing_participant_code", 387, 401, str.strip),
    ("clearing_investor_code", 402, 416, str.strip),
)
_TUPLE_MARGIN = (
    *_TUPLE_PARTIES,
    ("movement_date", 63, 72, _FN_DATE),
    ("coverage_purpose_code", 73, 76, str.strip),
    ("risk_without_collateral", 77, 96, _signed_money),
    ("initial_margin_call", 97, 115, _FN_MONEY),
    ("additional_margin_value", 116, 141, _FN_PRECISE),
    ("total_collateral_value", 142, 160, _FN_MONEY),
    ("permanent_losses", 161, 186, _FN_PRECISE),
    ("transitory_losses", 187, 212, _FN_PRECISE),
    ("collateral_balance", 213, 232, _signed_money),
)


@type_checker
def read_imbarq014(path: Path) -> Imbarq014:
    """Read an IMBARQ014 file, whole or not at all.

    Parameters
    ----------
    path : pathlib.Path
        The file B3 delivered.

    Returns
    -------
    Imbarq014
        Movement date and the records of each type.

    Raises
    ------
    LayoutError
        If any line does not follow the layout, or the trailer total differs from the number
        of detail lines.
    OSError
        If the file cannot be read.
    """
    list_lines = [
        _line(bytes_line, int_line=int_line)
        for int_line, bytes_line in enumerate(path.read_bytes().splitlines(), 1)
    ]
    _check_envelope(list_lines)
    list_records = [
        _record(line, int_line=int_line) for int_line, line in enumerate(list_lines[1:-1], 2)
    ]
    object_date = convert_field(
        list_lines[0][61:69], int_line=1, str_name="movement_date", fn_convert=_FN_HEADER_DATE
    )
    return Imbarq014(
        movement_date=cast("date", object_date),
        deposited_collateral=tuple(r for r in list_records if isinstance(r, DepositedCollateral)),
        custodian_holdings=tuple(r for r in list_records if isinstance(r, CustodianHolding)),
        required_margins=tuple(r for r in list_records if isinstance(r, RequiredMargin)),
    )


@type_checker
def _line(bytes_line: bytes, *, int_line: int) -> str:
    """Decode one line of the right length.

    Parameters
    ----------
    bytes_line : bytes
        The line without its line break.
    int_line : int
        Line of the file, from 1.

    Returns
    -------
    str
        One character for each byte.

    Raises
    ------
    LayoutError
        If the line does not have the length of the layout.
    """
    if len(bytes_line) != _INT_LINE_LENGTH:
        raise LayoutError(
            f"line {int_line}: {len(bytes_line)} characters instead of {_INT_LINE_LENGTH}"
        )
    return bytes_line.decode("latin-1")


@type_checker
def _check_envelope(list_lines: list[str]) -> None:
    """Check the header, the trailer and the total the trailer declares.

    Parameters
    ----------
    list_lines : list[str]
        Every line of the file.

    Raises
    ------
    LayoutError
        If one of them is missing or wrong.
    """
    _check_header(list_lines)
    _check_trailer(list_lines)
    int_details = len(list_lines) - 2
    str_total = list_lines[-1][61:70]
    if str_total != f"{int_details:09d}":
        raise LayoutError(
            f"line {len(list_lines)}: trailer total {str_total!r}, detail lines {int_details}"
        )


@type_checker
def _check_header(list_lines: list[str]) -> None:
    """Check that the file starts with its header.

    Parameters
    ----------
    list_lines : list[str]
        Every line of the file.

    Raises
    ------
    LayoutError
        If the header is missing.
    """
    if not list_lines or not list_lines[0].startswith(_STR_HEADER):
        raise LayoutError("line 1: missing IMBARQ014 header")


@type_checker
def _check_trailer(list_lines: list[str]) -> None:
    """Check that the file ends with its trailer.

    Parameters
    ----------
    list_lines : list[str]
        Every line of the file, header first.

    Raises
    ------
    LayoutError
        If the trailer is missing.
    """
    if not list_lines[-1].startswith(_STR_TRAILER):
        raise LayoutError(f"line {len(list_lines)}: missing IMBARQ014 trailer")


@type_checker
def _record(str_line: str, *, int_line: int) -> object:
    """Read one detail line.

    Parameters
    ----------
    str_line : str
        The line.
    int_line : int
        Line of the file, from 1.

    Returns
    -------
    object
        The record of that type.

    Raises
    ------
    LayoutError
        If the type is unknown or a field is malformed.
    """
    dict_records = {
        "18": (DepositedCollateral, _TUPLE_DEPOSITED),
        "31": (CustodianHolding, _TUPLE_HOLDING),
        "19": (RequiredMargin, _TUPLE_MARGIN),
    }
    if str_line[:2] not in dict_records:
        raise LayoutError(f"line {int_line}: unknown record type {str_line[:2]!r}")
    cls_record, tuple_fields = dict_records[str_line[:2]]
    _check_reserve(str_line[tuple_fields[-1][2] :], int_line=int_line)
    return _build(
        str_line,
        int_line=int_line,
        fn_record=cast("RecordFactory", cls_record),
        tuple_fields=tuple_fields,
    )


@type_checker
def _check_reserve(str_reserve: str, *, int_line: int) -> None:
    """Refuse a line with text where layout 1.0 has blanks, a sign of another version.

    Parameters
    ----------
    str_reserve : str
        End of the line, after the last field.
    int_line : int
        Line of the file, from 1.

    Raises
    ------
    LayoutError
        If it is not blank.
    """
    if str_reserve.strip():
        raise LayoutError(f"line {int_line}: text in the blank reserve of layout 1.0")


@type_checker
def _build(
    str_line: str,
    *,
    int_line: int,
    fn_record: RecordFactory,
    tuple_fields: tuple[tuple[str, int, int, Callable[[str], object]], ...],
) -> object:
    """Convert every field of a line and build its record.

    Parameters
    ----------
    str_line : str
        The line.
    int_line : int
        Line of the file, from 1.
    fn_record : RecordFactory
        The dataclass of the record.
    tuple_fields : tuple[tuple[str, int, int, Callable[[str], object]], ...]
        Name, first and last position, and converter of each field.

    Returns
    -------
    object
        The record.

    Raises
    ------
    LayoutError
        If a field is malformed.
    """
    return fn_record(
        **{
            str_name: convert_field(
                str_line[int_start - 1 : int_end],
                int_line=int_line,
                str_name=str_name,
                fn_convert=fn_convert,
            )
            for str_name, int_start, int_end, fn_convert in tuple_fields
        }
    )
