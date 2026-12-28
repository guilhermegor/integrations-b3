"""Clients for the B3 systems a participant uses, and for the public margin simulator.

Every public name is also importable from here, except those of the three subpackages that open a
session: ``integrations_b3.line_b3``, ``integrations_b3.rcf_simulator`` and
``integrations_b3.imercado.portal`` each have their own ``open_session``, so they are imported
from their own path.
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
from integrations_b3.imercado import (
    CustodianHolding,
    DepositedCollateral,
    FundCapitalRisk,
    Imbarq014,
    RequiredMargin,
    read_imbarq014,
    read_rcf,
)
from integrations_b3.margin_simulator import (
    MAX_POSITIONS,
    MarginResult,
    ReferenceData,
    RiskPosition,
    SymbolGroup,
    calculate_risk,
    fetch_reference_data,
)


try:
    __version__ = version("integrations-b3")
except PackageNotFoundError:  # pragma: no cover - source tree without an installed dist
    __version__ = "0.0.0"


__all__ = [
    "__version__",
    "AuthenticationError",
    "calculate_risk",
    "CustodianHolding",
    "DepositedCollateral",
    "fetch_reference_data",
    "FundCapitalRisk",
    "Imbarq014",
    "IntegrationsB3Error",
    "LayoutError",
    "MarginResult",
    "MAX_POSITIONS",
    "PortalError",
    "read_imbarq014",
    "read_rcf",
    "ReferenceData",
    "RequestError",
    "RequiredMargin",
    "RiskPosition",
    "SimulationError",
    "SymbolGroup",
]
