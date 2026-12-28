"""Clients for the B3 systems a participant uses, and for the public margin simulator.

Only the errors and the version are importable from here. Everything else comes from the module of
its system: ``integrations_b3.margin_simulator``, ``integrations_b3.rcf_simulator``,
``integrations_b3.imercado``, ``integrations_b3.imercado.portal`` and ``integrations_b3.line_b3``.
"""

from importlib.metadata import PackageNotFoundError, version

from integrations_b3.errors import (
    AuthenticationError,
    IntegrationsB3Error,
    LayoutError,
    PortalError,
    RequestError,
    SimulationError,
)


try:
    __version__ = version("integrations-b3")
except PackageNotFoundError:  # pragma: no cover - source tree without an installed dist
    __version__ = "0.0.0"


__all__ = [
    "__version__",
    "AuthenticationError",
    "IntegrationsB3Error",
    "LayoutError",
    "PortalError",
    "RequestError",
    "SimulationError",
]
