import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional

# ===============================
# Audit configuration
# ===============================

AUDIT_LOG_DIR = Path("audit_logs")
AUDIT_LOG_DIR.mkdir(exist_ok=True)
AUDIT_LOG_FILE = AUDIT_LOG_DIR / "decisions.jsonl"


# ===============================
# Explainability / Trace
# ===============================

def build_trace(
    *,
    manuals: List[str],
    revision_selected: Optional[str],
    revision_candidates: List[str],
    resolution: str,
    refusal_reason: Optional[str] = None,
) -> Dict:
    """
    Deterministic explanation of system behavior.
    Safe for audit & regulator review.
    """

    trace = {
        "manuals_detected": manuals,
        "revision_candidates": revision_candidates,
        "resolution": resolution,
    }

    if revision_selected:
        trace["revision_selected"] = revision_selected

    if refusal_reason:
        trace["refusal_reason"] = refusal_reason

    return trace


# ===============================
# Audit logging (append-only)
# ===============================

def log_decision(event: Dict):
    """
    Append-only audit log.
    Each entry is immutable and timestamped.
    """

    record = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        **event,
    }

    with AUDIT_LOG_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
