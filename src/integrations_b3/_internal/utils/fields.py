"""Conversion of one field of a file, naming the line when it does not follow the layout."""

from __future__ import annotations

from collections.abc import Callable
from typing import Protocol, runtime_checkable

from integrations_b3._internal.utils.typing import ProtocolTypeCheckerMeta, type_checker
from integrations_b3.errors import LayoutError


@runtime_checkable
class RecordFactory(Protocol, metaclass=ProtocolTypeCheckerMeta):
    """A record dataclass, built from fields that were already converted."""

    def __call__(self, **kwargs: object) -> object:
        """Build the record.

        Parameters
        ----------
        **kwargs : object
            One value for each field.

        Returns
        -------
        object
            The record.
        """


@type_checker
def convert_field(
    str_raw: str, *, int_line: int, str_name: str, fn_convert: Callable[[str], object]
) -> object:
    """Convert the text of one field.

    Parameters
    ----------
    str_raw : str
        Text of the field.
    int_line : int
        Line of the file, from 1.
    str_name : str
        Name of the field.
    fn_convert : Callable[[str], object]
        Converter that raises ``ValueError`` on text it does not accept.

    Returns
    -------
    object
        The converted value.

    Raises
    ------
    LayoutError
        If the converter refuses the text.
    """
    try:
        return fn_convert(str_raw)
    except ValueError as err:
        raise LayoutError(f"line {int_line}, {str_name}: {err}") from None
