"""Test of every removal of ``line_b3``: none sends a body.

Guide v5 removes an instrument limit by a ``POST`` with ``isRemoved``, and lists no ``DELETE`` with
a body. An empty one could be read as every instrument.
"""

import importlib
import inspect
import re

import pytest
import responses

from integrations_b3.line_b3 import LineSession


_TUPLE_SUBJECTS = (
    "account",
    "document",
    "monitoring",
    "participant",
    "reference",
    "risk_profile",
    "trader",
)
_LIST_DELETES = [
    pytest.param(getattr(cls_package, str_name), id=f"{cls_package.__name__}.{str_name}")
    for cls_package in (
        importlib.import_module(f"integrations_b3.line_b3.{str_subject}")
        for str_subject in _TUPLE_SUBJECTS
    )
    for str_name in cls_package.__all__
    if str_name.startswith("delete")
]


@pytest.mark.parametrize("fn_delete", _LIST_DELETES)
@responses.activate
def test_line_b3_delete_function_sends_no_body(
    *, line_session: LineSession, fn_delete: object
) -> None:
    """Every argument of a removal goes in the path.

    Parameters
    ----------
    line_session : LineSession
        An open session.
    fn_delete : object
        A public ``delete_*`` function.
    """
    responses.add(responses.DELETE, re.compile(r".*"), body="")
    list_names = list(inspect.signature(fn_delete).parameters)[1:]
    fn_delete(line_session, **dict.fromkeys(list_names, "1"))
    cls_request = responses.calls[0].request
    assert (cls_request.method, cls_request.body) == ("DELETE", None)
