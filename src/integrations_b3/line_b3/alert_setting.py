"""Alert settings (``alertCfgtn``).

References
----------
.. [1] B3. *Guide to LINE 5.0 API*, section 4.3.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence

from integrations_b3._internal.utils.typing import type_checker
from integrations_b3.line_b3._transport import LineSession, _fetch_list, _quote_code, _send


@type_checker
def fetch_alert_settings(
    session: LineSession, *, filters: Mapping[str, str] | None = None
) -> list[object]:
    """Fetch the alert settings.

    Parameters
    ----------
    session : LineSession
        An open session.
    filters : Mapping[str, str] or None, optional
        Query string.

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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.3.
    """
    return _fetch_list(session, str_path="/v1.0/alertCfgtn", params=filters)


@type_checker
def register_alert_setting(
    session: LineSession, *, body: Mapping[str, object] | Sequence[Mapping[str, object]]
) -> object:
    """Register alert parameters.

    Parameters
    ----------
    session : LineSession
        An open session.
    body : Mapping[str, object] or Sequence[Mapping[str, object]]
        JSON body; the guide does not describe it.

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
    Not verified against B3's certification environment.

    References
    ----------
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.3.
    """
    return _send(session, str_method="POST", str_path="/v1.0/alertCfgtn", body=body)


@type_checker
def update_alert_setting(
    session: LineSession,
    *,
    alert_setting_id: str | int,
    body: Mapping[str, object] | Sequence[Mapping[str, object]],
) -> object:
    """Register the parameters of one alert.

    Parameters
    ----------
    session : LineSession
        An open session.
    alert_setting_id : str or int
        Alert setting (``alertCfgtnId``).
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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.3.
    """
    return _send(
        session,
        str_method="POST",
        str_path=f"/v1.0/alertCfgtn/{_quote_code(alert_setting_id)}",
        body=body,
    )


@type_checker
def delete_alert_setting(session: LineSession, *, alert_setting_id: str | int) -> object:
    """Delete one alert setting.

    Parameters
    ----------
    session : LineSession
        An open session.
    alert_setting_id : str or int
        Alert setting (``alertCfgtnId``).

    Returns
    -------
    object
        B3's answer, ``None`` when it is empty.

    Raises
    ------
    ValueError
        If an identifier is blank or a dot segment.
    AuthenticationError
        If the session is closed, or B3 refuses the token.
    RequestError
        If there is no answer or B3 refuses the call.

    Notes
    -----
    Not verified against B3's certification environment.

    References
    ----------
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.3.
    """
    return _send(
        session, str_method="DELETE", str_path=f"/v1.0/alertCfgtn/{_quote_code(alert_setting_id)}"
    )
