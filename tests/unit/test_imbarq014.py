"""Tests of the IMBARQ014 reader, on a reduced copy of B3's public example.

The fixture keeps the header, three records 18, two records 31, the five records 19 and a trailer
whose total was corrected to match.
"""

from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest

from integrations_b3.errors import LayoutError
from integrations_b3.imercado import Imbarq014, read_imbarq014


_PATH_EXAMPLE = Path(__file__).parents[1] / "fixtures" / "imbarq014_b3_example.txt"
_LIST_LINES = _PATH_EXAMPLE.read_bytes().split(b"\r\n")[:-1]


def _write(list_lines: list[bytes], *, path_dir: Path) -> Path:
    """Write lines as B3 does, with CRLF.

    Parameters
    ----------
    list_lines : list[bytes]
        Lines of the file.
    path_dir : pathlib.Path
        Where to write.

    Returns
    -------
    pathlib.Path
        The file.
    """
    path_file = path_dir / "imbarq014.txt"
    path_file.write_bytes(b"".join(bytes_line + b"\r\n" for bytes_line in list_lines))
    return path_file


def _patched(bytes_new: bytes, *, int_line: int, int_position: int) -> list[bytes]:
    """Return the example with some characters of one line replaced.

    Parameters
    ----------
    bytes_new : bytes
        The new characters.
    int_line : int
        Line of the file, from 1.
    int_position : int
        First position replaced, from 1 as in the layout.

    Returns
    -------
    list[bytes]
        The lines.
    """
    list_lines = list(_LIST_LINES)
    bytes_line = list_lines[int_line - 1]
    int_start = int_position - 1
    list_lines[int_line - 1] = (
        bytes_line[:int_start] + bytes_new + bytes_line[int_start + len(bytes_new) :]
    )
    return list_lines


@pytest.fixture
def cls_file() -> Imbarq014:
    """Read the example.

    Returns
    -------
    Imbarq014
        Its content.
    """
    return read_imbarq014(_PATH_EXAMPLE)


def test_fixture_keeps_crlf_and_the_length_of_the_layout() -> None:
    """A hook that rewrites the bytes would be caught here."""
    assert {len(bytes_line) for bytes_line in _LIST_LINES} == {1000}


def test_read_imbarq014_movement_date_comes_from_the_header(cls_file: Imbarq014) -> None:
    """The movement date is the header's.

    Parameters
    ----------
    cls_file : Imbarq014
        The example.
    """
    assert cls_file.movement_date == date(2022, 5, 26)


@pytest.mark.parametrize(
    ("str_records", "int_count"),
    [("deposited_collateral", 3), ("custodian_holdings", 2), ("required_margins", 5)],
)
def test_read_imbarq014_returns_every_record(
    *, cls_file: Imbarq014, str_records: str, int_count: int
) -> None:
    """No detail line is dropped.

    Parameters
    ----------
    cls_file : Imbarq014
        The example.
    str_records : str
        Field of the result.
    int_count : int
        Lines of that type in the fixture.
    """
    assert len(getattr(cls_file, str_records)) == int_count


@pytest.mark.parametrize(
    ("str_field", "expected"),
    [
        ("record_type", "19"),
        ("requester_participant_code", "935"),
        ("requester_investor_code", "11123"),
        ("movement_date", date(2022, 5, 26)),
        ("coverage_purpose_code", "0001"),
        ("risk_without_collateral", Decimal("3498360274.71")),
        ("initial_margin_call", Decimal("823646773.37")),
        ("additional_margin_value", Decimal("0E-7")),
        ("total_collateral_value", Decimal("2674713501.34")),
        ("permanent_losses", Decimal("823646773.3700000")),
        ("transitory_losses", Decimal("0E-7")),
        ("collateral_balance", Decimal("-823646773.37")),
    ],
)
def test_read_imbarq014_reads_the_required_margin(
    *, cls_file: Imbarq014, str_field: str, expected: object
) -> None:
    """Amounts are exact and signed.

    Parameters
    ----------
    cls_file : Imbarq014
        The example.
    str_field : str
        Field of the first record 19.
    expected : object
        Its value.
    """
    assert getattr(cls_file.required_margins[0], str_field) == expected


@pytest.mark.parametrize(
    ("str_field", "expected"),
    [
        ("record_type", "18"),
        ("reference_date", date(2022, 5, 26)),
        ("is_coverage", False),
        ("is_holder", True),
        ("maturity_date", None),
        ("deposited_quantity", Decimal("100000000000000.0000000000")),
        ("isin", ""),
    ],
)
def test_read_imbarq014_reads_the_deposited_collateral(
    *, tmp_path: Path, str_field: str, expected: object
) -> None:
    """Flags, blanks and quantities of a record 18 with known values.

    Parameters
    ----------
    tmp_path : pathlib.Path
        Where the file is written.
    str_field : str
        Field of the first record 18.
    expected : object
        Its value.
    """
    list_lines = _patched(
        b"21" + b" " * 10 + b"0001000000000000000000000000", int_line=2, int_position=198
    )
    list_lines[1] = list_lines[1][:322] + b" " * 12 + list_lines[1][334:]
    cls_file = read_imbarq014(_write(list_lines, path_dir=tmp_path))
    assert getattr(cls_file.deposited_collateral[0], str_field) == expected


