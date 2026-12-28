"""Tests of the fund capital risk reader, on invented funds."""

from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest

from integrations_b3.errors import LayoutError
from integrations_b3.imercado import read_rcf


_STR_HEADER = (
    "DataReferencia;CodigoCorretora;RazaoSocialCorretora;Conta;CnpjConta;RazaoSocialConta;"
    "Gestor;CnpjGestor;Administrador;CnpjAdministrador;Controlador;CnpjControlador;"
    "RiscoSemPrincipal"
)
_STR_ROW = (
    "24/12/2026;0007;Corretora Exemplo;00123;00000000000191;Fundo Exemplo;"
    "Gestora;00000000000272;Administradora;00000000000353;Controladora;00000000000434;-1234,50"
)


def _write(path_dir: Path, *tuple_lines: str) -> Path:
    """Write a CSV as iMercado does, with a byte order mark.

    Parameters
    ----------
    path_dir : pathlib.Path
        Where to write.
    *tuple_lines : str
        Lines of the file.

    Returns
    -------
    pathlib.Path
        The file.
    """
    path_file = path_dir / "rcf.csv"
    str_text = "".join(f"{str_line}\r\n" for str_line in tuple_lines)
    path_file.write_bytes(str_text.encode("utf-8-sig"))
    return path_file


@pytest.mark.parametrize(
    ("str_field", "expected"),
    [
        ("reference_date", date(2026, 12, 24)),
        ("participant_code", "0007"),
        ("account", "00123"),
        ("account_cnpj", "00000000000191"),
        ("controller_cnpj", "00000000000434"),
        ("risk_without_principal", Decimal("-1234.50")),
    ],
)
def test_read_rcf_keeps_leading_zeros_and_the_sign(
    *, tmp_path: Path, str_field: str, expected: object
) -> None:
    """Codes stay text and a loss stays negative.

    Parameters
    ----------
    tmp_path : pathlib.Path
        Where the file is written.
    str_field : str
        Field of the row.
    expected : object
        Its value.
    """
    tuple_rows = read_rcf(_write(tmp_path, _STR_HEADER, _STR_ROW))
    assert getattr(tuple_rows[0], str_field) == expected


@pytest.mark.parametrize(
    "str_date",
    ["2026-12-24", "2026-12-24 18:30:00", "2026-12-24T18:30", "24/12/2026 00:00:00.000"],
)
def test_read_rcf_accepts_both_date_formats(*, tmp_path: Path, str_date: str) -> None:
    """The time is dropped.

    Parameters
    ----------
    tmp_path : pathlib.Path
        Where the file is written.
    str_date : str
        Text of the date column.
    """
    str_row = _STR_ROW.replace("24/12/2026", str_date)
    tuple_rows = read_rcf(_write(tmp_path, _STR_HEADER, str_row))
    assert tuple_rows[0].reference_date == date(2026, 12, 24)


def test_read_rcf_finds_columns_by_name(tmp_path: Path) -> None:
    """The order of the columns does not matter.

    Parameters
    ----------
    tmp_path : pathlib.Path
        Where the file is written.
    """
    str_header = ";".join(reversed(_STR_HEADER.split(";")))
    str_row = ";".join(reversed(_STR_ROW.split(";")))
    assert read_rcf(_write(tmp_path, str_header, str_row))[0].participant_code == "0007"


def test_read_rcf_returns_one_row_per_broker(tmp_path: Path) -> None:
    """Rows of the same fund are all returned.

    Parameters
    ----------
    tmp_path : pathlib.Path
        Where the file is written.
    """
    str_other = _STR_ROW.replace(";0007;", ";0008;")
    tuple_rows = read_rcf(_write(tmp_path, _STR_HEADER, _STR_ROW, str_other))
    assert [cls_row.participant_code for cls_row in tuple_rows] == ["0007", "0008"]


