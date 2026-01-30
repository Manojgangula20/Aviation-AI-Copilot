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

def _json_safe(obj):
    """
    Convert non-JSON-serializable objects (e.g. numpy types)
    into JSON-safe Python primitives.
    """
    try:
        import numpy as np
    except ImportError:
        np = None

    if np and isinstance(obj, np.generic):
        return obj.item()

    if isinstance(obj, dict):
        return {k: _json_safe(v) for k, v in obj.items()}

    if isinstance(obj, list):
        return [_json_safe(v) for v in obj]

    return obj

# ===============================
# Audit logging (append-only)
# ===============================

def log_decision(event: Dict):
    record = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        **event,
    }

    record = _json_safe(record)  # 🔑 sanitize before dumping

    log_file = AUDIT_LOG_DIR / "decisions.jsonl"
    with log_file.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")

