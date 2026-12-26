"""Download from the iMercado portal; needs the ``imercado`` extra and Google Chrome."""

try:
    from integrations_b3.imercado.portal.rcf_download import (
        PortalSession,
        download_rcf,
        open_session,
    )
except ModuleNotFoundError as err:
    err.add_note("install it with: pip install 'integrations-b3[imercado]'")
    raise


__all__ = [
    "download_rcf",
    "open_session",
    "PortalSession",
]
