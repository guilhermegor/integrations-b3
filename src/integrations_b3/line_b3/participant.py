"""The participant's own settings at the pre-trade risk level.

References
----------
.. [1] B3. *Guide to LINE 5.0 API*, section 4.6.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence

from integrations_b3._internal.utils.typing import type_checker
from integrations_b3.line_b3._transport import LineSession, _fetch_object, _quote_code, _send


@type_checker
def fetch_participant(session: LineSession, *, participant_id: str | int) -> dict[str, object]:
    """Fetch the data of a participant.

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
        If an identifier is blank or a dot segment.
    AuthenticationError
        If the session is closed, or B3 refuses the token.
    RequestError
        If there is no answer, B3 refuses the call or the answer is not a dict.

    References
    ----------
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.6.
    """
    return _fetch_object(session, str_path=f"/v1.0/participant/{_quote_code(participant_id)}")


@type_checker
def register_participant(
    session: LineSession,
    *,
    participant_id: str | int,
    body: Mapping[str, object] | Sequence[Mapping[str, object]],
) -> object:
    """Register the data of a participant.

    Parameters
    ----------
    session : LineSession
        An open session.
    participant_id : str or int
        Participant (``ptcptId``).
    body : Mapping[str, object] or Sequence[Mapping[str, object]]
        JSON body; the guide does not describe it.

    Returns
    -------
    object
        B3's answer, ``None`` when it is empty.

    Raises
    ------
    ValueError
        If an identifier is blank or a dot segment.
    TypeError
        If the body holds a value JSON cannot take.
    AuthenticationError
        If the session is closed, or B3 refuses the token.
    RequestError
        If there is no answer or B3 refuses the call.

    Notes
    -----
    Not verified against B3's certification environment.

    References
    ----------
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.6.
    """
    return _send(
        session,
        str_method="POST",
        str_path=f"/v1.0/participant/{_quote_code(participant_id)}",
        body=body,
    )
