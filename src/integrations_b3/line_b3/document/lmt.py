"""The global limits (``lmt``).

References
----------
.. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.2.
   https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
.. [2] B3. *LiNe - Manual Conceitual*, 24/07/2026, section 5, p. 23.
   https://b3.com.br/data/files/28/14/BC/A8/D049F91094DCD8F9AC094EA8/LiNe%20-%20Manual%20Conceitual_3.12.pdf
"""

from __future__ import annotations

from integrations_b3._internal.utils.typing import type_checker
from integrations_b3.line_b3._bodies import (
    Lmt,
    _checked_body,
)
from integrations_b3.line_b3._transport import (
    LineSession,
    _fetch_any,
    _fetch_object,
    _quote_code,
    _send,
)


@type_checker
def fetch_lmt(session: LineSession, *, document_id: str | int) -> dict[str, object]:
    """Fetch the global limits of a customer.

    Parameters
    ----------
    session : LineSession
        An open session.
    document_id : str or int
        Internal id of the customer in LINE (``docId``), not the CPF or CNPJ;
        the answer of :func:`integrations_b3.line_b3.document.fetch_all` gives it.

    Returns
    -------
    dict[str, object]
        The answer as B3 sends it.

    Raises
    ------
    ValueError
        If an identifier is blank or a dot segment; nothing is sent.
    AuthenticationError
        If the session is closed, or B3 refuses the token.
    RequestError
        If there is no answer, B3 refuses the call or the answer is not a dict.

    References
    ----------
    .. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.2, p. 13.
       https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
    .. [2] B3. *LiNe - Manual Conceitual*, 24/07/2026, section 5, p. 23.
       https://b3.com.br/data/files/28/14/BC/A8/D049F91094DCD8F9AC094EA8/LiNe%20-%20Manual%20Conceitual_3.12.pdf
    """
    return _fetch_object(session, str_path=f"/v1.0/document/{_quote_code(document_id)}/lmt")


@type_checker
def register_lmt(session: LineSession, *, document_id: str | int, limits: Lmt) -> object:
    """Register global limits of a customer.

    Parameters
    ----------
    session : LineSession
        An open session.
    document_id : str or int
        Internal id of the customer in LINE (``docId``), not the CPF or CNPJ;
        the answer of :func:`integrations_b3.line_b3.document.fetch_all` gives it.
    limits : Lmt
        Only the fields to send, by B3's names.

    Returns
    -------
    object
        B3's answer, ``None`` when it is empty.

    Raises
    ------
    ValueError
        If an identifier is blank or a dot segment, or a limit has an unknown, missing or wrong
        field, or there is none; nothing is sent.
    AuthenticationError
        If the session is closed, or B3 refuses the token.
    RequestError
        If there is no answer or B3 refuses the call.

    Notes
    -----
    The guide's example shows every field as 0 and does not say what 0 or a field left out
    means.
    Not verified against B3's certification environment.

    References
    ----------
    .. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.2, p. 13.
       https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
    .. [2] B3. *LiNe - Manual Conceitual*, 24/07/2026, section 5, p. 23.
       https://b3.com.br/data/files/28/14/BC/A8/D049F91094DCD8F9AC094EA8/LiNe%20-%20Manual%20Conceitual_3.12.pdf
    """
    return _send(
        session,
        str_method="POST",
        str_path=f"/v1.0/document/{_quote_code(document_id)}/lmt",
        body=_checked_body(limits, cls_body=Lmt),
    )


@type_checker
def delete_lmt(session: LineSession, *, document_id: str | int) -> object:
    """Delete the limit data of a customer.

    Parameters
    ----------
    session : LineSession
        An open session.
    document_id : str or int
        Internal id of the customer in LINE (``docId``), not the CPF or CNPJ;
        the answer of :func:`integrations_b3.line_b3.document.fetch_all` gives it.

    Returns
    -------
    object
        B3's answer, ``None`` when it is empty.

    Raises
    ------
    ValueError
        If an identifier is blank or a dot segment; nothing is sent.
    AuthenticationError
        If the session is closed, or B3 refuses the token.
    RequestError
        If there is no answer or B3 refuses the call.

    Notes
    -----
    Not verified against B3's certification environment.

    References
    ----------
    .. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.2, p. 13.
       https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
    .. [2] B3. *LiNe - Manual Conceitual*, 24/07/2026, section 5, p. 23.
       https://b3.com.br/data/files/28/14/BC/A8/D049F91094DCD8F9AC094EA8/LiNe%20-%20Manual%20Conceitual_3.12.pdf
    """
    return _send(
        session, str_method="DELETE", str_path=f"/v1.0/document/{_quote_code(document_id)}/lmt"
    )


