"""Limits set by the exchange.

References
----------
.. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.9 and 5.10.
   https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
"""

from __future__ import annotations

from collections.abc import Mapping

from integrations_b3._internal.utils.typing import type_checker
from integrations_b3.line_b3._transport import LineSession, _fetch_list, _fetch_object, _quote_code


@type_checker
def fetch_authorized_markets(session: LineSession) -> list[object]:
    """Fetch the exchange limits of the authorized markets.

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
    .. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.9, p. 41.
       https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
    """
    return _fetch_list(session, str_path="/v1.0/exchangeLimits/autorizedMarkets")


@type_checker
def fetch_maturities(session: LineSession) -> list[object]:
    """Fetch the exchange limit instruments by asset.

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
    .. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.9, p. 41.
       https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
    """
    return _fetch_list(session, str_path="/v1.0/exchangeLimits/maturities")


@type_checker
def fetch_instruments(session: LineSession) -> list[object]:
    """Fetch the SPCI and SPVI limits by asset.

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
    .. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.9, p. 41.
       https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
    """
    return _fetch_list(session, str_path="/v1.0/exchangeLimits/instruments")


@type_checker
def fetch_spxi_instruments(session: LineSession, *, symbol: str | None = None) -> list[object]:
    """Fetch the exchange's ``spxi`` limits.

    Parameters
    ----------
    session : LineSession
        An open session.
    symbol : str or None, optional
        Sent in the body, as the guide's example does.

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
    .. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.9, p. 41.
       https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
    """
    return _fetch_list(
        session,
        str_path="/v1.0/exchangeLimits/lmt/spxi/instruments",
        body=None if symbol is None else {"symbol": symbol},
    )


@type_checker
def fetch_tmox_instruments(session: LineSession, *, symbol: str | None = None) -> list[object]:
    """Fetch the exchange's ``tmox`` limits.

    Parameters
    ----------
    session : LineSession
        An open session.
    symbol : str or None, optional
        Sent in the body, as the guide's example does.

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
    .. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.9, p. 41.
       https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
    """
    return _fetch_list(
        session,
        str_path="/v1.0/exchangeLimits/lmt/tmox/instruments",
        body=None if symbol is None else {"symbol": symbol},
    )


@type_checker
def fetch_terms(session: LineSession, *, symbol: str | None = None) -> list[object]:
    """Fetch the exchange's forward limits.

    Parameters
    ----------
    session : LineSession
        An open session.
    symbol : str or None, optional
        Sent in the body, as the guide's example does.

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
    .. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.9, p. 41.
       https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
    """
    return _fetch_list(
        session,
        str_path="/v1.0/exchangeLimits/terms",
        body=None if symbol is None else {"symbol": symbol},
    )


@type_checker
def fetch_irmkt(session: LineSession) -> list[object]:
    """Fetch the exchange's IRMKT limits.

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
    .. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.9, p. 41.
       https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
    """
    return _fetch_list(session, str_path="/v1.0/exchangeLimits/irmkt")


@type_checker
def fetch_participants(session: LineSession) -> list[object]:
    """Fetch the PNP participants and brokers.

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
    .. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.9, p. 42.
       https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
    """
    return _fetch_list(session, str_path="/v1.0/exchangeLimits/participant")


@type_checker
def fetch_spxi(session: LineSession, *, participant_code: str | int) -> list[object]:
    """Fetch the exchange's ``spxi`` limits of one broker.

    Parameters
    ----------
    session : LineSession
        An open session.
    participant_code : str or int
        Participant code (``brokerCode``).

    Returns
    -------
    list[object]
        The answer as B3 sends it.

    Raises
    ------
    ValueError
        If an identifier is blank or a dot segment; nothing is sent.
    AuthenticationError
        If the session is closed, or B3 refuses the token.
    RequestError
        If there is no answer, B3 refuses the call or the answer is not a list.

    References
    ----------
    .. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.9, p. 42.
       https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
    """
    return _fetch_list(
        session, str_path=f"/v1.0/exchangeLimits/spxi/{_quote_code(participant_code)}"
    )


@type_checker
def fetch_participant(session: LineSession, *, participant_code: str | int) -> dict[str, object]:
    """Fetch the characteristics of one broker.

    Parameters
    ----------
    session : LineSession
        An open session.
    participant_code : str or int
        Participant code (``brokerCode``).

    Returns
    -------
    dict[str, object]
        The answer as B3 sends it.

    Raises
    ------
    ValueError
        If an identifier is blank or a dot segment; nothing is sent.
    AuthenticationError
        If the session is closed, or B3 refuses the token.
    RequestError
        If there is no answer, B3 refuses the call or the answer is not a dict.

    References
    ----------
    .. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.9, p. 42.
       https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
    """
    return _fetch_object(
        session, str_path=f"/v1.0/exchangeLimits/participant/{_quote_code(participant_code)}"
    )


@type_checker
def fetch_find_instruments(session: LineSession, *, body: Mapping[str, object]) -> list[object]:
    """Search the instruments of the exchange limits.

    Parameters
    ----------
    session : LineSession
        An open session.
    body : Mapping[str, object]
        JSON body, by B3's names.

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

    Notes
    -----
    The guide shows only the body ``symbol``, without the method; the ``POST`` and the body
    ``authorizedMarketGroupId`` with ``isLimitSetted`` are the ``stpstone`` client's.

    References
    ----------
    .. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.9, p. 43.
       https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
    """
    return _fetch_list(
        session, str_method="POST", str_path="/v1.0/exchangeLimits/findInstruments", body=body
    )
