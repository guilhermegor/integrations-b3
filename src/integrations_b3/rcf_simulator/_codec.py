"""Reading B3's JSON into typed data, and writing the positions back."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import MISSING, fields, is_dataclass
from datetime import date, datetime
from decimal import Decimal
from types import NoneType, UnionType
from typing import Protocol, TypeVar, cast, get_args, get_origin, get_type_hints, runtime_checkable

from integrations_b3._internal.utils.typing import ProtocolTypeCheckerMeta, type_checker
from integrations_b3.errors import RequestError


_DICT_FROM_ISO: dict[type, Callable[[str], object]] = {
    date: date.fromisoformat,
    datetime: datetime.fromisoformat,
}
_T = TypeVar("_T")


@runtime_checkable
class _Converter(Protocol, metaclass=ProtocolTypeCheckerMeta):
    """A function that reads one kind of JSON value."""

    def __call__(self, cls_type: type, *, obj_value: object, str_name: str) -> object:
        """Convert the value.

        Parameters
        ----------
        cls_type : type
            Class to build.
        obj_value : object
            The value.
        str_name : str
            Where it is.

        Returns
        -------
        object
            The converted value.
        """


@type_checker
def _require(is_ok: bool, *, str_message: str) -> None:
    """Refuse an answer that fails a check.

    Parameters
    ----------
    is_ok : bool
        The check.
    str_message : str
        What is wrong, without any value of the answer.

    Raises
    ------
    RequestError
        If the check failed.
    """
    if not is_ok:
        raise RequestError(str_message)


@type_checker
def _read(cls_type: type[_T], *, obj_value: object, str_name: str) -> _T:
    """Convert a JSON value to one class, refusing any other type.

    Parameters
    ----------
    cls_type : type[_T]
        ``str``, ``int``, ``bool``, ``list``, ``Decimal``, ``date``, ``datetime`` or a dataclass.
    obj_value : object
        The value.
    str_name : str
        Where it is, for the message.

    Returns
    -------
    _T
        The converted value.
    """
    return cast("_T", _convert(cls_type, obj_value=obj_value, str_name=str_name))


@type_checker
def _read_all(cls_type: type[_T], *, obj_value: object, str_name: str) -> tuple[_T, ...]:
    """Convert a JSON list, item by item.

    Parameters
    ----------
    cls_type : type[_T]
        Class of each item, as in :func:`_read`.
    obj_value : object
        The list.
    str_name : str
        Where it is, for the message.

    Returns
    -------
    tuple of _T
        The items.
    """
    return tuple(
        _read(cls_type, obj_value=obj_item, str_name=str_name)
        for obj_item in _exact(list, obj_value=obj_value, str_name=str_name)
    )


@type_checker
def _convert(obj_hint: object, *, obj_value: object, str_name: str) -> object:
    """Dispatch on an annotation, which can be ``tuple[X, ...]`` or ``X | None``.

    Parameters
    ----------
    obj_hint : object
        A class, ``tuple[X, ...]`` or ``X | None``.
    obj_value : object
        The value.
    str_name : str
        Where it is.

    Returns
    -------
    object
        The converted value.
    """
    obj_plain = _without_none(obj_hint)
    if get_origin(obj_plain) is tuple:
        return _read_all(get_args(obj_plain)[0], obj_value=obj_value, str_name=str_name)
    fn_convert = _DICT_CONVERTERS.get(obj_plain) or _fallback(obj_plain)
    return fn_convert(cast("type", obj_plain), obj_value=obj_value, str_name=str_name)


@type_checker
def _without_none(obj_hint: object) -> object:
    """Return ``X`` for ``X | None``.

    Parameters
    ----------
    obj_hint : object
        An annotation.

    Returns
    -------
    object
        The annotation without ``None``.
    """
    if get_origin(obj_hint) is UnionType:
        return next(obj_arg for obj_arg in get_args(obj_hint) if obj_arg is not NoneType)
    return obj_hint


@type_checker
def _exact(cls_type: type[_T], *, obj_value: object, str_name: str) -> _T:
    """Return a value of exactly one type, so that ``True`` is not an ``int``.

    Parameters
    ----------
    cls_type : type[_T]
        The type.
    obj_value : object
        The value.
    str_name : str
        Where it is.

    Returns
    -------
    _T
        The same value.

    Raises
    ------
    RequestError
        If the type is another one. The value is not quoted.
    """
    if type(obj_value) is not cls_type:
        raise RequestError(f"{str_name}: unexpected value in B3's answer")
    return obj_value


@type_checker
def _decimal(cls_type: type, *, obj_value: object, str_name: str) -> Decimal:
    """Return an amount, which JSON can bring without decimals.

    Parameters
    ----------
    cls_type : type
        ``Decimal``.
    obj_value : object
        The value.
    str_name : str
        Where it is.

    Returns
    -------
    Decimal
        The exact amount.
    """
    obj_amount = Decimal(obj_value) if type(obj_value) is int else obj_value
    return cast("Decimal", _exact(cls_type, obj_value=obj_amount, str_name=str_name))


@type_checker
def _iso(cls_type: type, *, obj_value: object, str_name: str) -> date:
    """Return a date or a date and time written as ISO text.

    Parameters
    ----------
    cls_type : type
        ``date`` or ``datetime``.
    obj_value : object
        The value.
    str_name : str
        Where it is.

    Returns
    -------
    date
        The date.

    Raises
    ------
    RequestError
        If it is not ISO text.
    """
    str_value = _exact(str, obj_value=obj_value, str_name=str_name)
    try:
        return cast("date", _DICT_FROM_ISO[cls_type](str_value))
    except ValueError:
        raise RequestError(f"{str_name}: not a date in B3's answer") from None


@type_checker
def _dataclass(cls_type: type, *, obj_value: object, str_name: str) -> object:
    """Build a dataclass from a JSON object, refusing a key it has no field for.

    Parameters
    ----------
    cls_type : type
        The dataclass.
    obj_value : object
        The JSON object.
    str_name : str
        Where it is.

    Returns
    -------
    object
        The instance.
    """
    dict_value = _exact(dict, obj_value=obj_value, str_name=str_name)
    dict_hints = get_type_hints(cls_type)
    dict_fields = {_json_name(cls_field.name): cls_field for cls_field in fields(cls_type)}
    _refuse_keys(sorted(set(dict_value) - set(dict_fields)), str_problem=f"{str_name}: unknown")
    dict_values = {
        cls_field.name: _convert(
            dict_hints[cls_field.name],
            obj_value=dict_value[str_key],
            str_name=f"{str_name}: {str_key}",
        )
        for str_key, cls_field in dict_fields.items()
        if dict_value.get(str_key) is not None
    }
    _refuse_keys(
        [
            str_key
            for str_key, cls_field in dict_fields.items()
            if cls_field.name not in dict_values and cls_field.default is MISSING
        ],
        str_problem=f"{str_name}: missing",
    )
    return cls_type(**dict_values)


@type_checker
def _refuse_keys(list_keys: list[str], *, str_problem: str) -> None:
    """Refuse an object with keys it should not have, or without keys it must have.

    Parameters
    ----------
    list_keys : list[str]
        The offending keys.
    str_problem : str
        Where, and what is wrong with them.

    Raises
    ------
    RequestError
        If there is any.
    """
    if list_keys:
        raise RequestError(f"{str_problem} fields in B3's answer: {list_keys}")


@type_checker
def _object(obj_parent: object, *, str_name: str, str_route: str) -> dict[str, object]:
    """Return one named object.

    Parameters
    ----------
    obj_parent : object
        What has it.
    str_name : str
        Its name.
    str_route : str
        Route, for the message.

    Returns
    -------
    dict[str, object]
        The object.

    Raises
    ------
    RequestError
        If it is not there.
    """
    obj_value = obj_parent.get(str_name) if isinstance(obj_parent, dict) else None
    if not isinstance(obj_value, dict):
        raise RequestError(f"{str_route}: {str_name} is missing from B3's answer")
    return obj_value


@type_checker
def _text(obj_parent: object, *, str_name: str, str_route: str) -> str:
    """Return one text that cannot be empty.

    Parameters
    ----------
    obj_parent : object
        What has it.
    str_name : str
        Its name.
    str_route : str
        Route, for the message.

    Returns
    -------
    str
        The text.

    Raises
    ------
    RequestError
        If it is missing or empty.
    """
    obj_value = obj_parent.get(str_name) if isinstance(obj_parent, dict) else None
    if not (isinstance(obj_value, str) and obj_value):
        raise RequestError(f"{str_route}: {str_name} is missing from B3's answer")
    return obj_value


@type_checker
def _json_name(str_field: str) -> str:
    """Return B3's ``camelCase`` name of a field.

    Parameters
    ----------
    str_field : str
        ``snake_case`` name.

    Returns
    -------
    str
        JSON key.
    """
    str_first, *list_rest = str_field.split("_")
    return str_first + "".join(str_word.title() for str_word in list_rest)


@type_checker
def _json_object(cls_data: object) -> dict[str, object]:
    """Return a part of a position as B3's JSON object, leaving out what was not given.

    Parameters
    ----------
    cls_data : object
        A dataclass of a position.

    Returns
    -------
    dict[str, object]
        The object; ``Decimal`` stays, for the HTTP seam to write digit by digit.
    """
    return {
        _json_name(str_name): _json_value(obj_value)
        for str_name, obj_value in vars(cls_data).items()
        if obj_value not in {None, ()}
    }


@type_checker
def _json_value(obj_value: object) -> object:
    """Return one value of a position as JSON takes it.

    Parameters
    ----------
    obj_value : object
        A part of a position, a tuple of them, a date or a scalar.

    Returns
    -------
    object
        The value.
    """
    if isinstance(obj_value, date):
        return obj_value.isoformat()
    is_tuple = isinstance(obj_value, tuple)
    return (
        [_json_object(cls_item) for cls_item in cast("tuple[object, ...]", obj_value)]
        if is_tuple
        else _json_object(obj_value)
        if is_dataclass(obj_value)
        else obj_value
    )


@type_checker
def _fallback(obj_hint: object) -> _Converter:
    """Return the converter of an annotation that has none of its own.

    Parameters
    ----------
    obj_hint : object
        An annotation.

    Returns
    -------
    _Converter
        The dataclass builder for a dataclass, else the exact-type check.
    """
    return {True: _dataclass, False: _exact}[is_dataclass(obj_hint)]


_DICT_CONVERTERS: dict[object, _Converter] = {Decimal: _decimal, date: _iso, datetime: _iso}
