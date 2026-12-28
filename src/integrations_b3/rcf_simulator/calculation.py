"""The simulation itself, in two steps: ask once, then fetch with the token as often as needed.

References
----------
.. [1] B3. *Manual Webservice, API RCF (Risco de Capital de Fundo)*, version 1.0, January 2025,
   section 3.1.6, p. 22-27.
   https://www.b3.com.br/lumis/portal/file/fileDownload.jsp?fileId=8AE490CA93CEEB9201953D2DD6962A0F
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from urllib.parse import quote

from integrations_b3._internal.utils.typing import TypeChecker, type_checker
from integrations_b3.errors import RequestError
from integrations_b3.rcf_simulator._codec import (
    _json_object,
    _object,
    _read,
    _read_all,
    _require,
    _text,
)
from integrations_b3.rcf_simulator._transport import (
    RcfSession,
    _fetch_pages,
    _require_ok_status,
    _require_open,
    _send,
)
from integrations_b3.rcf_simulator.positions import RiskPosition
from integrations_b3.rcf_simulator.queries import ReferenceData, RiskPortfolio


_SET_UNSAFE_CODES = frozenset({"", ".", ".."})


@dataclass(frozen=True)
class FcrLine(metaclass=TypeChecker):
    """RCF of one instrument (manual, section 3.1.6, p. 24-25).

    Attributes
    ----------
    fcr_value : decimal.Decimal
        RCF of the line.
    position_type_code : str or None
        As B3 sends it.
    operation_type_code : str or None
        As B3 sends it.
    security_id : str or None
        Instrument identifier.
    security_exchange_code : str or None
        Exchange.
    security_source_code : str or None
        Source of the identifier.
    symbol : str or None
        Trading code.
    asset_code : str or None
        Asset.
    position_quantity : decimal.Decimal or None
        Quantity.
    core0_flow_value : decimal.Decimal or None
        ``core0FlowValue``.
    mtm_flow_value : decimal.Decimal or None
        ``mtmFlowValue``.
    """

    fcr_value: Decimal
    position_type_code: str | None = None
    operation_type_code: str | None = None
    security_id: str | None = None
    security_exchange_code: str | None = None
    security_source_code: str | None = None
    symbol: str | None = None
    asset_code: str | None = None
    position_quantity: Decimal | None = None
    core0_flow_value: Decimal | None = None
    mtm_flow_value: Decimal | None = None


@dataclass(frozen=True)
class FcrResult(metaclass=TypeChecker):
    """RCF of a simulated portfolio (manual, section 3.1.6, p. 24-25).

    Attributes
    ----------
    reference_date : datetime.date
        ``referenceDate``.
    total_fcr : decimal.Decimal
        Total RCF.
    lines : tuple of FcrLine
        RCF by instrument.
    messages : tuple of str
        ``status.messageStatus``; B3 can send text with a successful result (p. 24).
    """

    reference_date: date
    total_fcr: Decimal
    lines: tuple[FcrLine, ...]
    messages: tuple[str, ...]


@type_checker
def start_calculation(  # noqa: PLR0913 -- one keyword per part of the body
    session: RcfSession,
    *,
    positions: Sequence[RiskPosition] = (),
    reference_data: ReferenceData,
    liquidity_resource: Decimal,
    portfolio: RiskPortfolio | None = None,
    excluded_positions: Sequence[int] = (),
) -> str:
    """Ask for a simulation, **which B3 charges**, and return its token (manual, 3.1.6, p. 22-27).

    The ``POST`` is sent once and never retried: after an error it may still have run.

    Parameters
    ----------
    session : RcfSession
        An open session.
    positions : Sequence[RiskPosition], optional
        Hypothetical lines; needed when there is no ``portfolio``.
    reference_data : ReferenceData
        From :func:`fetch_reference_data`.
    liquidity_resource : Decimal
        Liquidity resource.
    portfolio : RiskPortfolio or None, optional
        A copied portfolio, sent by its token; ``None`` is a new one, with an empty token
        (p. 18). Its lines are not sent again.
    excluded_positions : Sequence[int], optional
        ``position_identification`` of the copied lines to leave out; needs ``portfolio``.

    Returns
    -------
    str
        The calculation token; keep it and pass it to :func:`fetch_calculation`.

    Raises
    ------
    ValueError
        If there is no portfolio and no position, or an excluded id is not a line of the
        portfolio.
    AuthenticationError
        If the session is closed or B3 refuses the token.
    RequestError
        If there is no answer, B3 refuses it or the answer has no token.
    """
    _require_input(
        portfolio is not None or bool(positions),
        str_message="a calculation needs a portfolio or at least one position",
    )
    _require_input(
        set(excluded_positions) <= _copied_ids(portfolio),
        str_message="an excluded position is not a line of the copied portfolio",
    )
    dict_data = {
        "referenceData": {"referenceDataToken": reference_data.token},
        "riskPortfolioToken": "" if portfolio is None else portfolio.token,
        "liquidityResource": {"value": liquidity_resource},
        "riskPositions": [_json_object(cls_position) for cls_position in positions],
        "positionExclusions": [{"positionIdentification": i} for i in excluded_positions],
    }
    return _post_calculation(session, dict_data=dict_data)


@type_checker
def _copied_ids(portfolio: RiskPortfolio | None) -> set[int | None]:
    """Return the ids of the copied lines, the only ones that can be excluded.

    Parameters
    ----------
    portfolio : RiskPortfolio or None
        The copy, with every line.

    Returns
    -------
    set of int or None
        ``position_identification`` of each line with a ``position``; empty without a copy.
    """
    tuple_lines = () if portfolio is None else portfolio.positions
    return {
        cls_line.position.position_identification for cls_line in tuple_lines if cls_line.position
    }


@type_checker
def _is_fetchable(str_token: str) -> bool:
    """Say whether a calculation token can be put in the path of the ``GET``.

    Parameters
    ----------
    str_token : str
        The token.

    Returns
    -------
    bool
        ``False`` when it is blank or a dot segment, which would address another resource.
    """
    return str_token.strip() not in _SET_UNSAFE_CODES


@type_checker
def _require_input(is_ok: bool, *, str_message: str) -> None:
    """Refuse a caller's input before anything is sent.

    Parameters
    ----------
    is_ok : bool
        The check.
    str_message : str
        What is wrong.

    Raises
    ------
    ValueError
        If the check failed.
    """
    if not is_ok:
        raise ValueError(str_message)


@type_checker
def _post_calculation(session: RcfSession, *, dict_data: Mapping[str, object]) -> str:
    """Send the charged call once and return its token.

    Parameters
    ----------
    session : RcfSession
        An open session.
    dict_data : Mapping[str, object]
        The ``data`` object of the body.

    Returns
    -------
    str
        The calculation token.

    Raises
    ------
    RequestError
        If there is no answer, B3 refuses it or the answer has no token that can be fetched.
    """
    str_route = "/fcr-calculation"
    _require_open(session)
    try:
        obj_answer = _send(
            session,
            str_method="POST",
            str_route=str_route,
            str_path=str_route,
            json_body={"data": dict_data},
        )
        str_token = _text(
            _object(obj_answer, str_name="data", str_route=str_route),
            str_name="riskCalculationToken",
            str_route=str_route,
        )
        _require(
            _is_fetchable(str_token),
            str_message=f"{str_route}: riskCalculationToken cannot be fetched",
        )
        return str_token
    except RequestError as err:
        raise type(err)(
            f"{err}; not retried, because the simulation may have been charged", status=err.status
        ) from None


@type_checker
def fetch_calculation(session: RcfSession, *, calculation_token: str) -> FcrResult:
    """Fetch the result of a simulation (manual, section 3.1.6, p. 23-25).

    The manual gives no polling interval, so there is no waiting loop: while the result is not
    there, this raises and the caller calls it again with the same token.

    Parameters
    ----------
    session : RcfSession
        An open session.
    calculation_token : str
        From :func:`start_calculation`.

    Returns
    -------
    FcrResult
        Total and lines, from every page.

    Raises
    ------
    ValueError
        If the token is blank or a dot segment.
    AuthenticationError
        If the session is closed or B3 refuses the token.
    SimulationError
        If ``status.requestStatus`` is not ``0``.
    RequestError
        If a page is refused, missing, inconsistent or in another format.
    """
    _require_input(
        _is_fetchable(calculation_token),
        str_message="the calculation token is blank or a dot segment",
    )
    str_route = "/fcr-calculation/{token}"
    dict_head, list_lines = _fetch_pages(
        session,
        str_route=str_route,
        str_path=f"/fcr-calculation/{quote(calculation_token, safe='')}",
        str_records="positions",
    )
    tuple_messages = _require_ok_status(dict_head, str_route=str_route)
    dict_total = _object(dict_head, str_name="totalFcr", str_route=str_route)
    str_date = _text(dict_head, str_name="referenceDate", str_route=str_route)
    return FcrResult(
        reference_date=_read(date, obj_value=str_date, str_name=f"{str_route}: referenceDate"),
        total_fcr=_read(
            Decimal, obj_value=dict_total.get("value"), str_name=f"{str_route}: totalFcr"
        ),
        lines=_read_all(FcrLine, obj_value=list_lines, str_name=str_route),
        messages=tuple_messages,
    )
