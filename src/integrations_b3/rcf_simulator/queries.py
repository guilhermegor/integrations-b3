"""The three queries: reference data, accounts and the copy of a real portfolio.

References
----------
.. [1] B3. *Manual Webservice, API RCF (Risco de Capital de Fundo)*, version 1.0, January 2025,
   sections 3.1.3-3.1.5, p. 13-21.
   https://www.b3.com.br/lumis/portal/file/fileDownload.jsp?fileId=8AE490CA93CEEB9201953D2DD6962A0F
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal

from integrations_b3._internal.utils.typing import TypeChecker, type_checker
from integrations_b3.rcf_simulator._codec import _read, _read_all, _text
from integrations_b3.rcf_simulator._transport import RcfSession, _fetch_pages
from integrations_b3.rcf_simulator.positions import RiskPosition


@dataclass(frozen=True)
class OtcContractCodes(metaclass=TypeChecker):
    """An accepted OTC contract (manual, section 3.1.3, p. 14).

    Attributes
    ----------
    contract_code : str
        Contract.
    otc_indicator_contract_codes : tuple of str
        Its indicators.
    """

    contract_code: str
    otc_indicator_contract_codes: tuple[str, ...]


@dataclass(frozen=True)
class InstrumentGroup(metaclass=TypeChecker):
    """Instruments accepted for one kind of position (manual, section 3.1.3, p. 14).

    Attributes
    ----------
    position_type_id : int
        Kind of position.
    security_type_code : int
        Kind of instrument.
    symbols : tuple of str
        Trading codes.
    underlying_symbols : tuple of str
        Underlyings.
    otc_contracts : tuple of OtcContractCodes
        OTC contracts.
    """

    position_type_id: int
    security_type_code: int
    symbols: tuple[str, ...]
    underlying_symbols: tuple[str, ...]
    otc_contracts: tuple[OtcContractCodes, ...]


@dataclass(frozen=True)
class ReferenceData(metaclass=TypeChecker):
    """What a calculation needs first (manual, section 3.1.3, p. 13-15).

    Attributes
    ----------
    token : str
        ``referenceDataToken``, left out of ``repr``.
    liquidity_resource_limit : decimal.Decimal or None
        Largest liquidity resource; the manual does not mark it as mandatory.
    groups : tuple of InstrumentGroup
        Accepted instruments.
    """

    token: str = field(repr=False)
    liquidity_resource_limit: Decimal | None
    groups: tuple[InstrumentGroup, ...]


@dataclass(frozen=True)
class RiskAccount(metaclass=TypeChecker):
    """An account the credential can see (manual, section 3.1.4, p. 15-17).

    Attributes
    ----------
    participant_id : str
        Participant.
    account_id : str
        Account.
    """

    participant_id: str
    account_id: str


@dataclass(frozen=True)
class RiskPortfolio(metaclass=TypeChecker):
    """A copy of a real portfolio (manual, section 3.1.5, p. 18-21).

    Attributes
    ----------
    token : str
        ``riskPortfolioToken``, left out of ``repr``.
    calculation_timestamp : datetime.datetime
        When B3 says it was calculated.
    positions : tuple of RiskPosition
        Its lines.
    """

    token: str = field(repr=False)
    calculation_timestamp: datetime
    positions: tuple[RiskPosition, ...]


@type_checker
def fetch_reference_data(session: RcfSession) -> ReferenceData:
    """Fetch the calculation token and the accepted instruments (manual, 3.1.3, p. 13-15).

    The limit is read as ``liquidityResourceLimitQuantity`` (p. 14), or else as
    ``liquidityResourceLimit``: the table of p. 13 writes ``LiquidityResourceLimit``, with the
    capital it also gives ``SecurityGroups``, whose JSON key is ``securityGroups``.

    Parameters
    ----------
    session : RcfSession
        An open session.

    Returns
    -------
    ReferenceData
        Pass it to :func:`start_calculation`.

    Raises
    ------
    AuthenticationError
        If the session is closed or B3 refuses the token.
    RequestError
        If a page is refused, missing, inconsistent or in another format.
    """
    str_route = "/reference-data"
    dict_head, list_groups = _fetch_pages(
        session, str_route=str_route, str_records="securityGroups", is_counted=False
    )
    str_limit = "liquidityResourceLimitQuantity"
    if dict_head.get(str_limit) is None:
        str_limit = "liquidityResourceLimit"
    obj_limit = dict_head.get(str_limit)
    return ReferenceData(
        token=_text(dict_head, str_name="referenceDataToken", str_route=str_route),
        liquidity_resource_limit=None
        if obj_limit is None
        else _read(Decimal, obj_value=obj_limit, str_name=f"{str_route}: {str_limit}"),
        groups=_read_all(InstrumentGroup, obj_value=list_groups, str_name=str_route),
    )


@type_checker
def fetch_risk_accounts(session: RcfSession) -> tuple[RiskAccount, ...]:
    """Fetch the accounts the credential can see (manual, section 3.1.4, p. 15-17).

    Parameters
    ----------
    session : RcfSession
        An open session.

    Returns
    -------
    tuple of RiskAccount
        Every account, from every page.

    Raises
    ------
    AuthenticationError
        If the session is closed or B3 refuses the token.
    RequestError
        If a page is refused, missing, inconsistent or in another format.
    """
    str_route = "/risk-accounts"
    _, list_accounts = _fetch_pages(session, str_route=str_route, str_records="riskAccounts")
    return _read_all(RiskAccount, obj_value=list_accounts, str_name=str_route)


@type_checker
def fetch_risk_portfolio(
    session: RcfSession,
    *,
    participant_id: str,
    account_id: str,
    end_of_day: bool | None = None,
) -> RiskPortfolio:
    """Copy a real portfolio (manual, section 3.1.5, p. 18-21).

    Parameters
    ----------
    session : RcfSession
        An open session.
    participant_id : str
        Participant.
    account_id : str
        Account.
    end_of_day : bool or None, optional
        ``isEod``: copy the end-of-day portfolio; ``None`` does not send it.

    Returns
    -------
    RiskPortfolio
        The copy, with every line of every page.

    Raises
    ------
    AuthenticationError
        If the session is closed or B3 refuses the token.
    RequestError
        If a page is refused, missing, inconsistent or in another format, including a position
        field this client does not know.
    """
    str_route = "/risk-portfolio/"
    dict_params = {"participantId": participant_id, "accountId": account_id}
    if end_of_day is not None:
        dict_params["isEod"] = str(end_of_day).lower()
    dict_head, list_positions = _fetch_pages(
        session, str_route=str_route, str_records="riskPositions", dict_params=dict_params
    )
    str_stamp = _text(dict_head, str_name="calculationTimestamp", str_route=str_route)
    return RiskPortfolio(
        token=_text(dict_head, str_name="riskPortfolioToken", str_route=str_route),
        calculation_timestamp=_read(
            datetime, obj_value=str_stamp, str_name=f"{str_route}: calculationTimestamp"
        ),
        positions=_read_all(RiskPosition, obj_value=list_positions, str_name=str_route),
    )
