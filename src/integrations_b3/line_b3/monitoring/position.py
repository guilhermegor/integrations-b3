"""Positions.

References
----------
.. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.1, 5.3, 5.8 and 5.11.
   https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
"""

from __future__ import annotations

from collections.abc import Mapping

from integrations_b3._internal.utils.typing import type_checker
from integrations_b3.line_b3._transport import LineSession, _fetch_any, _fetch_list


@type_checker
def fetch_position_history(session: LineSession, *, body: Mapping[str, object]) -> list[object]:
    """Fetch the history of a participant's positions.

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
    The guide's example has ``broker``, ``metricCodes``, ``entityCode``, ``entityType``,
    ``pcoBroker``, ``periodEnd`` and ``periodStart``.

    References
    ----------
    .. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.8, p. 40.
       https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
    """
    return _fetch_list(session, str_method="POST", str_path="/v1.0/position/hstry", body=body)


@type_checker
def fetch_current_positions(
    session: LineSession, *, participant_code: str | int, entity_code: str | int
) -> list[object] | dict[str, object]:
    """Fetch the current positions.

    Parameters
    ----------
    session : LineSession
        An open session.
    participant_code : str or int
        Participant code (``brokerCode``).
    entity_code : str or int
        Entity code (``entCode``).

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
    .. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.8, p. 40.
       https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
    """
    return _fetch_any(
        session,
        str_path="/v1.0/position/cur",
        params={"brokerCode": str(participant_code), "entCode": str(entity_code)},
    )