def test_read_rcf_header_only_is_empty(tmp_path: Path) -> None:
    """A day without funds is not an error.

    Parameters
    ----------
    tmp_path : pathlib.Path
        Where the file is written.
    """
    assert read_rcf(_write(tmp_path, _STR_HEADER)) == ()


@pytest.mark.parametrize(
    ("tuple_lines", "str_message"),
    [
        ((), "line 1: missing or repeated columns DataReferencia"),
        ((_STR_HEADER, "", _STR_ROW), "line 2: 0 columns"),
        (
            (_STR_HEADER, _STR_ROW.replace("24/12/2026", "24/12/2026 25:61:00")),
            "line 2, DataReferencia: not a date",
        ),
        (
            (f"{_STR_HEADER};CodigoCorretora", f"{_STR_ROW};0008"),
            "line 1: missing or repeated columns CodigoCorretora",
        ),
        (
            (_STR_HEADER.replace(";CnpjConta", ""),),
            "line 1: missing or repeated columns CnpjConta",
        ),
        ((_STR_HEADER, _STR_ROW + ";extra"), "line 2: 14 columns, not 13"),
        ((_STR_HEADER, "24/12/2026;0007"), "line 2: 2 columns, not 13"),
        ((_STR_HEADER, _STR_ROW.replace("24/12/2026", "12-24-2026")), "DataReferencia: not a"),
        ((_STR_HEADER, _STR_ROW.replace("24/12/2026", "24/12/2026 x")), "DataReferencia: not a"),
        ((_STR_HEADER, _STR_ROW.replace("24/12/2026", "31/02/2026")), "line 2, DataReferencia: "),
        ((_STR_HEADER, _STR_ROW.replace("-1234,50", "-1.234,50")), "RiscoSemPrincipal: not an"),
        ((_STR_HEADER, _STR_ROW.replace("-1234,50", "")), "RiscoSemPrincipal: not an"),
        ((_STR_HEADER, _STR_ROW.replace("Gestora", '"Gestora')), "line 2: "),
    ],
)
def test_read_rcf_refuses_a_file_outside_the_layout(
    *, tmp_path: Path, tuple_lines: tuple[str, ...], str_message: str
) -> None:
    """Nothing is skipped or returned in part.

    Parameters
    ----------
    tmp_path : pathlib.Path
        Where the file is written.
    tuple_lines : tuple[str, ...]
        Lines of a broken file.
    str_message : str
        Line and problem the error names.
    """
    with pytest.raises(LayoutError, match=str_message):
        read_rcf(_write(tmp_path, *tuple_lines))


def test_read_rcf_another_encoding_raises(tmp_path: Path) -> None:
    """A latin-1 file is refused with its line.

    Parameters
    ----------
    tmp_path : pathlib.Path
        Where the file is written.
    """
    path_file = tmp_path / "rcf.csv"
    path_file.write_bytes(f"{_STR_HEADER}\r\nAdministração".encode("latin-1"))
    with pytest.raises(LayoutError, match="line 2: not UTF-8"):
        read_rcf(path_file)


def test_read_rcf_another_encoding_after_a_byte_order_mark_names_the_line(tmp_path: Path) -> None:
    """The mark does not shift the line of the error.

    Parameters
    ----------
    tmp_path : Path
        Where the file is written.
    """
    path_file = tmp_path / "rcf.csv"
    path_file.write_bytes(f"{_STR_HEADER}\r\n".encode("utf-8-sig") + b"\xff")
    with pytest.raises(LayoutError, match="line 2: not UTF-8"):
        read_rcf(path_file)


def test_read_rcf_file_cut_in_the_last_line_raises(tmp_path: Path) -> None:
    """A cut amount is never returned as if it were whole.

    Parameters
    ----------
    tmp_path : Path
        Where the file is written.
    """
    path_file = tmp_path / "rcf.csv"
    path_file.write_text(f"{_STR_HEADER}\n{_STR_ROW[:-4]}", encoding="utf-8")
    with pytest.raises(LayoutError, match="line 2: no line break"):
        read_rcf(path_file)
