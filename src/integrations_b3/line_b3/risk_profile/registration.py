"""Registration data and trading mode.

References
----------
.. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.7.
   https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
"""

from __future__ import annotations

from collections.abc import Mapping

from integrations_b3._internal.utils.typing import type_checker
from integrations_b3.line_b3._transport import (
    LineSession,
    _fetch_list,
    _fetch_object,
    _quote_code,
    _send,
)


@type_checker
def fetch_all(session: LineSession, *, filters: Mapping[str, str] | None = None) -> list[object]:
    """Fetch the risk profiles.

    Parameters
    ----------
    session : LineSession
        An open session.
    filters : Mapping[str, str] or None, optional
        Query string; the keys known are ``participantCode``.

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
    .. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.7, p. 35.
       https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
    """
    return _fetch_list(session, str_path="/v1.0/riskProfile", params=filters)


@type_checker
def create(
    session: LineSession, *, participant_code: str | int, body: Mapping[str, object]
) -> object:
    """Create a risk profile.

    Parameters
    ----------
    session : LineSession
        An open session.
    participant_code : str or int
        Participant code.
    body : Mapping[str, object]
        JSON body, by B3's names.

    Returns
    -------
    object
        B3's answer, ``None`` when it is empty.

    Raises
    ------
    TypeError
        If the body holds a value JSON cannot take.
    AuthenticationError
        If the session is closed, or B3 refuses the token.
    RequestError
        If there is no answer or B3 refuses the call.

    Notes
    -----
    The guide's example has ``id``, ``name``, ``pnp``, ``participant``, ``entityType`` and
    ``type``.
    Not verified against B3's certification environment.

    References
    ----------
    .. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.7, p. 35.
       https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
    """
    return _send(
        session,
        str_method="POST",
        str_path="/v1.0/riskProfile",
        params={"participantCode": str(participant_code)},
        body=body,
    )


@type_checker
def fetch(session: LineSession, *, profile_id: str | int) -> dict[str, object]:
    """Fetch one risk profile.

    Parameters
    ----------
    session : LineSession
        An open session.
    profile_id : str or int
        Risk profile (``prflId``).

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
    .. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.7, p. 35.
       https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
    """
    return _fetch_object(session, str_path=f"/v1.0/riskProfile/{_quote_code(profile_id)}")


@type_checker
def register(session: LineSession, *, profile_id: str | int, body: Mapping[str, object]) -> object:
    """Register the information of one risk profile.

    Parameters
    ----------
    session : LineSession
        An open session.
    profile_id : str or int
        Risk profile (``prflId``).
    body : Mapping[str, object]
        JSON body, by B3's names.

    Returns
    -------
    object
        B3's answer, ``None`` when it is empty.

    Raises
    ------
    ValueError
        If an identifier is blank or a dot segment; nothing is sent.
    TypeError
        If the body holds a value JSON cannot take.
    AuthenticationError
        If the session is closed, or B3 refuses the token.
    RequestError
        If there is no answer or B3 refuses the call.

    Notes
    -----
    The guide shows two bodies: ``id``, ``name``, ``pnp``, ``participant``, ``entityType`` and
    ``type`` (p. 36), and ``isProtected``, ``isBlocked``, ``isBlockedTrading``, ``profileFull``,
    ``rmktEvaluation`` and ``rmktnEvaluation`` (p. 39).
    Not verified against B3's certification environment.

    References
    ----------
    .. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.7, p. 35.
       https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
    """
    return _send(
        session,
        str_method="POST",
        str_path=f"/v1.0/riskProfile/{_quote_code(profile_id)}",
        body=body,
    )


@type_checker
def delete(session: LineSession, *, profile_id: str | int) -> object:
    """Delete one risk profile.

    Parameters
    ----------
    session : LineSession
        An open session.
    profile_id : str or int
        Risk profile (``prflId``).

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
    The path is the table's; the example on p. 36 leaves ``riskProfile`` out.
    Not verified against B3's certification environment.

    References
    ----------
    .. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.7, p. 35.
       https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
    """
    return _send(
        session, str_method="DELETE", str_path=f"/v1.0/riskProfile/{_quote_code(profile_id)}"
    )
