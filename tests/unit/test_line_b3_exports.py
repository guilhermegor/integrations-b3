"""Tests of the public surface of ``line_b3``: two names at the root, one list per subject."""

import importlib
import inspect
import pkgutil

import pytest

from integrations_b3 import line_b3


_TUPLE_SUBJECTS = (
    "account",
    "document",
    "monitoring",
    "participant",
    "reference",
    "risk_profile",
    "trader",
)


def test_line_b3_exports_only_the_session() -> None:
    """The root of the package has the entry point and its state, nothing else."""
    assert line_b3.__all__ == ["LineSession", "open_session"]


@pytest.mark.parametrize("str_subject", _TUPLE_SUBJECTS)
def test_line_b3_subject_exports_every_function_of_its_files(*, str_subject: str) -> None:
    """A function added to a theme file is exported by its subject.

    Parameters
    ----------
    str_subject : str
        Subject package.
    """
    cls_package = importlib.import_module(f"integrations_b3.line_b3.{str_subject}")
    list_modules = [
        importlib.import_module(f"{cls_package.__name__}.{cls_info.name}")
        for cls_info in pkgutil.iter_modules(cls_package.__path__)
    ]
    set_defined = {
        str_name
        for cls_module in list_modules
        for str_name, obj_value in vars(cls_module).items()
        if inspect.isfunction(obj_value)
        and obj_value.__module__ == cls_module.__name__
        and not str_name.startswith("_")
    }
    set_exported = {
        str_name
        for str_name in cls_package.__all__
        if inspect.isfunction(getattr(cls_package, str_name))
    }
    assert set_exported == set_defined
