"""Download from the iMercado portal; needs the ``imercado`` extra and Google Chrome."""

from integrations_b3.imercado.portal.rcf_download import (
    PortalSession,
    download_rcf,
    open_session,
)


__all__ = [
    "download_rcf",
    "open_session",
    "PortalSession",
]
