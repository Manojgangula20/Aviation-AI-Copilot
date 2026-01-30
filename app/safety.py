from collections import defaultdict
from app.intent import Intent
from retrieval import confidence

CONFIDENCE_THRESHOLD = 0.15
MIN_EVIDENCE_SCORE = 0.8
REQUIRED_SECTIONS = ["RECOMMENDED ACTIONS", "CITATIONS", "CONFIDENCE"]


# ===============================
# Pre-generation safety
# ===============================

def should_refuse(
    *,
    confidence: float,
    intent: Intent,
    conflicts: bool,
) -> bool:
    """
    Hard refusal gates before LLM invocation.
    """
    if confidence < CONFIDENCE_THRESHOLD:
        return True

    if intent == Intent.DISPATCH and conflicts:
        return True

    return False


def evidence_is_sufficient(results, min_score: float = MIN_EVIDENCE_SCORE) -> bool:
    """
    results: List[(Document, score)]
    score is distance — LOWER is better
    """
    if not results:
        return False

    best_score = results[0][1]
    return best_score < min_score


def detect_conflicting_evidence(docs):
    """
    Detect conflicting procedures across retrieved documents.

    Returns:
      (has_conflict: bool, reason: str | None)
    """

    procedures = defaultdict(set)

    for doc in docs:
        ata = doc.metadata.get("ata_chapter")
        section = doc.metadata.get("section_id")
        revision = doc.metadata.get("revision")

        procedures[(ata, section)].add(revision)

    for key, revisions in procedures.items():
        if len(revisions) > 1:
            return True, f"MULTIPLE_REVISIONS_DETECTED: {key}"

    return False, None


# ===============================
# Post-generation safety
# ===============================

def validate_response_contract(response: str):
    """
    Enforce strict output contract for downstream safety.
    """
    for section in REQUIRED_SECTIONS:
        if section not in response:
            raise ValueError(f"Missing required safety section: {section}")
