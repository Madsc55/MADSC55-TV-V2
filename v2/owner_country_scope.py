"""Permanent OWNER cancellation of dedicated discovery-country scopes.

Historical receipts and existing playlist records are not affected.
"""
CANCELLED_COUNTRIES = frozenset({"CY", "CY-NORTH", "AZ", "TM", "KZ", "UZ", "KG"})
CANCELLED_SOURCE_IDS = frozenset({"iptv-org-cy-turkish-filtered"})
CANCELLED_STATUS = "OWNER_CANCELLED_SCOPE"


def cancelled_catalogue(row):
    """Reject the dedicated source before any catalogue network access."""
    return (row.get("id") in CANCELLED_SOURCE_IDS
            or str(row.get("scope", "")).strip().upper() in CANCELLED_COUNTRIES)
