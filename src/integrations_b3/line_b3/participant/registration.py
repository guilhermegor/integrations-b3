"""Registration data and trading mode.

References
----------
.. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.6.
   https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
"""

from __future__ import annotations

from collections.abc import Mapping

from integrations_b3._internal.utils.typing import type_checker
from integrations_b3.line_b3._transport import (
    LineSession,
    _fetch_any,
    _fetch_list,
    _fetch_object,
    _quote_code,
)


@type_checker
def fetch_all(session: LineSession, *, filters: Mapping[str, str] | None = None) -> list[object]:
    """Fetch the participants.

    Parameters
    ----------
    session : LineSession
        An open session.
    filters : Mapping[str, str] or None, optional
        Query string; the keys known are ``code``.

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
    .. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.6, p. 33.
       https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
    """
    return _fetch_list(session, str_path="/v1.0/participant", params=filters)


@type_checker
def fetch(session: LineSession, *, participant_id: str | int) -> dict[str, object]:
    """Fetch one participant.

    Parameters
    ----------
    session : LineSession
        An open session.
    participant_id : str or int
        Participant (``ptcptId``).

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
    .. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.6, p. 33.
       https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
    """
    return _fetch_object(session, str_path=f"/v1.0/participant/{_quote_code(participant_id)}")


@type_checker
def fetch_base(session: LineSession) -> list[object] | dict[str, object]:
    """Fetch complementary information of the participants.

    Parameters
    ----------
    session : LineSession
        An open session.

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
    .. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.6, p. 33.
       https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
    """
    return _fetch_any(session, str_path="/v1.0/participant/base")


@type_checker
def fetch_pco(session: LineSession, *, filters: Mapping[str, str] | None = None) -> list[object]:
    """Fetch the PCO participants.

    Parameters
    ----------
    session : LineSession
        An open session.
    filters : Mapping[str, str] or None, optional
        Query string; the keys known are ``code``.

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
    .. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.6, p. 33.
       https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
    """
    return _fetch_list(session, str_path="/v1.0/participant/pco", params=filters)


@type_checker
def fetch_link(session: LineSession, *, filters: Mapping[str, str] | None = None) -> list[object]:
    """Fetch the parameters of PN and PNP participants with a CAP limit set by the PNP.

    Parameters
    ----------
    session : LineSession
        An open session.
    filters : Mapping[str, str] or None, optional
        Query string; the keys known are ``pnpCode``.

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
    .. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.6, p. 33.
       https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
    """
    return _fetch_list(session, str_path="/v1.0/participant/link", params=filters)
