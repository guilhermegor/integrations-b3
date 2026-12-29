"""Customers, by document.

Every function takes the session first; its page in the documentation lists them.

References
----------
.. [1] B3. *Guia API LINE 5.0*, version 5, July 2026, section 5.2.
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
from integrations_b3.line_b3.document.brpx import (
    fetch_brpx,
    register_brpx,
)
from integrations_b3.line_b3.document.lmt import (
    delete_lmt,
    delete_lmt_v2,
    fetch_lmt,
    fetch_lmt_cap_b3,
    register_lmt,
    register_lmt_v2,
)
from integrations_b3.line_b3.document.mkta import (
    fetch_mkta,
    register_mkta,
)
from integrations_b3.line_b3.document.registration import (
    fetch,
    fetch_all,
    fetch_all_v2,
    fetch_download,
    fetch_executors,
    set_mode,
    set_profile,
)
from integrations_b3.line_b3.document.spxi import (
    fetch_spxi,
    fetch_spxi_exch_doc,
    register_spxi,
)
from integrations_b3.line_b3.document.std import (
    fetch_std,
    fetch_std_carrying,
    register_std,
)
from integrations_b3.line_b3.document.tmox import (
    fetch_tmox,
    fetch_tmox_exch_doc,
    register_tmox,
)


__all__ = [
    "BrpxLmt",
    "delete_lmt",
    "delete_lmt_v2",
    "fetch",
    "fetch_all",
    "fetch_all_v2",
    "fetch_brpx",
    "fetch_download",
    "fetch_executors",
    "fetch_lmt",
    "fetch_lmt_cap_b3",
    "fetch_mkta",
    "fetch_spxi",
    "fetch_spxi_exch_doc",
    "fetch_std",
    "fetch_std_carrying",
    "fetch_tmox",
    "fetch_tmox_exch_doc",
    "Lmt",
    "MktaLmt",
    "register_brpx",
    "register_lmt",
    "register_lmt_v2",
    "register_mkta",
    "register_spxi",
    "register_std",
    "register_tmox",
    "set_mode",
    "set_profile",
    "SpxiLmt",
    "StdLmt",
    "TmoxLmt",
]
