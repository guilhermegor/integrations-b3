"""Client of B3's LINE 5.0 pre-trade risk API, one module per resource.

Open a session with :func:`open_session` and pass it as the first argument of every other
function.
"""

from integrations_b3.line_b3._transport import LineSession
from integrations_b3.line_b3.account import (
    delete_account_forward_balance,
    delete_account_limits,
    delete_account_markets,
    delete_account_metric_limit,
    delete_account_spxi,
    fetch_account,
    fetch_account_forward_balance,
    fetch_account_limits,
    fetch_account_markets,
    fetch_account_spxi,
    fetch_accounts,
    register_account,
    register_account_forward_balance,
    register_account_limits,
    register_account_markets,
    register_account_spxi,
)
from integrations_b3.line_b3.session import open_session


__all__ = [
    "delete_account_forward_balance",
    "delete_account_limits",
    "delete_account_markets",
    "delete_account_metric_limit",
    "delete_account_spxi",
    "fetch_account",
    "fetch_account_forward_balance",
    "fetch_account_limits",
    "fetch_account_markets",
    "fetch_account_spxi",
    "fetch_accounts",
    "LineSession",
    "open_session",
    "register_account",
    "register_account_forward_balance",
    "register_account_limits",
    "register_account_markets",
    "register_account_spxi",
]
