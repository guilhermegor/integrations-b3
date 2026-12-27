"""Exchange limits, types and instruments.

Every function takes the session first; its page in the documentation lists them.

References
----------
.. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.9 and 5.10.
   https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
"""

from integrations_b3.line_b3.reference.auxiliary import (
    fetch_entity_types,
    fetch_metric_types,
    fetch_profile_types,
    fetch_user,
)
from integrations_b3.line_b3.reference.exchange_limit import (
    fetch_authorized_markets,
    fetch_find_instruments,
    fetch_instruments,
    fetch_irmkt,
    fetch_maturities,
    fetch_participant,
    fetch_participants,
    fetch_spxi,
    fetch_spxi_instruments,
    fetch_terms,
    fetch_tmox_instruments,
)
from integrations_b3.line_b3.reference.symbol import (
    fetch_symbol,
    fetch_symbols,
)


__all__ = [
    "fetch_authorized_markets",
    "fetch_entity_types",
    "fetch_find_instruments",
    "fetch_instruments",
    "fetch_irmkt",
    "fetch_maturities",
    "fetch_metric_types",
    "fetch_participant",
    "fetch_participants",
    "fetch_profile_types",
    "fetch_spxi",
    "fetch_spxi_instruments",
    "fetch_symbol",
    "fetch_symbols",
    "fetch_terms",
    "fetch_tmox_instruments",
    "fetch_user",
]
