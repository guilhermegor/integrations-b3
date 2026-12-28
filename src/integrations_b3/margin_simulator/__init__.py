"""Client of B3's public margin simulator (CORE), which needs no login.

The simulator computes the margin of a hypothetical portfolio with the clearing house's own
risk engine, on the prices and scenarios of the last session.

References
----------
.. [1] B3. *Margin simulator*. https://simulador.b3.com.br/
"""

from integrations_b3.margin_simulator.calculation import (
    MAX_POSITIONS,
    MarginResult,
    ReferenceData,
    RiskPosition,
    SymbolGroup,
    calculate_risk,
    fetch_reference_data,
)


__all__ = [
    "calculate_risk",
    "fetch_reference_data",
    "MarginResult",
    "MAX_POSITIONS",
    "ReferenceData",
    "RiskPosition",
    "SymbolGroup",
]
