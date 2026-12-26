"""Client of B3's LINE 5.0 pre-trade risk API, one subpackage per subject.

Open a session with :func:`open_session` and pass it as the first argument of every function of
the subject packages: ``account``, ``document``, ``trader``, ``risk_profile``, ``participant``,
``monitoring`` and ``reference``.
"""

from integrations_b3.line_b3._transport import LineSession
from integrations_b3.line_b3.alert import (
    fetch_last_alerts,
)
from integrations_b3.line_b3.alert_setting import (
    delete_alert_setting,
    fetch_alert_settings,
    register_alert_setting,
    update_alert_setting,
)
from integrations_b3.line_b3.auxiliary import (
    fetch_entity_types,
    fetch_metric_types,
    fetch_profile_types,
    fetch_user,
)
from integrations_b3.line_b3.exchange_limit import (
    fetch_authorized_market_groups,
    fetch_exchange_limits,
    fetch_group_instruments,
)
from integrations_b3.line_b3.participant import (
    fetch_participant,
    register_participant,
)
from integrations_b3.line_b3.position import (
    fetch_current_positions,
    fetch_position_history,
    fetch_position_rank,
)
from integrations_b3.line_b3.risk_profile import (
    delete_risk_profile,
    delete_risk_profile_forward_balance,
    delete_risk_profile_limits,
    delete_risk_profile_markets,
    delete_risk_profile_spxi,
    fetch_risk_profile,
    fetch_risk_profile_entities,
    fetch_risk_profile_forward_balance,
    fetch_risk_profile_limits,
    fetch_risk_profile_markets,
    fetch_risk_profile_spxi,
    fetch_risk_profile_tmox,
    fetch_risk_profiles,
    register_risk_profile,
    register_risk_profile_entity,
    register_risk_profile_forward_balance,
    register_risk_profile_limits,
    register_risk_profile_markets,
    register_risk_profile_spxi,
    register_risk_profile_tmox,
    register_risk_profiles,
)
from integrations_b3.line_b3.session import open_session
from integrations_b3.line_b3.symbol import (
    fetch_symbol,
    fetch_symbols,
)
from integrations_b3.line_b3.system_event import (
    fetch_system_events,
)
from integrations_b3.line_b3.trader import (
    delete_trader_forward_balance,
    delete_trader_limits,
    delete_trader_markets,
    delete_trader_spxi,
    fetch_trader,
    fetch_trader_codes,
    fetch_trader_forward_balance,
    fetch_trader_limits,
    fetch_trader_markets,
    fetch_trader_spxi,
    fetch_traders,
    register_trader,
    register_trader_forward_balance,
    register_trader_limits,
    register_trader_markets,
    register_trader_spxi,
)


__all__ = [
    "delete_alert_setting",
    "delete_risk_profile",
    "delete_risk_profile_forward_balance",
    "delete_risk_profile_limits",
    "delete_risk_profile_markets",
    "delete_risk_profile_spxi",
    "delete_trader_forward_balance",
    "delete_trader_limits",
    "delete_trader_markets",
    "delete_trader_spxi",
    "fetch_alert_settings",
    "fetch_authorized_market_groups",
    "fetch_current_positions",
    "fetch_entity_types",
    "fetch_exchange_limits",
    "fetch_group_instruments",
    "fetch_last_alerts",
    "fetch_metric_types",
    "fetch_participant",
    "fetch_position_history",
    "fetch_position_rank",
    "fetch_profile_types",
    "fetch_risk_profile",
    "fetch_risk_profile_entities",
    "fetch_risk_profile_forward_balance",
    "fetch_risk_profile_limits",
    "fetch_risk_profile_markets",
    "fetch_risk_profile_spxi",
    "fetch_risk_profile_tmox",
    "fetch_risk_profiles",
    "fetch_symbol",
    "fetch_symbols",
    "fetch_system_events",
    "fetch_trader",
    "fetch_trader_codes",
    "fetch_trader_forward_balance",
    "fetch_trader_limits",
    "fetch_trader_markets",
    "fetch_trader_spxi",
    "fetch_traders",
    "fetch_user",
    "LineSession",
    "open_session",
    "register_alert_setting",
    "register_participant",
    "register_risk_profile",
    "register_risk_profile_entity",
    "register_risk_profile_forward_balance",
    "register_risk_profile_limits",
    "register_risk_profile_markets",
    "register_risk_profile_spxi",
    "register_risk_profile_tmox",
    "register_risk_profiles",
    "register_trader",
    "register_trader_forward_balance",
    "register_trader_limits",
    "register_trader_markets",
    "register_trader_spxi",
    "update_alert_setting",
]
