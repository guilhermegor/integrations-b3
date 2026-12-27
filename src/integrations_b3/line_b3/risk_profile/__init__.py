"""Risk profiles: limits shared by accounts, customers or traders.

Every function takes the session first; its page in the documentation lists them.

References
----------
.. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.7.
   https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf
"""

from integrations_b3.line_b3._bodies import (
    BrpxLmt,
    Lmt,
    MktaLmt,
    SpxiLmt,
    StdLmt,
    TmoxLmt,
)
from integrations_b3.line_b3.risk_profile.brpx import (
    fetch_brpx,
    register_brpx,
)
from integrations_b3.line_b3.risk_profile.enty import (
    fetch_enty,
    fetch_enty_all,
    register_enty,
)
from integrations_b3.line_b3.risk_profile.lmt import (
    fetch_lmt,
    register_lmt,
)
from integrations_b3.line_b3.risk_profile.mkta import (
    fetch_mkta,
    register_mkta,
)
from integrations_b3.line_b3.risk_profile.registration import (
    create,
    delete,
    fetch,
    fetch_all,
    register,
)
from integrations_b3.line_b3.risk_profile.spxi import (
    fetch_spxi,
    register_spxi,
)
from integrations_b3.line_b3.risk_profile.std import (
    fetch_std,
    register_std,
)
from integrations_b3.line_b3.risk_profile.tmox import (
    fetch_tmox,
    register_tmox,
)


__all__ = [
    "BrpxLmt",
    "create",
    "delete",
    "fetch",
    "fetch_all",
    "fetch_brpx",
    "fetch_enty",
    "fetch_enty_all",
    "fetch_lmt",
    "fetch_mkta",
    "fetch_spxi",
    "fetch_std",
    "fetch_tmox",
    "Lmt",
    "MktaLmt",
    "register",
    "register_brpx",
    "register_enty",
    "register_lmt",
    "register_mkta",
    "register_spxi",
    "register_std",
    "register_tmox",
    "SpxiLmt",
    "StdLmt",
    "TmoxLmt",
]
