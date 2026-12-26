"""Accounts: settings, limits, authorized markets, SPXI instruments and forwards.

References
----------
.. [1] B3. *Guide to LINE 5.0 API*, section 4.4.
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
def fetch_accounts(
    session: LineSession, *, filters: Mapping[str, str] | None = None
) -> list[object]:
    """Fetch the accounts.

    Parameters
    ----------
    session : LineSession
        An open session.
    filters : Mapping[str, str] or None, optional
        Query string; the ``stpstone`` client filters by ``participantCode`` and ``pnpCode``,
        ``accountCode`` or ``documentId``.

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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.4.
    """
    return _fetch_list(session, str_path="/v1.0/account", params=filters)


@type_checker
def fetch_account(session: LineSession, *, account_code: str | int) -> dict[str, object]:
    """Fetch one account.

    Parameters
    ----------
    session : LineSession
        An open session.
    account_code : str or int
        Account, as B3 identifies it.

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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.4.
    """
    return _fetch_object(session, str_path=f"/v1.0/account/{_quote_code(account_code)}")


@type_checker
def register_account(
    session: LineSession,
    *,
    account_code: str | int,
    body: Mapping[str, object] | Sequence[Mapping[str, object]],
) -> object:
    """Register the data of one account.

    Parameters
    ----------
    session : LineSession
        An open session.
    account_code : str or int
        Account, as B3 identifies it.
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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.4.
    """
    return _send(
        session,
        str_method="POST",
        str_path=f"/v1.0/account/{_quote_code(account_code)}",
        body=body,
    )


@type_checker
def fetch_account_limits(session: LineSession, *, account_code: str | int) -> list[object]:
    """Fetch the limits of an account.

    Parameters
    ----------
    session : LineSession
        An open session.
    account_code : str or int
        Account, as B3 identifies it.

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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.4.
    """
    return _fetch_list(session, str_path=f"/v1.0/account/{_quote_code(account_code)}/lmt")


@type_checker
def register_account_limits(
    session: LineSession,
    *,
    account_code: str | int,
    body: Mapping[str, object] | Sequence[Mapping[str, object]],
) -> object:
    """Register the limits of an account.

    Parameters
    ----------
    session : LineSession
        An open session.
    account_code : str or int
        Account, as B3 identifies it.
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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.4.
    """
    return _send(
        session,
        str_method="POST",
        str_path=f"/v1.0/account/{_quote_code(account_code)}/lmt",
        body=body,
    )


@type_checker
def delete_account_limits(session: LineSession, *, account_code: str | int) -> object:
    """Delete the limits of an account.

    Parameters
    ----------
    session : LineSession
        An open session.
    account_code : str or int
        Account, as B3 identifies it.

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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.4.
    """
    return _send(
        session, str_method="DELETE", str_path=f"/v1.0/account/{_quote_code(account_code)}/lmt"
    )


@type_checker
def fetch_account_markets(session: LineSession, *, account_code: str | int) -> list[object]:
    """Fetch the authorized markets of an account.

    Parameters
    ----------
    session : LineSession
        An open session.
    account_code : str or int
        Account, as B3 identifies it.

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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.4.
    """
    return _fetch_list(session, str_path=f"/v1.0/account/{_quote_code(account_code)}/lmt/mkta")


@type_checker
def register_account_markets(
    session: LineSession,
    *,
    account_code: str | int,
    body: Mapping[str, object] | Sequence[Mapping[str, object]],
) -> object:
    """Register the authorized markets of an account.

    Parameters
    ----------
    session : LineSession
        An open session.
    account_code : str or int
        Account, as B3 identifies it.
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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.4.
    """
    return _send(
        session,
        str_method="POST",
        str_path=f"/v1.0/account/{_quote_code(account_code)}/lmt/mkta",
        body=body,
    )


@type_checker
def delete_account_markets(session: LineSession, *, account_code: str | int) -> object:
    """Delete the authorized markets of an account.

    Parameters
    ----------
    session : LineSession
        An open session.
    account_code : str or int
        Account, as B3 identifies it.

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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.4.
    """
    return _send(
        session,
        str_method="DELETE",
        str_path=f"/v1.0/account/{_quote_code(account_code)}/lmt/mkta",
    )


@type_checker
def fetch_account_spxi(session: LineSession, *, account_code: str | int) -> list[object]:
    """Fetch the SPCI and SPVI instrument limits of an account.

    Parameters
    ----------
    session : LineSession
        An open session.
    account_code : str or int
        Account, as B3 identifies it.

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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.4.
    """
    return _fetch_list(session, str_path=f"/v1.0/account/{_quote_code(account_code)}/lmt/spxi")


@type_checker
def register_account_spxi(
    session: LineSession,
    *,
    account_code: str | int,
    body: Mapping[str, object] | Sequence[Mapping[str, object]],
) -> object:
    """Register the SPCI and SPVI instrument limits of an account.

    Parameters
    ----------
    session : LineSession
        An open session.
    account_code : str or int
        Account, as B3 identifies it.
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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.4.
    """
    return _send(
        session,
        str_method="POST",
        str_path=f"/v1.0/account/{_quote_code(account_code)}/lmt/spxi",
        body=body,
    )


@type_checker
def delete_account_spxi(
    session: LineSession,
    *,
    account_code: str | int,
    body: Mapping[str, object] | Sequence[Mapping[str, object]],
) -> object:
    """Delete the SPCI and SPVI instrument limits of an account.

    Parameters
    ----------
    session : LineSession
        An open session.
    account_code : str or int
        Account, as B3 identifies it.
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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.4.
    """
    return _send(
        session,
        str_method="DELETE",
        str_path=f"/v1.0/account/{_quote_code(account_code)}/lmt/spxi",
        body=body,
    )


@type_checker
def fetch_account_forward_balance(
    session: LineSession, *, account_code: str | int
) -> list[object]:
    """Fetch the balance of forwards in the limits of an account.

    Parameters
    ----------
    session : LineSession
        An open session.
    account_code : str or int
        Account, as B3 identifies it.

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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.4.
    """
    return _fetch_list(session, str_path=f"/v1.0/account/{_quote_code(account_code)}/lmt/std")


@type_checker
def register_account_forward_balance(
    session: LineSession,
    *,
    account_code: str | int,
    body: Mapping[str, object] | Sequence[Mapping[str, object]],
) -> object:
    """Register the balance of forwards in the limits of an account.

    Parameters
    ----------
    session : LineSession
        An open session.
    account_code : str or int
        Account, as B3 identifies it.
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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.4.
    """
    return _send(
        session,
        str_method="POST",
        str_path=f"/v1.0/account/{_quote_code(account_code)}/lmt/std",
        body=body,
    )


@type_checker
def delete_account_forward_balance(session: LineSession, *, account_code: str | int) -> object:
    """Delete the balance of forwards in the limits of an account.

    Parameters
    ----------
    session : LineSession
        An open session.
    account_code : str or int
        Account, as B3 identifies it.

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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.4.
    """
    return _send(
        session, str_method="DELETE", str_path=f"/v1.0/account/{_quote_code(account_code)}/lmt/std"
    )


@type_checker
def delete_account_metric_limit(
    session: LineSession, *, account_code: str | int, metric: str | int
) -> object:
    """Delete the limit of one metric of an account.

    Parameters
    ----------
    session : LineSession
        An open session.
    account_code : str or int
        Account, as B3 identifies it.
    metric : str or int
        Metric to remove.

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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.4. The endpoint is not listed there: it is the
       one the ``stpstone`` client calls, in version 2.0 of the API.
    """
    str_code = _quote_code(account_code)
    _quote_code(metric)
    return _send(
        session,
        str_method="DELETE",
        str_path=f"/v2.0/account/{str_code}/lmt",
        params={"accId": str(account_code), "metric": str(metric)},
    )
