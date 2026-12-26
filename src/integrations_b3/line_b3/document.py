"""Customers by document: trading model, limits, markets, SPXI instruments and forwards.

References
----------
.. [1] B3. *Guide to LINE 5.0 API*, section 4.2.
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
def fetch_documents(
    session: LineSession, *, filters: Mapping[str, str] | None = None
) -> list[object]:
    """Fetch customer documents, for example to find the identifier of one.

    Parameters
    ----------
    session : LineSession
        An open session.
    filters : Mapping[str, str] or None, optional
        Query string; the ``stpstone`` client filters by ``participantCode`` and ``pnpCode`` and
        ``documentCode``.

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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.2. The endpoint is not listed there: it
       comes from the ``stpstone`` client of LINE 5.0.
    """
    return _fetch_list(session, str_path="/v1.0/document", params=filters)


@type_checker
def fetch_document(session: LineSession, *, document_id: str | int) -> dict[str, object]:
    """Fetch the data of one customer.

    Parameters
    ----------
    session : LineSession
        An open session.
    document_id : str or int
        Customer document, as B3 identifies it.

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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.2.
    """
    return _fetch_object(session, str_path=f"/v1.0/document/{_quote_code(document_id)}")


@type_checker
def update_document(
    session: LineSession,
    *,
    document_id: str | int,
    body: Mapping[str, object] | Sequence[Mapping[str, object]],
) -> object:
    """Update the trading model of a customer.

    Parameters
    ----------
    session : LineSession
        An open session.
    document_id : str or int
        Customer document, as B3 identifies it.
    body : Mapping[str, object] or Sequence[Mapping[str, object]]
        The ``stpstone`` client sends ``id`` with ``profileFull`` and ``rmktEvaluation`` to
        change the profile, or with ``isProtected``.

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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.2.
    """
    return _send(
        session,
        str_method="POST",
        str_path=f"/v1.0/document/{_quote_code(document_id)}",
        body=body,
    )


@type_checker
def fetch_document_limits(session: LineSession, *, document_id: str | int) -> list[object]:
    """Fetch the limits of a customer.

    Parameters
    ----------
    session : LineSession
        An open session.
    document_id : str or int
        Customer document, as B3 identifies it.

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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.2.
    """
    return _fetch_list(session, str_path=f"/v1.0/document/{_quote_code(document_id)}/lmt")


@type_checker
def register_document_limits(
    session: LineSession,
    *,
    document_id: str | int,
    body: Mapping[str, object] | Sequence[Mapping[str, object]],
) -> object:
    """Register the limits of a customer.

    Parameters
    ----------
    session : LineSession
        An open session.
    document_id : str or int
        Customer document, as B3 identifies it.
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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.2.
    """
    return _send(
        session,
        str_method="POST",
        str_path=f"/v1.0/document/{_quote_code(document_id)}/lmt",
        body=body,
    )


@type_checker
def delete_document_limits(session: LineSession, *, document_id: str | int) -> object:
    """Delete the limits of a customer.

    Parameters
    ----------
    session : LineSession
        An open session.
    document_id : str or int
        Customer document, as B3 identifies it.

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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.2.
    """
    return _send(
        session, str_method="DELETE", str_path=f"/v1.0/document/{_quote_code(document_id)}/lmt"
    )


@type_checker
def fetch_document_markets(session: LineSession, *, document_id: str | int) -> list[object]:
    """Fetch the authorized markets of a customer.

    Parameters
    ----------
    session : LineSession
        An open session.
    document_id : str or int
        Customer document, as B3 identifies it.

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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.2.
    """
    return _fetch_list(session, str_path=f"/v1.0/document/{_quote_code(document_id)}/lmt/mkta")


@type_checker
def register_document_markets(
    session: LineSession,
    *,
    document_id: str | int,
    body: Mapping[str, object] | Sequence[Mapping[str, object]],
) -> object:
    """Register the authorized markets of a customer.

    Parameters
    ----------
    session : LineSession
        An open session.
    document_id : str or int
        Customer document, as B3 identifies it.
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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.2.
    """
    return _send(
        session,
        str_method="POST",
        str_path=f"/v1.0/document/{_quote_code(document_id)}/lmt/mkta",
        body=body,
    )


@type_checker
def delete_document_markets(session: LineSession, *, document_id: str | int) -> object:
    """Delete the authorized markets of a customer.

    Parameters
    ----------
    session : LineSession
        An open session.
    document_id : str or int
        Customer document, as B3 identifies it.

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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.2.
    """
    return _send(
        session,
        str_method="DELETE",
        str_path=f"/v1.0/document/{_quote_code(document_id)}/lmt/mkta",
    )


@type_checker
def fetch_document_spxi(session: LineSession, *, document_id: str | int) -> list[object]:
    """Fetch the SPCI and SPVI instrument limits of a customer.

    Parameters
    ----------
    session : LineSession
        An open session.
    document_id : str or int
        Customer document, as B3 identifies it.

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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.2.
    """
    return _fetch_list(session, str_path=f"/v1.0/document/{_quote_code(document_id)}/lmt/spxi")


@type_checker
def register_document_spxi(
    session: LineSession,
    *,
    document_id: str | int,
    body: Mapping[str, object] | Sequence[Mapping[str, object]],
) -> object:
    """Register the SPCI and SPVI instrument limits of a customer.

    Parameters
    ----------
    session : LineSession
        An open session.
    document_id : str or int
        Customer document, as B3 identifies it.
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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.2.
    """
    return _send(
        session,
        str_method="POST",
        str_path=f"/v1.0/document/{_quote_code(document_id)}/lmt/spxi",
        body=body,
    )


@type_checker
def delete_document_spxi(
    session: LineSession,
    *,
    document_id: str | int,
    body: Mapping[str, object] | Sequence[Mapping[str, object]],
) -> object:
    """Delete the SPCI and SPVI instrument limits of a customer.

    Parameters
    ----------
    session : LineSession
        An open session.
    document_id : str or int
        Customer document, as B3 identifies it.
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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.2.
    """
    return _send(
        session,
        str_method="DELETE",
        str_path=f"/v1.0/document/{_quote_code(document_id)}/lmt/spxi",
        body=body,
    )


@type_checker
def fetch_document_forward_balance(
    session: LineSession, *, document_id: str | int
) -> list[object]:
    """Fetch the balance of forwards in the limits of a customer.

    Parameters
    ----------
    session : LineSession
        An open session.
    document_id : str or int
        Customer document, as B3 identifies it.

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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.2.
    """
    return _fetch_list(session, str_path=f"/v1.0/document/{_quote_code(document_id)}/lmt/std")


@type_checker
def register_document_forward_balance(
    session: LineSession,
    *,
    document_id: str | int,
    body: Mapping[str, object] | Sequence[Mapping[str, object]],
) -> object:
    """Register the balance of forwards in the limits of a customer.

    Parameters
    ----------
    session : LineSession
        An open session.
    document_id : str or int
        Customer document, as B3 identifies it.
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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.2.
    """
    return _send(
        session,
        str_method="POST",
        str_path=f"/v1.0/document/{_quote_code(document_id)}/lmt/std",
        body=body,
    )


@type_checker
def delete_document_forward_balance(session: LineSession, *, document_id: str | int) -> object:
    """Delete the balance of forwards in the limits of a customer.

    Parameters
    ----------
    session : LineSession
        An open session.
    document_id : str or int
        Customer document, as B3 identifies it.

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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.2.
    """
    return _send(
        session, str_method="DELETE", str_path=f"/v1.0/document/{_quote_code(document_id)}/lmt/std"
    )


@type_checker
def set_document_blocked(
    session: LineSession, *, document_id: str | int, is_blocked: bool
) -> object:
    """Block or unblock a customer.

    Parameters
    ----------
    session : LineSession
        An open session.
    document_id : str or int
        Customer document, as B3 identifies it.
    is_blocked : bool
        ``True`` blocks, ``False`` unblocks.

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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.2. The body, ``id`` and ``isBlocked``, is the
       one of the ``stpstone`` client, which sends it in the query string instead.
    """
    return _send(
        session,
        str_method="POST",
        str_path=f"/v1.0/document/{_quote_code(document_id)}",
        body={"id": str(document_id), "isBlocked": is_blocked},
    )