@type_checker
def register_lmt_v2(session: LineSession, *, document_id: str | int, limits: Lmt) -> object:
    """Register global limits of a customer, version 2.0.

    Parameters
    ----------
    session : LineSession
        An open session.
    document_id : str or int
        Internal id of the customer in LINE (``docId``), not the CPF or CNPJ;
        the answer of :func:`integrations_b3.line_b3.document.fetch_all` gives it.
    limits : Lmt
        Only the fields to send, by B3's names.

    Returns
    -------
    object
        B3's answer, ``None`` when it is empty.

    Raises
    ------
    ValueError
        If an identifier is blank or a dot segment, or a limit has an unknown, missing or wrong
        field, or there is none; nothing is sent.
    AuthenticationError
        If the session is closed, or B3 refuses the token.
    RequestError
        If there is no answer or B3 refuses the call.

    Notes
    -----
    The guide's example shows every field as 0 and does not say what 0 or a field left out
    means.
    Not verified against B3's certification environment.

    References
    ----------
    .. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.2, p. 14.
       https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
    .. [2] B3. *LiNe - Manual Conceitual*, 24/07/2026, section 5, p. 23.
       https://b3.com.br/data/files/28/14/BC/A8/D049F91094DCD8F9AC094EA8/LiNe%20-%20Manual%20Conceitual_3.12.pdf
    """
    return _send(
        session,
        str_method="POST",
        str_path=f"/v2.0/document/{_quote_code(document_id)}/lmt",
        body=_checked_body(limits, cls_body=Lmt),
    )


@type_checker
def delete_lmt_v2(session: LineSession, *, document_id: str | int) -> object:
    """Delete the global limits of a customer, version 2.0.

    Parameters
    ----------
    session : LineSession
        An open session.
    document_id : str or int
        Internal id of the customer in LINE (``docId``), not the CPF or CNPJ;
        the answer of :func:`integrations_b3.line_b3.document.fetch_all` gives it.

    Returns
    -------
    object
        B3's answer, ``None`` when it is empty.

    Raises
    ------
    ValueError
        If an identifier is blank or a dot segment; nothing is sent.
    AuthenticationError
        If the session is closed, or B3 refuses the token.
    RequestError
        If there is no answer or B3 refuses the call.

    Notes
    -----
    Not verified against B3's certification environment.

    References
    ----------
    .. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.2, p. 14.
       https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
    .. [2] B3. *LiNe - Manual Conceitual*, 24/07/2026, section 5, p. 23.
       https://b3.com.br/data/files/28/14/BC/A8/D049F91094DCD8F9AC094EA8/LiNe%20-%20Manual%20Conceitual_3.12.pdf
    """
    return _send(
        session, str_method="DELETE", str_path=f"/v2.0/document/{_quote_code(document_id)}/lmt"
    )


@type_checker
def fetch_lmt_cap_b3(
    session: LineSession, *, document_id: str | int
) -> list[object] | dict[str, object]:
    """Fetch the exchange's SFD, SDP, RMKT, RMKTN and SPVD limits of a customer.

    Parameters
    ----------
    session : LineSession
        An open session.
    document_id : str or int
        Internal id of the customer in LINE (``docId``), not the CPF or CNPJ;
        the answer of :func:`integrations_b3.line_b3.document.fetch_all` gives it.

    Returns
    -------
    list[object] or dict[str, object]
        The answer as B3 sends it.

    Raises
    ------
    ValueError
        If an identifier is blank or a dot segment; nothing is sent.
    AuthenticationError
        If the session is closed, or B3 refuses the token.
    RequestError
        If there is no answer, B3 refuses the call or the answer is not a list or a dict.

    References
    ----------
    .. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.2, p. 15.
       https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
    .. [2] B3. *LiNe - Manual Conceitual*, 24/07/2026, section 5, p. 23.
       https://b3.com.br/data/files/28/14/BC/A8/D049F91094DCD8F9AC094EA8/LiNe%20-%20Manual%20Conceitual_3.12.pdf
    """
    return _fetch_any(session, str_path=f"/v2.0/document/{_quote_code(document_id)}/lmt/capB3")
