"""Client of the RCF simulator (*Simulador de Risco de Capital de Fundo*) of B3's Risk Services.

Written from B3's public manual only [1]_ and **never checked against B3**, neither in production
nor in certification. The service needs a contract and an access package, and each simulation is
charged. It is not the RCF report of :mod:`integrations_b3.imercado`, which B3 produces from the
real positions: this asks B3 to simulate a copied or hypothetical portfolio.

The manual documents no logout, no polling interval, no rate limit and no list of status codes.
The documentation page of this package lists each choice made where it is silent or contradicts
itself.

References
----------
.. [1] B3. *Manual Webservice, API RCF (Risco de Capital de Fundo)*, version 1.0, January 2025.
   https://www.b3.com.br/lumis/portal/file/fileDownload.jsp?fileId=8AE490CA93CEEB9201953D2DD6962A0F
"""

from integrations_b3.rcf_simulator._transport import RcfSession
from integrations_b3.rcf_simulator.calculation import (
    FcrLine,
    FcrResult,
    fetch_calculation,
    start_calculation,
)
from integrations_b3.rcf_simulator.positions import (
    Collateral,
    Option,
    OptionBarrier,
    OtcContract,
    Position,
    RiskPosition,
    Security,
    SecurityGroup,
    SecurityLending,
    SwapLeg,
)
from integrations_b3.rcf_simulator.queries import (
    InstrumentGroup,
    OtcContractCodes,
    ReferenceData,
    RiskAccount,
    RiskPortfolio,
    fetch_reference_data,
    fetch_risk_accounts,
    fetch_risk_portfolio,
)
from integrations_b3.rcf_simulator.session import open_session


__all__ = [
    "Collateral",
    "FcrLine",
    "FcrResult",
    "fetch_calculation",
    "fetch_reference_data",
    "fetch_risk_accounts",
    "fetch_risk_portfolio",
    "InstrumentGroup",
    "open_session",
    "Option",
    "OptionBarrier",
    "OtcContract",
    "OtcContractCodes",
    "Position",
    "RcfSession",
    "ReferenceData",
    "RiskAccount",
    "RiskPortfolio",
    "RiskPosition",
    "Security",
    "SecurityGroup",
    "SecurityLending",
    "start_calculation",
    "SwapLeg",
]
