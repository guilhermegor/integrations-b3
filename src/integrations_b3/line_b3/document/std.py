"""Balance of forward trades (``std``: STD).

References
----------
.. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.2.
   https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
.. [2] B3. *LiNe - Manual Conceitual*, 24/07/2026, section 5.1.6, p. 78.
   https://b3.com.br/data/files/28/14/BC/A8/D049F91094DCD8F9AC094EA8/LiNe%20-%20Manual%20Conceitual_3.12.pdf
"""

from __future__ import annotations

from collections.abc import Sequence

from integrations_b3._internal.utils.typing import type_checker
from integrations_b3.line_b3._bodies import (
    StdLmt,
    _checked_bodies,
)
from integrations_b3.line_b3._transport import (
    LineSession,
    _fetch_any,
    _fetch_list,
    _quote_code,
    _send,
)


@type_checker
def fetch_std(session: LineSession, *, document_id: str | int) -> list[object]:
    """Fetch the ``std`` limits of a customer.

    Parameters
    ----------
    session : LineSession
        An open session.
    document_id : str or int
        Internal id of the customer in LINE (``docId``), not the CPF or CNPJ;
        the answer of :func:`integrations_b3.line_b3.document.fetch_all` gives it.

    Returns
    -------
    list[object]
        The answer as B3 sends it.

    Raises
    ------
    ValueError
        If an identifier is blank or a dot segment; nothing is sent.
    AuthenticationError
        If the session is closed, or B3 refuses the token.
    RequestError
        If there is no answer, B3 refuses the call or the answer is not a list.

    References
    ----------
    .. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.2, p. 14.
       https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
    .. [2] B3. *LiNe - Manual Conceitual*, 24/07/2026, section 5.1.6, p. 78.
       https://b3.com.br/data/files/28/14/BC/A8/D049F91094DCD8F9AC094EA8/LiNe%20-%20Manual%20Conceitual_3.12.pdf
    """
    return _fetch_list(session, str_path=f"/v1.0/document/{_quote_code(document_id)}/lmt/std")


@type_checker
def register_std(
    session: LineSession, *, document_id: str | int, limits: Sequence[StdLmt]
) -> object:
    """Register, change or remove the ``std`` limits of a customer.

    Parameters
    ----------
    session : LineSession
        An open session.
    document_id : str or int
        Internal id of the customer in LINE (``docId``), not the CPF or CNPJ;
        the answer of :func:`integrations_b3.line_b3.document.fetch_all` gives it.
    limits : Sequence[StdLmt]
        At least one, each with every field.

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
    A limit is removed by sending it with ``isRemoved`` set to ``True``.
    Not verified against B3's certification environment.

    References
    ----------
    .. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.2, p. 14.
       https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
    .. [2] B3. *LiNe - Manual Conceitual*, 24/07/2026, section 5.1.6, p. 78.
       https://b3.com.br/data/files/28/14/BC/A8/D049F91094DCD8F9AC094EA8/LiNe%20-%20Manual%20Conceitual_3.12.pdf
    """
    return _send(
        session,
        str_method="POST",
        str_path=f"/v1.0/document/{_quote_code(document_id)}/lmt/std",
        body=_checked_bodies(limits, cls_body=StdLmt),
    )


@type_checker
def fetch_std_carrying(
    session: LineSession, *, document_id: str | int
) -> list[object] | dict[str, object]:
    """Fetch the ``std`` limits of a customer as carrying.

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

    Notes
    -----
    The guide shows this address only in an example, not in its table.

    References
    ----------
    .. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.2, p. 16.
       https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
    .. [2] B3. *LiNe - Manual Conceitual*, 24/07/2026, section 5.1.6, p. 78.
       https://b3.com.br/data/files/28/14/BC/A8/D049F91094DCD8F9AC094EA8/LiNe%20-%20Manual%20Conceitual_3.12.pdf
    """
    return _fetch_any(
        session, str_path=f"/v1.0/document/{_quote_code(document_id)}/lmt/std/carrying"
    )
