"""Alert settings (``alertCfgtn``).

References
----------
.. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.1, 5.3, 5.8 and 5.11.
   https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
"""

from __future__ import annotations

from collections.abc import Mapping

from integrations_b3._internal.utils.typing import type_checker
from integrations_b3.line_b3._transport import LineSession, _fetch_list, _send


@type_checker
def fetch_alert_cfgtn(
    session: LineSession, *, filters: Mapping[str, str] | None = None
) -> list[object]:
    """Fetch the alert settings.

    Parameters
    ----------
    session : LineSession
        An open session.
    filters : Mapping[str, str] or None, optional
        Query string; the keys known are ``pcptCd``.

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
    .. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.3, p. 21.
       https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
    """
    return _fetch_list(session, str_path="/v1.0/alertCfgtn", params=filters)


@type_checker
def register_alert_cfgtn(
    session: LineSession, *, participant_code: str | int, body: Mapping[str, object]
) -> object:
    """Register alert parameters.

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
    The guide's example has ``alertEnabledIndicator``, ``alertType``, ``entityType``,
    ``limitPercentageValue`` and ``participantCode``.
    Not verified against B3's certification environment.

    References
    ----------
    .. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.3, p. 21.
       https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
    """
    return _send(
        session,
        str_method="POST",
        str_path="/v1.0/alertCfgtn",
        params={"pcptCd": str(participant_code)},
        body=body,
    )
