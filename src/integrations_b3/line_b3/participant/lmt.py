"""The global limits (``lmt``).

References
----------
.. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.6.
   https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
"""

from __future__ import annotations

from integrations_b3._internal.utils.typing import type_checker
from integrations_b3.line_b3._transport import LineSession, _fetch_any, _quote_code


@type_checker
def fetch_lmt_cap_b3(
    session: LineSession, *, participant_code: str | int
) -> list[object] | dict[str, object]:
    """Fetch the exchange's limits of a participant.

    Parameters
    ----------
    session : LineSession
        An open session.
    participant_code : str or int
        Participant code (``brokerCode``).

    Returns
    -------
    list[object] or dict[str, object]
        The answer as B3 sends it.

    Raises
    ------
    ValueError
        If an identifier is blank or a dot segment; nothing is sent.
    AuthenticationError
        If the session is closed, or B3 refuses the token.
    RequestError
        If there is no answer, B3 refuses the call or the answer is not a list or a dict.

    References
    ----------
    .. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.6, p. 34.
       https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
    """
    return _fetch_any(
        session, str_path=f"/v2.0/participant/{_quote_code(participant_code)}/lmt/capB3"
    )
