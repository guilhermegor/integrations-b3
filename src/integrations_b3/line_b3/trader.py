"""Traders (operations professional participants): registration and limits.

References
----------
.. [1] B3. *Guide to LINE 5.0 API*, section 4.5.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence

from integrations_b3._internal.utils.typing import type_checker
from integrations_b3.line_b3._transport import (
    LineSession,
    _fetch_list,
    _fetch_object,
    _quote_code,
    _send,
)


@type_checker
def fetch_traders(
    session: LineSession, *, filters: Mapping[str, str] | None = None
) -> list[object]:
    """Fetch the traders.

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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.5.
    """
    return _fetch_list(session, str_path="/v1.0/operationsProfessionalParticipant", params=filters)


@type_checker
def fetch_trader_codes(
    session: LineSession, *, filters: Mapping[str, str] | None = None
) -> list[object]:
    """Fetch the trader codes.

    Parameters
    ----------
    session : LineSession
        An open session.
    filters : Mapping[str, str] or None, optional
        Query string; the ``stpstone`` client filters by ``participantCode`` and ``pnpCode``.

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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.5. The endpoint is not listed there: it
       comes from the ``stpstone`` client of LINE 5.0.
    """
    return _fetch_list(
        session, str_path="/v1.0/operationsProfessionalParticipant/code", params=filters
    )


@type_checker
def fetch_trader(session: LineSession, *, trader_id: str | int) -> dict[str, object]:
    """Fetch one trader.

    Parameters
    ----------
    session : LineSession
        An open session.
    trader_id : str or int
        Trader (``oprnsPrfalPtcptId``).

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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.5.
    """
    return _fetch_object(
        session, str_path=f"/v1.0/operationsProfessionalParticipant/{_quote_code(trader_id)}"
    )


@type_checker
def register_trader(
    session: LineSession,
    *,
    trader_id: str | int,
    body: Mapping[str, object] | Sequence[Mapping[str, object]],
) -> object:
    """Register the data of one trader.

    Parameters
    ----------
    session : LineSession
        An open session.
    trader_id : str or int
        Trader (``oprnsPrfalPtcptId``).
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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.5.
    """
    return _send(
        session,
        str_method="POST",
        str_path=f"/v1.0/operationsProfessionalParticipant/{_quote_code(trader_id)}",
        body=body,
    )


@type_checker
def fetch_trader_limits(session: LineSession, *, trader_id: str | int) -> list[object]:
    """Fetch the limits of a trader.

    Parameters
    ----------
    session : LineSession
        An open session.
    trader_id : str or int
        Trader (``oprnsPrfalPtcptId``).

    Returns
    -------
    list[object]
        The answer as B3 sends it.

    Raises
    ------
    ValueError
        If an identifier is blank or a dot segment.
    AuthenticationError
        If the session is closed, or B3 refuses the token.
    RequestError
        If there is no answer, B3 refuses the call or the answer is not a list.

    References
    ----------
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.5.
    """
    return _fetch_list(
        session, str_path=f"/v1.0/operationsProfessionalParticipant/{_quote_code(trader_id)}/lmt"
    )


@type_checker
def register_trader_limits(
    session: LineSession,
    *,
    trader_id: str | int,
    body: Mapping[str, object] | Sequence[Mapping[str, object]],
) -> object:
    """Register the limits of a trader.

    Parameters
    ----------
    session : LineSession
        An open session.
    trader_id : str or int
        Trader (``oprnsPrfalPtcptId``).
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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.5.
    """
    return _send(
        session,
        str_method="POST",
        str_path=f"/v1.0/operationsProfessionalParticipant/{_quote_code(trader_id)}/lmt",
        body=body,
    )


@type_checker
def delete_trader_limits(session: LineSession, *, trader_id: str | int) -> object:
    """Delete the limits of a trader.

    Parameters
    ----------
    session : LineSession
        An open session.
    trader_id : str or int
        Trader (``oprnsPrfalPtcptId``).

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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.5.
    """
    return _send(
        session,
        str_method="DELETE",
        str_path=f"/v1.0/operationsProfessionalParticipant/{_quote_code(trader_id)}/lmt",
    )


@type_checker
def fetch_trader_markets(session: LineSession, *, trader_id: str | int) -> list[object]:
    """Fetch the authorized markets of a trader.

    Parameters
    ----------
    session : LineSession
        An open session.
    trader_id : str or int
        Trader (``oprnsPrfalPtcptId``).

    Returns
    -------
    list[object]
        The answer as B3 sends it.

    Raises
    ------
    ValueError
        If an identifier is blank or a dot segment.
    AuthenticationError
        If the session is closed, or B3 refuses the token.
    RequestError
        If there is no answer, B3 refuses the call or the answer is not a list.

    References
    ----------
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.5.
    """
    return _fetch_list(
        session,
        str_path=f"/v1.0/operationsProfessionalParticipant/{_quote_code(trader_id)}/lmt/mkta",
    )


@type_checker
def register_trader_markets(
    session: LineSession,
    *,
    trader_id: str | int,
    body: Mapping[str, object] | Sequence[Mapping[str, object]],
) -> object:
    """Register the authorized markets of a trader.

    Parameters
    ----------
    session : LineSession
        An open session.
    trader_id : str or int
        Trader (``oprnsPrfalPtcptId``).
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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.5.
    """
    return _send(
        session,
        str_method="POST",
        str_path=f"/v1.0/operationsProfessionalParticipant/{_quote_code(trader_id)}/lmt/mkta",
        body=body,
    )


@type_checker
def delete_trader_markets(session: LineSession, *, trader_id: str | int) -> object:
    """Delete the authorized markets of a trader.

    Parameters
    ----------
    session : LineSession
        An open session.
    trader_id : str or int
        Trader (``oprnsPrfalPtcptId``).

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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.5.
    """
    return _send(
        session,
        str_method="DELETE",
        str_path=f"/v1.0/operationsProfessionalParticipant/{_quote_code(trader_id)}/lmt/mkta",
    )


@type_checker
def fetch_trader_spxi(session: LineSession, *, trader_id: str | int) -> list[object]:
    """Fetch the SPCI and SPVI instrument limits of a trader.

    Parameters
    ----------
    session : LineSession
        An open session.
    trader_id : str or int
        Trader (``oprnsPrfalPtcptId``).

    Returns
    -------
    list[object]
        The answer as B3 sends it.

    Raises
    ------
    ValueError
        If an identifier is blank or a dot segment.
    AuthenticationError
        If the session is closed, or B3 refuses the token.
    RequestError
        If there is no answer, B3 refuses the call or the answer is not a list.

    References
    ----------
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.5.
    """
    return _fetch_list(
        session,
        str_path=f"/v1.0/operationsProfessionalParticipant/{_quote_code(trader_id)}/lmt/spxi",
    )


@type_checker
def register_trader_spxi(
    session: LineSession,
    *,
    trader_id: str | int,
    body: Mapping[str, object] | Sequence[Mapping[str, object]],
) -> object:
    """Register the SPCI and SPVI instrument limits of a trader.

    Parameters
    ----------
    session : LineSession
        An open session.
    trader_id : str or int
        Trader (``oprnsPrfalPtcptId``).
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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.5.
    """
    return _send(
        session,
        str_method="POST",
        str_path=f"/v1.0/operationsProfessionalParticipant/{_quote_code(trader_id)}/lmt/spxi",
        body=body,
    )


@type_checker
def delete_trader_spxi(
    session: LineSession,
    *,
    trader_id: str | int,
    body: Mapping[str, object] | Sequence[Mapping[str, object]],
) -> object:
    """Delete the SPCI and SPVI instrument limits of a trader.

    Parameters
    ----------
    session : LineSession
        An open session.
    trader_id : str or int
        Trader (``oprnsPrfalPtcptId``).
    body : Mapping[str, object] or Sequence[Mapping[str, object]]
        The instruments to remove, as the ``stpstone`` client sends them.

    Returns
    -------
    object
        B3's answer, ``None`` when it is empty.

    Raises
    ------
    ValueError
        If an identifier is blank or a dot segment, or the body is empty.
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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.5.
    """
    return _send(
        session,
        str_method="DELETE",
        str_path=f"/v1.0/operationsProfessionalParticipant/{_quote_code(trader_id)}/lmt/spxi",
        body=body,
    )


@type_checker
def fetch_trader_forward_balance(session: LineSession, *, trader_id: str | int) -> list[object]:
    """Fetch the balance of forwards in the limits of a trader.

    Parameters
    ----------
    session : LineSession
        An open session.
    trader_id : str or int
        Trader (``oprnsPrfalPtcptId``).

    Returns
    -------
    list[object]
        The answer as B3 sends it.

    Raises
    ------
    ValueError
        If an identifier is blank or a dot segment.
    AuthenticationError
        If the session is closed, or B3 refuses the token.
    RequestError
        If there is no answer, B3 refuses the call or the answer is not a list.

    References
    ----------
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.5.
    """
    return _fetch_list(
        session,
        str_path=f"/v1.0/operationsProfessionalParticipant/{_quote_code(trader_id)}/lmt/std",
    )


@type_checker
def register_trader_forward_balance(
    session: LineSession,
    *,
    trader_id: str | int,
    body: Mapping[str, object] | Sequence[Mapping[str, object]],
) -> object:
    """Register the balance of forwards in the limits of a trader.

    Parameters
    ----------
    session : LineSession
        An open session.
    trader_id : str or int
        Trader (``oprnsPrfalPtcptId``).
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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.5.
    """
    return _send(
        session,
        str_method="POST",
        str_path=f"/v1.0/operationsProfessionalParticipant/{_quote_code(trader_id)}/lmt/std",
        body=body,
    )


@type_checker
def delete_trader_forward_balance(session: LineSession, *, trader_id: str | int) -> object:
    """Delete the balance of forwards in the limits of a trader.

    Parameters
    ----------
    session : LineSession
        An open session.
    trader_id : str or int
        Trader (``oprnsPrfalPtcptId``).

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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.5.
    """
    return _send(
        session,
        str_method="DELETE",
        str_path=f"/v1.0/operationsProfessionalParticipant/{_quote_code(trader_id)}/lmt/std",
    )
