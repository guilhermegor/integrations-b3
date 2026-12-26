"""Entities of a risk profile (``enty``).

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
    _fetch_any,
    _fetch_list,
    _quote_code,
    _send,
)


@type_checker
def fetch_enty_all(
    session: LineSession, *, participant_code: str | int, profile_id: str | int
) -> list[object] | dict[str, object]:
    """Fetch the entities of a participant that have a risk profile.

    Parameters
    ----------
    session : LineSession
        An open session.
    participant_code : str or int
        Participant code.
    profile_id : str or int
        Risk profile.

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

    Notes
    -----
    The guide says the answer is paginated for documents, without saying how.

    References
    ----------
    .. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.7, p. 35.
       https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
    """
    return _fetch_any(
        session,
        str_path="/v1.0/riskProfile/enty",
        params={"participantCode": str(participant_code), "id": str(profile_id)},
    )


@type_checker
def fetch_enty(session: LineSession, *, profile_id: str | int) -> list[object]:
    """Fetch the entities that have one risk profile.

    Parameters
    ----------
    session : LineSession
        An open session.
    profile_id : str or int
        Risk profile (``prflId``).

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
    .. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.7, p. 35.
       https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
    """
    return _fetch_list(session, str_path=f"/v1.0/riskProfile/{_quote_code(profile_id)}/enty")


@type_checker
def register_enty(
    session: LineSession, *, profile_id: str | int, body: Mapping[str, object]
) -> object:
    """Give a risk profile to an entity.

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
    The guide shows no body for this call.
    Not verified against B3's certification environment.

    References
    ----------
    .. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.7, p. 35.
       https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
    """
    return _send(
        session,
        str_method="POST",
        str_path=f"/v1.0/riskProfile/{_quote_code(profile_id)}/enty",
        body=body,
    )
