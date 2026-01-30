from datetime import date
from typing import List, Tuple, Optional


# ===============================
# Authority & Manual Policies
# ===============================

def authority_checks(results: List[Tuple]):
    """
    Ensure all documents come from the same authority.
    """
    authorities = {
        doc.metadata.get("authority")
        for doc, _ in results
    }

    if len(authorities) > 1:
        return False, f"MULTIPLE_AUTHORITIES: {sorted(authorities)}"

    return True, None


def enforce_manual_policy(results: List[Tuple]):
    """
    Prevent cross-manual conflicts.
    """
    manuals = {
        doc.metadata.get("manual_type")
        for doc, _ in results
    }

    if len(manuals) > 1:
        return False, f"CROSS_MANUAL_CONFLICT: {sorted(manuals)}"

    return True, None


# ===============================
# Revision Resolution Rules
# ===============================

def revision_rules(results: List[Tuple]):
    """
    Attempt automatic resolution by latest effective revision.

    Input: List of (Document, score)
    Output:
      - (resolved_doc, "AUTO_RESOLVED")
      - or (None, reason)
    """

    # --- Identity check (same knowledge unit) ---
    identity = {
        (
            d.metadata.get("manual_type"),
            d.metadata.get("aircraft_type"),
            d.metadata.get("ata_chapter"),
            d.metadata.get("section_id"),
        )
        for d, _ in results
    }

    if len(identity) > 1:
        return None, "MULTIPLE_IDENTITIES"

    # --- Authority check ---
    ok, reason = authority_checks(results)
    if not ok:
        return None, reason

    # --- Effective date resolution ---
    dated = []

    for d, score in results:
        eff_raw = d.metadata.get("effective_date")
        if not eff_raw:
            return None, "MISSING_EFFECTIVE_DATE"

        eff = date.fromisoformat(eff_raw)
        dated.append((d, score, eff))

    # Pick latest effective revision
    dated.sort(key=lambda x: x[2], reverse=True)

    return dated[0][0], "AUTO_RESOLVED"
