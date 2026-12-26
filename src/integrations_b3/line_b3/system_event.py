"""Report of system events.

References
----------
.. [1] B3. *Guide to LINE 5.0 API*, section 4.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence

from integrations_b3._internal.utils.typing import type_checker
from integrations_b3.line_b3._transport import LineSession, _fetch_list


@type_checker
def fetch_system_events(
    session: LineSession, *, body: Mapping[str, object] | Sequence[Mapping[str, object]]
) -> list[object]:
    """Fetch the report of system events.

    Parameters
    ----------
    session : LineSession
        An open session.
    body : Mapping[str, object] or Sequence[Mapping[str, object]]
        The ``stpstone`` client sends ``participantCode``, ``categoryType``, ``entityType``,
        ``startDate`` and ``endDate`` (``DD/MM/YYYY``), ``startTime``, ``endTime`` and filters
        set to ``"null"``.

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

    References
    ----------
    .. [1] B3. *Guide to LINE 5.0 API*, section 4. The endpoint is not listed there: it
       comes from the ``stpstone`` client of LINE 5.0.
    """
    return _fetch_list(session, str_path="/v1.0/systemEvent", str_method="POST", body=body)
