"""Positions: history, current and ranking.

References
----------
.. [1] B3. *Guide to LINE 5.0 API*, section 4.8.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence

from integrations_b3._internal.utils.typing import type_checker
from integrations_b3.line_b3._transport import LineSession, _fetch_list


@type_checker
def fetch_position_history(
    session: LineSession, *, body: Mapping[str, object] | Sequence[Mapping[str, object]]
) -> list[object]:
    """Fetch the history of the participant's positions.

    Parameters
    ----------
    session : LineSession
        An open session.
    body : Mapping[str, object] or Sequence[Mapping[str, object]]
        The ``stpstone`` client sends ``ownerBrokerCode``, ``ownerCategoryType``, ``entityType``,
        ``partPerspecType``, ``metricTypes``, ``traderCode``, ``registryDateStart``,
        ``registryDateEnd`` (``YYYY-MM-DD``) and ``angularItensPerPage``.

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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.8.
    """
    return _fetch_list(session, str_path="/v1.0/position/hstry", str_method="POST", body=body)


@type_checker
def fetch_current_positions(
    session: LineSession, *, filters: Mapping[str, str] | None = None
) -> list[object]:
    """Fetch the current positions.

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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.8.
    """
    return _fetch_list(session, str_path="/v1.0/position/cur", params=filters)


@type_checker
def fetch_position_rank(
    session: LineSession, *, body: Mapping[str, object] | Sequence[Mapping[str, object]]
) -> list[object]:
    """Fetch the ranking of positions.

    Parameters
    ----------
    session : LineSession
        An open session.
    body : Mapping[str, object] or Sequence[Mapping[str, object]]
        JSON body; the guide does not describe it.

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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.8.
    """
    return _fetch_list(session, str_path="/v1.0/position/rank", str_method="POST", body=body)
