"""Reader of iMercado's fund capital risk file (RCF), also the layout of IMBARQ016."""

from __future__ import annotations

from collections.abc import Callable
import csv
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
import io
from pathlib import Path
import re
from typing import cast

from integrations_b3._internal.utils.fields import RecordFactory, convert_field
from integrations_b3._internal.utils.typing import TypeChecker, type_checker
from integrations_b3.errors import LayoutError


_STR_TIME = r"(?:[ T](?:[01][0-9]|2[0-3]):[0-5][0-9](?::[0-5][0-9](?:[.,][0-9]+)?)?)?"
_TUPLE_DATE_PATTERNS = (
    r"(?P<day>[0-9]{2})/(?P<month>[0-9]{2})/(?P<year>[0-9]{4})" + _STR_TIME,
    r"(?P<year>[0-9]{4})-(?P<month>[0-9]{2})-(?P<day>[0-9]{2})" + _STR_TIME,
)


@dataclass(frozen=True)
class FundCapitalRisk(metaclass=TypeChecker):
    """Capital risk of one fund account at one broker.

    Attributes
    ----------
    reference_date : datetime.date
        ``DataReferencia``.
    participant_code : str
        ``CodigoCorretora``.
    participant_name : str
        ``RazaoSocialCorretora``.
    account : str
        ``Conta``.
    account_cnpj : str
        ``CnpjConta``.
    account_name : str
        ``RazaoSocialConta``.
    manager_name : str
        ``Gestor``.
    manager_cnpj : str
        ``CnpjGestor``.
    administrator_name : str
        ``Administrador``.
    administrator_cnpj : str
        ``CnpjAdministrador``.
    controller_name : str
        ``Controlador``.
    controller_cnpj : str
        ``CnpjControlador``.
    risk_without_principal : decimal.Decimal
        ``RiscoSemPrincipal``, with the sign B3 sends: a loss is negative.
    """

    reference_date: date
    participant_code: str
    participant_name: str
    account: str
    account_cnpj: str
    account_name: str
    manager_name: str
    manager_cnpj: str
    administrator_name: str
    administrator_cnpj: str
    controller_name: str
    controller_cnpj: str
    risk_without_principal: Decimal


@type_checker
def _reference_date(str_raw: str) -> date:
    """Read ``dd/mm/yyyy`` or ``yyyy-mm-dd``, with or without a time.

    Parameters
    ----------
    str_raw : str
        Text of the column.

    Returns
    -------
    datetime.date
        The date; the time is dropped.

    Raises
    ------
    ValueError
        If the text is in another format.
    """
    list_matches = [re.fullmatch(str_pattern, str_raw) for str_pattern in _TUPLE_DATE_PATTERNS]
    cls_match = next(filter(None, list_matches), None)
    if cls_match is None:
        raise ValueError(f"not a date: {str_raw!r}")
    return date(int(cls_match["year"]), int(cls_match["month"]), int(cls_match["day"]))


@type_checker
def _amount(str_raw: str) -> Decimal:
    """Read a signed amount with a decimal comma.

    Parameters
    ----------
    str_raw : str
        Text of the column.

    Returns
    -------
    decimal.Decimal
        The exact amount.

    Raises
    ------
    ValueError
        If the text is not such an amount.
    """
    if not re.fullmatch(r"-?[0-9]+(,[0-9]+)?", str_raw):
        raise ValueError("not an amount with a decimal comma")
    return Decimal(str_raw.replace(",", "."))


_TUPLE_COLUMNS: tuple[tuple[str, str, Callable[[str], object]], ...] = (
    ("DataReferencia", "reference_date", _reference_date),
    ("CodigoCorretora", "participant_code", str),
    ("RazaoSocialCorretora", "participant_name", str),
    ("Conta", "account", str),
    ("CnpjConta", "account_cnpj", str),
    ("RazaoSocialConta", "account_name", str),
    ("Gestor", "manager_name", str),
    ("CnpjGestor", "manager_cnpj", str),
    ("Administrador", "administrator_name", str),
    ("CnpjAdministrador", "administrator_cnpj", str),
    ("Controlador", "controller_name", str),
    ("CnpjControlador", "controller_cnpj", str),
    ("RiscoSemPrincipal", "risk_without_principal", _amount),
)


