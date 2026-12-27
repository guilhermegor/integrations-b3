"""Tests of the error of a portal step."""

import copy

from integrations_b3.errors import PortalError


def test_portal_error_survives_a_process_boundary() -> None:
    """A process pool rebuilds the error a worker raises, as ``copy`` does."""
    cls_error = copy.copy(PortalError("open the report", reason="no answer"))
    assert (str(cls_error), cls_error.step) == ("open the report: no answer", "open the report")
