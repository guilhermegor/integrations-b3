"""Client of B3's LINE 5.0 pre-trade risk API, one subpackage per subject.

Open a session with :func:`open_session` and pass it as the first argument of every function of
the subject packages: ``account``, ``document``, ``trader``, ``risk_profile``, ``participant``,
``monitoring`` and ``reference``.
"""

from integrations_b3.line_b3._transport import LineSession
from integrations_b3.line_b3.session import open_session


__all__ = [
    "LineSession",
    "open_session",
]
