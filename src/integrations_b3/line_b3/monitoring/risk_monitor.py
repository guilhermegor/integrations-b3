"""Risk consumption monitors.

References
----------
.. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.1, 5.3, 5.8 and 5.11.
   https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
"""

from __future__ import annotations

from collections.abc import Mapping

from integrations_b3._internal.utils.typing import type_checker
from integrations_b3.line_b3._transport import LineSession, _fetch_any


@type_checker
def fetch_risk_entity(
    session: LineSession, *, filters: Mapping[str, str] | None = None
) -> list[object] | dict[str, object]:
    """Fetch the market risk consumption by customer or account.

    Parameters
    ----------
    session : LineSession
        An open session.
    filters : Mapping[str, str] or None, optional
        Query string; the keys known are nothing the guide names.

    Returns
    -------
    list[object] or dict[str, object]
        The answer as B3 sends it.

    Raises
    ------
    AuthenticationError
        If the session is closed, or B3 refuses the token.
    RequestError
        If there is no answer, B3 refuses the call or the answer is not a list or a dict.

    References
    ----------
    .. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.11, p. 44.
       https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
    """
    return _fetch_any(session, str_path="/v1.0/riskMonitor/entity", params=filters)


@type_checker
def fetch_risk_instrument(
    session: LineSession, *, filters: Mapping[str, str] | None = None
) -> list[object] | dict[str, object]:
    """Fetch the market risk consumption by instrument.

    Parameters
    ----------
    session : LineSession
        An open session.
    filters : Mapping[str, str] or None, optional
        Query string; the keys known are nothing the guide names.

    Returns
    -------
    list[object] or dict[str, object]
        The answer as B3 sends it.

    Raises
    ------
    AuthenticationError
        If the session is closed, or B3 refuses the token.
    RequestError
        If there is no answer, B3 refuses the call or the answer is not a list or a dict.

    References
    ----------
    .. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.11, p. 44.
       https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
    """
    return _fetch_any(session, str_path="/v1.0/riskMonitor/instrument", params=filters)


@type_checker
def fetch_risk_trade_entity(
    session: LineSession, *, filters: Mapping[str, str] | None = None
) -> list[object] | dict[str, object]:
    """Fetch the realized market risk consumption by customer or account.

    Parameters
    ----------
    session : LineSession
        An open session.
    filters : Mapping[str, str] or None, optional
        Query string; the keys known are nothing the guide names.

    Returns
    -------
    list[object] or dict[str, object]
        The answer as B3 sends it.

    Raises
    ------
    AuthenticationError
        If the session is closed, or B3 refuses the token.
    RequestError
        If there is no answer, B3 refuses the call or the answer is not a list or a dict.

    References
    ----------
    .. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.11, p. 44.
       https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
    """
    return _fetch_any(session, str_path="/v1.0/riskTradeMonitor/entity", params=filters)


@type_checker
def fetch_risk_trade_instrument(
    session: LineSession, *, filters: Mapping[str, str] | None = None
) -> list[object] | dict[str, object]:
    """Fetch the realized market risk consumption by instrument.

    Parameters
    ----------
    session : LineSession
        An open session.
    filters : Mapping[str, str] or None, optional
        Query string; the keys known are nothing the guide names.

    Returns
    -------
    list[object] or dict[str, object]
        The answer as B3 sends it.

    Raises
    ------
    AuthenticationError
        If the session is closed, or B3 refuses the token.
    RequestError
        If there is no answer, B3 refuses the call or the answer is not a list or a dict.

    References
    ----------
    .. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.11, p. 44.
       https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
    """
    return _fetch_any(session, str_path="/v1.0/riskTradeMonitor/instrument", params=filters)
