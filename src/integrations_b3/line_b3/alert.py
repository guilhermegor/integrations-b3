"""System alerts.

References
----------
.. [1] B3. *Guide to LINE 5.0 API*, section 4.1.
"""

from __future__ import annotations

from integrations_b3._internal.utils.typing import type_checker
from integrations_b3.line_b3._transport import LineSession, _fetch_list


@type_checker
def fetch_last_alerts(session: LineSession) -> list[object]:
    """Fetch the latest alerts, filtered by ``filterRead=true``.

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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.1. The endpoint is not listed there: it
       comes from the ``stpstone`` client of LINE 5.0.
    """
    return _fetch_list(session, str_path="/v1.0/alert/lastalerts", params={"filterRead": "true"})