@type_checker
def read_rcf(path: Path) -> tuple[FundCapitalRisk, ...]:
    """Read a fund capital risk CSV.

    The same fund can have several rows, one for each broker; every row is returned. An account
    with several managers is repeated, one row for each, with the same value: keep one row for
    each ``participant_code`` and ``account`` before adding ``risk_without_principal``.

    Parameters
    ----------
    path : pathlib.Path
        The CSV, ``;``-separated, UTF-8, with a header.

    Returns
    -------
    tuple of FundCapitalRisk
        One for each row, in the order of the file; empty when there is only the header.

    Raises
    ------
    LayoutError
        If a column is missing or repeated, a row has another number of columns, or a value is
        malformed.
    OSError
        If the file cannot be read.
    """
    str_text = _text(path)
    cls_reader = csv.reader(io.StringIO(str_text, newline=""), delimiter=";", strict=True)
    try:
        list_header = next(cls_reader, [])
        _check_header(list_header)
        _check_end(str_text)
        return tuple(
            _row(list_row, int_line=cls_reader.line_num, list_header=list_header)
            for list_row in cls_reader
        )
    except csv.Error as err:
        raise LayoutError(f"line {cls_reader.line_num}: {err}") from None


@type_checker
def _text(path: Path) -> str:
    """Read the whole file as UTF-8, with or without a byte order mark.

    Parameters
    ----------
    path : pathlib.Path
        The file.

    Returns
    -------
    str
        Its text.

    Raises
    ------
    LayoutError
        If it is not UTF-8.
    """
    try:
        return path.read_bytes().decode("utf-8-sig")
    except UnicodeDecodeError as err:
        int_line = err.object[: err.start].count(b"\n") + 1
        raise LayoutError(f"line {int_line}: not UTF-8") from None


@type_checker
def _check_header(list_header: list[str]) -> None:
    """Refuse a header without one of the columns, or with one of them repeated.

    Parameters
    ----------
    list_header : list[str]
        Names of the first line.

    Raises
    ------
    LayoutError
        If a column is missing or repeated.
    """
    list_missing = [t[0] for t in _TUPLE_COLUMNS if list_header.count(t[0]) != 1]
    if list_missing:
        raise LayoutError(f"line 1: missing or repeated columns {', '.join(list_missing)}")


@type_checker
def _check_end(str_text: str) -> None:
    """Refuse a file cut in the middle of its last line.

    Parameters
    ----------
    str_text : str
        The whole file.

    Raises
    ------
    LayoutError
        If the last line has no line break, which the portal always writes.
    """
    if not str_text.endswith("\n"):
        int_line = str_text.count("\n") + 1
        raise LayoutError(f"line {int_line}: no line break at the end, the file may be cut")


@type_checker
def _row(list_row: list[str], *, int_line: int, list_header: list[str]) -> FundCapitalRisk:
    """Read one row, finding each column by its name.

    Parameters
    ----------
    list_row : list[str]
        Values of the row.
    int_line : int
        Line of the file, from 1.
    list_header : list[str]
        Names of the columns.

    Returns
    -------
    FundCapitalRisk
        The row.

    Raises
    ------
    LayoutError
        If the row has another number of columns or a value is malformed.
    """
    if len(list_row) != len(list_header):
        raise LayoutError(f"line {int_line}: {len(list_row)} columns, not {len(list_header)}")
    dict_row = dict(zip(list_header, list_row, strict=True))
    fn_record = cast("RecordFactory", FundCapitalRisk)
    cls_risk = fn_record(
        **{
            str_field: convert_field(
                dict_row[str_column],
                int_line=int_line,
                str_name=str_column,
                fn_convert=fn_convert,
            )
            for str_column, str_field, fn_convert in _TUPLE_COLUMNS
        }
    )
    return cast("FundCapitalRisk", cls_risk)
