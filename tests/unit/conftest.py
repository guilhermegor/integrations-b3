"""Fixtures shared by the unit tests."""

import pytest

from integrations_b3.line_b3._transport import LineSession


@pytest.fixture
def line_session() -> LineSession:
    """Return an open LINE session whose token never expires.

    Returns
    -------
    LineSession
        The session, with invented values.
    """
    return LineSession(
        base_url="https://api.line.trd.cert.bvmfnet.com.br/api",
        participant_code="0001",
        category_code="01",
        timeout=1.0,
        access_token="dummy-access",  # noqa: S106 -- invented
        refresh_token="dummy-refresh",  # noqa: S106 -- invented
        expires_at=float("inf"),
    )
