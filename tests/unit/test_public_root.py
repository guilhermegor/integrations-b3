"""Tests of the package root: the errors and the version, nothing else."""

import inspect

import integrations_b3
from integrations_b3 import errors


def test_root_exports_every_error_and_the_version() -> None:
    """A new error is exported from the root; a name of a system is not."""
    set_errors = {
        str_name
        for str_name, cls_value in inspect.getmembers(errors, inspect.isclass)
        if cls_value.__module__ == errors.__name__
    }
    assert set(integrations_b3.__all__) == set_errors | {"__version__"}
