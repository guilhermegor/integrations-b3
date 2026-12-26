"""Alerts, positions, system events and risk monitors.

Every function takes the session first; its page in the documentation lists them.

References
----------
.. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.1, 5.3, 5.8 and 5.11.
   https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
"""

from integrations_b3.line_b3.monitoring.alert import (
    fetch_alert_detail,
    fetch_alert_full_detail,
    fetch_alert_list,
    fetch_alert_status,
    fetch_alerts,
    fetch_last_alerts,
)
from integrations_b3.line_b3.monitoring.alert_cfgtn import (
    fetch_alert_cfgtn,
    register_alert_cfgtn,
)
from integrations_b3.line_b3.monitoring.position import (
    fetch_current_positions,
    fetch_position_history,
)
from integrations_b3.line_b3.monitoring.risk_monitor import (
    fetch_risk_entity,
    fetch_risk_instrument,
    fetch_risk_trade_entity,
    fetch_risk_trade_instrument,
)
from integrations_b3.line_b3.monitoring.system_event import (
    fetch_system_events,
)


__all__ = [
    "fetch_alert_cfgtn",
    "fetch_alert_detail",
    "fetch_alert_full_detail",
    "fetch_alert_list",
    "fetch_alert_status",
    "fetch_alerts",
    "fetch_current_positions",
    "fetch_last_alerts",
    "fetch_position_history",
    "fetch_risk_entity",
    "fetch_risk_instrument",
    "fetch_risk_trade_entity",
    "fetch_risk_trade_instrument",
    "fetch_system_events",
    "register_alert_cfgtn",
]
