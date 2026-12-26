"""Risk profiles: limits shared by accounts, customers or traders.

References
----------
.. [1] B3. *Guide to LINE 5.0 API*, section 4.7.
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
def fetch_risk_profiles(
    session: LineSession, *, filters: Mapping[str, str] | None = None
) -> list[object]:
    """Fetch the risk profiles.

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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.7.
    """
    return _fetch_list(session, str_path="/v1.0/riskProfile", params=filters)


@type_checker
def register_risk_profiles(
    session: LineSession, *, body: Mapping[str, object] | Sequence[Mapping[str, object]]
) -> object:
    """Register risk profiles.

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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.7.
    """
    return _send(session, str_method="POST", str_path="/v1.0/riskProfile", body=body)


@type_checker
def fetch_risk_profile(session: LineSession, *, profile_id: str | int) -> dict[str, object]:
    """Fetch one risk profile.

    Parameters
    ----------
    session : LineSession
        An open session.
    profile_id : str or int
        Risk profile (``prflId``).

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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.7.
    """
    return _fetch_object(session, str_path=f"/v1.0/riskProfile/{_quote_code(profile_id)}")


@type_checker
def register_risk_profile(
    session: LineSession,
    *,
    profile_id: str | int,
    body: Mapping[str, object] | Sequence[Mapping[str, object]],
) -> object:
    """Register the information of one risk profile.

    Parameters
    ----------
    session : LineSession
        An open session.
    profile_id : str or int
        Risk profile (``prflId``).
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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.7.
    """
    return _send(
        session,
        str_method="POST",
        str_path=f"/v1.0/riskProfile/{_quote_code(profile_id)}",
        body=body,
    )


@type_checker
def delete_risk_profile(session: LineSession, *, profile_id: str | int) -> object:
    """Delete one risk profile.

    Parameters
    ----------
    session : LineSession
        An open session.
    profile_id : str or int
        Risk profile (``prflId``).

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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.7.
    """
    return _send(
        session, str_method="DELETE", str_path=f"/v1.0/riskProfile/{_quote_code(profile_id)}"
    )


@type_checker
def fetch_risk_profile_entities(session: LineSession, *, profile_id: str | int) -> list[object]:
    """Fetch the entities that have a risk profile.

    Parameters
    ----------
    session : LineSession
        An open session.
    profile_id : str or int
        Risk profile (``prflId``).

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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.7.
    """
    return _fetch_list(session, str_path=f"/v1.0/riskProfile/{_quote_code(profile_id)}/enty")


@type_checker
def register_risk_profile_entity(
    session: LineSession,
    *,
    profile_id: str | int,
    body: Mapping[str, object] | Sequence[Mapping[str, object]],
) -> object:
    """Give a risk profile to an entity.

    Parameters
    ----------
    session : LineSession
        An open session.
    profile_id : str or int
        Risk profile (``prflId``).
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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.7.
    """
    return _send(
        session,
        str_method="POST",
        str_path=f"/v1.0/riskProfile/{_quote_code(profile_id)}/enty",
        body=body,
    )


@type_checker
def fetch_risk_profile_limits(session: LineSession, *, profile_id: str | int) -> list[object]:
    """Fetch the limits of a risk profile.

    Parameters
    ----------
    session : LineSession
        An open session.
    profile_id : str or int
        Risk profile (``prflId``).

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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.7.
    """
    return _fetch_list(session, str_path=f"/v1.0/riskProfile/{_quote_code(profile_id)}/lmt")


@type_checker
def register_risk_profile_limits(
    session: LineSession,
    *,
    profile_id: str | int,
    body: Mapping[str, object] | Sequence[Mapping[str, object]],
) -> object:
    """Register the limits of a risk profile.

    Parameters
    ----------
    session : LineSession
        An open session.
    profile_id : str or int
        Risk profile (``prflId``).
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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.7.
    """
    return _send(
        session,
        str_method="POST",
        str_path=f"/v1.0/riskProfile/{_quote_code(profile_id)}/lmt",
        body=body,
    )


@type_checker
def delete_risk_profile_limits(session: LineSession, *, profile_id: str | int) -> object:
    """Delete the limits of a risk profile.

    Parameters
    ----------
    session : LineSession
        An open session.
    profile_id : str or int
        Risk profile (``prflId``).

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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.7.
    """
    return _send(
        session, str_method="DELETE", str_path=f"/v1.0/riskProfile/{_quote_code(profile_id)}/lmt"
    )


@type_checker
def fetch_risk_profile_markets(session: LineSession, *, profile_id: str | int) -> list[object]:
    """Fetch the authorized markets of a risk profile.

    Parameters
    ----------
    session : LineSession
        An open session.
    profile_id : str or int
        Risk profile (``prflId``).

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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.7.
    """
    return _fetch_list(session, str_path=f"/v1.0/riskProfile/{_quote_code(profile_id)}/lmt/mktas")


@type_checker
def register_risk_profile_markets(
    session: LineSession,
    *,
    profile_id: str | int,
    body: Mapping[str, object] | Sequence[Mapping[str, object]],
) -> object:
    """Register the authorized markets of a risk profile.

    Parameters
    ----------
    session : LineSession
        An open session.
    profile_id : str or int
        Risk profile (``prflId``).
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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.7.
    """
    return _send(
        session,
        str_method="POST",
        str_path=f"/v1.0/riskProfile/{_quote_code(profile_id)}/lmt/mktas",
        body=body,
    )


@type_checker
def delete_risk_profile_markets(session: LineSession, *, profile_id: str | int) -> object:
    """Delete the authorized markets of a risk profile.

    Parameters
    ----------
    session : LineSession
        An open session.
    profile_id : str or int
        Risk profile (``prflId``).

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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.7.
    """
    return _send(
        session,
        str_method="DELETE",
        str_path=f"/v1.0/riskProfile/{_quote_code(profile_id)}/lmt/mktas",
    )


@type_checker
def fetch_risk_profile_spxi(session: LineSession, *, profile_id: str | int) -> list[object]:
    """Fetch the SPCI and SPVI instrument limits of a risk profile.

    Parameters
    ----------
    session : LineSession
        An open session.
    profile_id : str or int
        Risk profile (``prflId``).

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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.7.
    """
    return _fetch_list(session, str_path=f"/v1.0/riskProfile/{_quote_code(profile_id)}/lmt/spxis")


@type_checker
def register_risk_profile_spxi(
    session: LineSession,
    *,
    profile_id: str | int,
    body: Mapping[str, object] | Sequence[Mapping[str, object]],
) -> object:
    """Register the SPCI and SPVI instrument limits of a risk profile.

    Parameters
    ----------
    session : LineSession
        An open session.
    profile_id : str or int
        Risk profile (``prflId``).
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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.7.
    """
    return _send(
        session,
        str_method="POST",
        str_path=f"/v1.0/riskProfile/{_quote_code(profile_id)}/lmt/spxis",
        body=body,
    )


@type_checker
def delete_risk_profile_spxi(
    session: LineSession,
    *,
    profile_id: str | int,
    body: Mapping[str, object] | Sequence[Mapping[str, object]],
) -> object:
    """Delete the SPCI and SPVI instrument limits of a risk profile.

    Parameters
    ----------
    session : LineSession
        An open session.
    profile_id : str or int
        Risk profile (``prflId``).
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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.7.
    """
    return _send(
        session,
        str_method="DELETE",
        str_path=f"/v1.0/riskProfile/{_quote_code(profile_id)}/lmt/spxis",
        body=body,
    )


@type_checker
def fetch_risk_profile_forward_balance(
    session: LineSession, *, profile_id: str | int
) -> list[object]:
    """Fetch the balance of forwards in the limits of a risk profile.

    Parameters
    ----------
    session : LineSession
        An open session.
    profile_id : str or int
        Risk profile (``prflId``).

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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.7.
    """
    return _fetch_list(session, str_path=f"/v1.0/riskProfile/{_quote_code(profile_id)}/lmt/stds")


@type_checker
def register_risk_profile_forward_balance(
    session: LineSession,
    *,
    profile_id: str | int,
    body: Mapping[str, object] | Sequence[Mapping[str, object]],
) -> object:
    """Register the balance of forwards in the limits of a risk profile.

    Parameters
    ----------
    session : LineSession
        An open session.
    profile_id : str or int
        Risk profile (``prflId``).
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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.7.
    """
    return _send(
        session,
        str_method="POST",
        str_path=f"/v1.0/riskProfile/{_quote_code(profile_id)}/lmt/stds",
        body=body,
    )


@type_checker
def delete_risk_profile_forward_balance(session: LineSession, *, profile_id: str | int) -> object:
    """Delete the balance of forwards in the limits of a risk profile.

    Parameters
    ----------
    session : LineSession
        An open session.
    profile_id : str or int
        Risk profile (``prflId``).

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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.7.
    """
    return _send(
        session,
        str_method="DELETE",
        str_path=f"/v1.0/riskProfile/{_quote_code(profile_id)}/lmt/stds",
    )


@type_checker
def fetch_risk_profile_tmox(session: LineSession, *, profile_id: str | int) -> list[object]:
    """Fetch the TMOC and TMOV limits of a risk profile.

    Parameters
    ----------
    session : LineSession
        An open session.
    profile_id : str or int
        Risk profile (``prflId``).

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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.7. The endpoint is not listed there: it
       comes from the ``stpstone`` client of LINE 5.0.
    """
    return _fetch_list(session, str_path=f"/v1.0/riskProfile/{_quote_code(profile_id)}/lmt/tmox")


@type_checker
def register_risk_profile_tmox(
    session: LineSession,
    *,
    profile_id: str | int,
    body: Mapping[str, object] | Sequence[Mapping[str, object]],
) -> object:
    """Register the TMOC and TMOV limits of a risk profile.

    Parameters
    ----------
    session : LineSession
        An open session.
    profile_id : str or int
        Risk profile (``prflId``).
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
    .. [1] B3. *Guide to LINE 5.0 API*, section 4.7. The endpoint is not listed there: it
       comes from the ``stpstone`` client of LINE 5.0.
    """
    return _send(
        session,
        str_method="POST",
        str_path=f"/v1.0/riskProfile/{_quote_code(profile_id)}/lmt/tmox",
        body=body,
    )
