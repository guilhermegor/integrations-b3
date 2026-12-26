"""Limits the exchange sets on the participant, and the authorized markets.

References
----------
.. [1] B3. *Guide to LINE 5.0 API*, section 4.
"""

from __future__ import annotations

from integrations_b3._internal.utils.typing import type_checker
from integrations_b3.line_b3._transport import LineSession, _fetch_list, _quote_code


@type_checker
def fetch_exchange_limits(session: LineSession) -> list[object]:
    """Fetch the exchange's SPCI and SPVI limits of the session's participant.

    Parameters
    ----------
    session : LineSession
        An open session.

    Returns
    -------
    list[object]
        The answer as B3 sends it.

    Raises
    ------
    ValueError
        If an identifier is blank or a dot segment.
    AuthenticationError
        If the session is closed, or B3 refuses the token.
    RequestError
        If there is no answer, B3 refuses the call or the answer is not a list.

    References
    ----------
    .. [1] B3. *Guide to LINE 5.0 API*, section 4. The endpoint is not listed there: it
       comes from the ``stpstone`` client of LINE 5.0.
    """
    return _fetch_list(
        session, str_path=f"/v1.0/exchangeLimits/spxi/{_quote_code(session.broker_code)}"
    )


@type_checker
def fetch_authorized_market_groups(session: LineSession) -> list[object]:
    """Fetch the groups of authorized markets.

    Parameters
    ----------
    session : LineSession
        An open session.

    Returns
    -------
    list[object]
        The answer as B3 sends it.

    Raises
    ------
    AuthenticationError
        If the session is closed, or B3 refuses the token.
    RequestError
        If there is no answer, B3 refuses the call or the answer is not a list.

    References
    ----------
    .. [1] B3. *Guide to LINE 5.0 API*, section 4. The endpoint is not listed there: it
       comes from the ``stpstone`` client of LINE 5.0.
    """
    return _fetch_list(session, str_path="/v1.0/exchangeLimits/autorizedMarkets")


@type_checker
def fetch_group_instruments(session: LineSession, *, group_id: str | int) -> list[object]:
    """Fetch the instruments of a group of authorized markets that have a limit.

    Parameters
    ----------
    session : LineSession
        An open session.
    group_id : str or int
        Group of authorized markets.

    Returns
    -------
    list[object]
        The answer as B3 sends it.

    Raises
    ------
    TypeError
        If the body holds a value JSON cannot take.
    AuthenticationError
        If the session is closed, or B3 refuses the token.
    RequestError
        If there is no answer, B3 refuses the call or the answer is not a list.

    References
    ----------
    .. [1] B3. *Guide to LINE 5.0 API*, section 4. The endpoint is not listed there: it
       comes from the ``stpstone`` client of LINE 5.0.
    """
    return _fetch_list(
        session,
        str_path="/v1.0/exchangeLimits/findInstruments",
        str_method="POST",
        body={"authorizedMarketGroupId": group_id, "isLimitSetted": "true"},
    )
