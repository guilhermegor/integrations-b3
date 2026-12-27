"""Registration data and trading mode.

References
----------
.. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.5.
   https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
"""

from __future__ import annotations

from collections.abc import Mapping

from integrations_b3._internal.utils.typing import type_checker
from integrations_b3.line_b3._transport import LineSession, _fetch_list, _quote_code, _send


@type_checker
def fetch_all(session: LineSession, *, filters: Mapping[str, str] | None = None) -> list[object]:
    """Fetch the traders.

    Parameters
    ----------
    session : LineSession
        An open session.
    filters : Mapping[str, str] or None, optional
        Query string; the keys known are ``traderId``.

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
    .. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.5, p. 28.
       https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
    """
    return _fetch_list(session, str_path="/v1.0/operationsProfessionalParticipant", params=filters)


@type_checker
def fetch_codes(session: LineSession, *, filters: Mapping[str, str] | None = None) -> list[object]:
    """Fetch the trader codes.

    Parameters
    ----------
    session : LineSession
        An open session.
    filters : Mapping[str, str] or None, optional
        Query string; the keys known are ``participantCode`` and ``traderCode``.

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
    .. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.5, p. 31.
       https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
    """
    return _fetch_list(
        session, str_path="/v1.0/operationsProfessionalParticipant/code", params=filters
    )


@type_checker
def set_mode(
    session: LineSession, *, trader_id: str | int, is_protected: bool, is_blocked: bool
) -> object:
    """Set the protected and blocked modes of a trader.

    Parameters
    ----------
    session : LineSession
        An open session.
    trader_id : str or int
        Trader (``oprnsPrfalPtcptId``).
    is_protected : bool
        ``isProtected``.
    is_blocked : bool
        ``isBlocked``.

    Returns
    -------
    object
        B3's answer, ``None`` when it is empty.

    Raises
    ------
    ValueError
        If an identifier is blank or a dot segment; nothing is sent.
    AuthenticationError
        If the session is closed, or B3 refuses the token.
    RequestError
        If there is no answer or B3 refuses the call.

    Notes
    -----
    Not verified against B3's certification environment.

    References
    ----------
    .. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.5, p. 28.
       https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
    """
    return _send(
        session,
        str_method="POST",
        str_path=f"/v1.0/operationsProfessionalParticipant/{_quote_code(trader_id)}",
        body={"isProtected": is_protected, "isBlocked": is_blocked},
    )
