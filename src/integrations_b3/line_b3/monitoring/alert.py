"""System alerts.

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
def fetch_alerts(session: LineSession, *, alert_seq: str | int) -> list[object]:
    """Fetch the system alerts.

    Parameters
    ----------
    session : LineSession
        An open session.
    alert_seq : str or int
        Sequence number of the alert.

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
    .. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.1, p. 12.
       https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
    """
    return _fetch_list(session, str_path="/v1.0/alert", params={"alertSeq": str(alert_seq)})


@type_checker
def fetch_last_alerts(
    session: LineSession, *, filters: Mapping[str, str] | None = None
) -> list[object]:
    """Fetch the latest alerts.

    Parameters
    ----------
    session : LineSession
        An open session.
    filters : Mapping[str, str] or None, optional
        Query string; the keys known are nothing; the ``stpstone`` client sends ``filterRead``.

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
    .. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.1, p. 12.
       https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
    """
    return _fetch_list(session, str_path="/v1.0/alert/lastalerts", params=filters)


@type_checker
def fetch_alert_list(session: LineSession, *, alert_seq: str | int) -> list[object]:
    """Fetch the alerts from a sequence number on.

    Parameters
    ----------
    session : LineSession
        An open session.
    alert_seq : str or int
        Sequence number of the alert.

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

    Notes
    -----
    The table names it ``alert/listalerts``; the example's address is used.

    References
    ----------
    .. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.1, p. 12.
       https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
    """
    return _fetch_list(
        session, str_path="/v1.0/alert/alertlist", params={"alertSeq": str(alert_seq)}
    )


@type_checker
def fetch_alert_status(
    session: LineSession, *, alert_seq: str | int
) -> list[object] | dict[str, object]:
    """Fetch the status of an alert.

    Parameters
    ----------
    session : LineSession
        An open session.
    alert_seq : str or int
        Sequence number of the alert.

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
    .. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.1, p. 12.
       https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
    """
    return _fetch_any(session, str_path="/v1.0/alert/status", params={"alertSeq": str(alert_seq)})


@type_checker
def fetch_alert_detail(
    session: LineSession, *, alert_seq: str | int
) -> list[object] | dict[str, object]:
    """Fetch the details of an alert.

    Parameters
    ----------
    session : LineSession
        An open session.
    alert_seq : str or int
        Sequence number of the alert.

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
    The table puts the number in the path; the example's query is used.

    References
    ----------
    .. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.1, p. 12.
       https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
    """
    return _fetch_any(session, str_path="/v1.0/alert/detail", params={"alertSeq": str(alert_seq)})


@type_checker
def fetch_alert_full_detail(
    session: LineSession, *, alert_seq: str | int
) -> list[object] | dict[str, object]:
    """Fetch the full details of an alert.

    Parameters
    ----------
    session : LineSession
        An open session.
    alert_seq : str or int
        Sequence number of the alert.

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
    The table writes ``fulldetail/{alertseq}``; the example's address is used.

    References
    ----------
    .. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.1, p. 12.
       https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
    """
    return _fetch_any(
        session, str_path="/v1.0/alert/fullDetail", params={"alertSeq": str(alert_seq)}
    )
