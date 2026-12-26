"""Instruments known to LINE.

References
----------
.. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.9 and 5.10.
   https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
"""

from __future__ import annotations

from integrations_b3._internal.utils.typing import type_checker
from integrations_b3.line_b3._transport import LineSession, _fetch_list, _fetch_object, _quote_code


@type_checker
def fetch_symbols(session: LineSession) -> list[object]:
    """Fetch the instruments.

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
    .. [1] B3. *Guia API LINE 5.0*, version 5, July 2026: it does not list this address, which
    comes from the ``stpstone`` client of LINE 5.0.
       https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
    """
    return _fetch_list(session, str_path="/v1.0/symbol")


@type_checker
def fetch_symbol(session: LineSession, *, symbol: str | int) -> dict[str, object]:
    """Fetch one instrument by its trading code.

    Parameters
    ----------
    session : LineSession
        An open session.
    symbol : str or int
        Trading code.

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
    .. [1] B3. *Guia API LINE 5.0*, version 5, July 2026: it does not list this address, which
    comes from the ``stpstone`` client of LINE 5.0.
       https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
    """
    return _fetch_object(session, str_path=f"/v1.0/symbol/{_quote_code(symbol)}")