def test_read_imbarq014_blank_flag_is_none(tmp_path: Path) -> None:
    """B3 may send an indicator empty.

    Parameters
    ----------
    tmp_path : pathlib.Path
        Where the file is written.
    """
    list_lines = _patched(b" ", int_line=2, int_position=198)
    cls_file = read_imbarq014(_write(list_lines, path_dir=tmp_path))
    assert cls_file.deposited_collateral[0].is_coverage is None


@pytest.mark.parametrize(
    ("list_lines", "str_message"),
    [
        (_patched(b"  ", int_line=3, int_position=1000), "line 3: 1001 characters"),
        (_patched(b"77", int_line=3, int_position=1), "line 3: unknown record type '77'"),
        (_LIST_LINES[1:], "line 1: missing IMBARQ014 header"),
        (_patched(b"IMBARQ001", int_line=1, int_position=3), "line 1: missing IMBARQ014 header"),
        ([], "line 1: missing IMBARQ014 header"),
        (_LIST_LINES[:-1], "line 11: missing IMBARQ014 trailer"),
        (_LIST_LINES[:1], "line 1: missing IMBARQ014 trailer"),
        (
            _patched(b"000000009", int_line=12, int_position=62),
            "line 12: trailer total '000000009', detail lines 10",
        ),
        (_patched(b"20221301", int_line=1, int_position=62), "line 1, movement_date: "),
        (
            _patched(b"26/05/2022", int_line=2, int_position=63),
            "line 2, reference_date: not a date",
        ),
        (_patched(b"2022-02-30", int_line=2, int_position=200), "line 2, maturity_date: "),
        (_patched(b"S", int_line=2, int_position=198), "line 2, is_coverage: not a yes"),
        (
            _patched(b" " * 21, int_line=2, int_position=345),
            "line 2, collateral_value: not a number",
        ),
        (
            _patched(b"00000000000000000,1", int_line=7, int_position=97),
            "line 7, initial_margin_call: not a number",
        ),
        (
            _patched(b"0", int_line=7, int_position=77),
            "line 7, risk_without_collateral: not a sign",
        ),
    ],
)
def test_read_imbarq014_refuses_a_file_outside_the_layout(
    *, tmp_path: Path, list_lines: list[bytes], str_message: str
) -> None:
    """Nothing is skipped or returned in part.

    Parameters
    ----------
    tmp_path : pathlib.Path
        Where the file is written.
    list_lines : list[bytes]
        A broken copy of the example.
    str_message : str
        Line and problem the error names.
    """
    with pytest.raises(LayoutError, match=str_message):
        read_imbarq014(_write(list_lines, path_dir=tmp_path))


@pytest.mark.parametrize(
    ("str_field", "expected"),
    [
        ("record_type", "31"),
        ("collateral_type_code", "3"),
        ("instrument_code", "200000153650"),
        ("instrument_source_code", "8"),
        ("exchange_code", "BVMF"),
        ("coverage_purpose_code", "0001"),
        ("holder_category_code", "CL"),
        ("collateral_identifier", "PETR4"),
        ("collateral_number", "0000002021000001729"),
        ("deposited_quantity", Decimal(10)),
        ("accepted_quantity", Decimal(10)),
        ("valued_quantity", Decimal(10)),
        ("isin", "BRPETRACNPR6"),
        ("portfolio_code", "23906"),
        ("collateral_value", Decimal("380.97")),
        ("clearing_participant_code", "935"),
        ("clearing_investor_code", "544111635"),
    ],
)
def test_read_imbarq014_reads_the_custodian_holding(
    *, cls_file: Imbarq014, str_field: str, expected: object
) -> None:
    """Values of B3's example, untouched.

    Parameters
    ----------
    cls_file : Imbarq014
        The example.
    str_field : str
        Field of the first record 31.
    expected : object
        Its value.
    """
    assert getattr(cls_file.custodian_holdings[0], str_field) == expected


@pytest.mark.parametrize(
    ("str_field", "expected"),
    [
        ("accepted_quantity", Decimal("2870147502.59")),
        ("valued_quantity", Decimal("870147502.59")),
    ],
)
def test_read_imbarq014_keeps_the_quantity_b3_cut(
    *, cls_file: Imbarq014, str_field: str, expected: Decimal
) -> None:
    """The field is too short for this position, and B3 sends it without the first digit.

    Parameters
    ----------
    cls_file : Imbarq014
        The example.
    str_field : str
        Field of the first record 18.
    expected : Decimal
        Its value.
    """
    assert getattr(cls_file.deposited_collateral[0], str_field) == expected


def test_read_imbarq014_value_blocked_has_ten_decimals(tmp_path: Path) -> None:
    """The layout gives this amount ten decimals, unlike the other amounts.

    Parameters
    ----------
    tmp_path : pathlib.Path
        Where the file is written.
    """
    list_lines = _patched(b"000000001234500000000", int_line=2, int_position=366)
    cls_file = read_imbarq014(_write(list_lines, path_dir=tmp_path))
    assert cls_file.deposited_collateral[0].value_blocked_for_withdrawal == Decimal("123.45")


def test_read_imbarq014_text_in_the_reserve_raises(tmp_path: Path) -> None:
    """Another version of the layout is not read with the positions of this one.

    Parameters
    ----------
    tmp_path : pathlib.Path
        Where the file is written.
    """
    list_lines = _patched(b"X", int_line=2, int_position=417)
    with pytest.raises(LayoutError, match="line 2: text in the blank reserve"):
        read_imbarq014(_write(list_lines, path_dir=tmp_path))
