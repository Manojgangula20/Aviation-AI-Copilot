# app/rag_pipeline.py


from retrieval.confidence import compute_confidence

from app.intent import classify_intent
from app.policy import (
    enforce_manual_policy,
    authority_checks,
    revision_rules,
)
from app.safety import (
    evidence_is_sufficient,
    detect_conflicting_evidence,
    should_refuse,
)
from app.synthesis import synthesize_answer
from app.llm import LLMClient
from app.trace import build_trace, log_decision
from app.citations import format_citation


# -------------------------------
# Infrastructure
# -------------------------------

_vector_index = None


def get_vector_index():
    global _vector_index
    if _vector_index is None:
        from retrieval.index import VectorIndex
        _vector_index = VectorIndex()
        _vector_index.load()
    return _vector_index

llm = LLMClient()


# -------------------------------
# Main entrypoint
# -------------------------------

def ask(question: str, k: int = 3):
    # ===============================
    # 1. Intent detection
    # ===============================
    intent = classify_intent(question)

    # ===============================
    # 2. Retrieval
    # ===============================
    vector_index = get_vector_index()
    results = vector_index.search(question, k=k)
    # results: List[(Document, score)] — sorted, lower score is better

    manuals = sorted({doc.metadata.get("manual_type") for doc, _ in results})
    revision_candidates = sorted({doc.metadata.get("revision") for doc, _ in results})

    # ===============================
    # 3. Retrieval confidence
    # ===============================
    confidence_score = compute_confidence(results)

    # ===============================
    # 4. Safety: evidence sufficiency
    # ===============================
    if not evidence_is_sufficient(results):
        trace = build_trace(
            manuals=manuals,
            revision_selected=None,
            revision_candidates=revision_candidates,
            resolution="REFUSED_INSUFFICIENT_EVIDENCE",
            refusal_reason="INSUFFICIENT_EVIDENCE",
        )

        log_decision({
            "question": question,
            "status": "REFUSED",
            "reason": "INSUFFICIENT_EVIDENCE",
            "confidence": confidence_score,
            "trace": trace,
        })

        return {
            "status": "REFUSED",
            "reason": "INSUFFICIENT_EVIDENCE",
            "message": "Unable to answer safely. Consult the AMM.",
            "trace": trace,
        }

    # ===============================
    # 5. Safety: conflicting evidence
    # ===============================
    docs = [doc for doc, _ in results]
    conflicts, conflict_reason = detect_conflicting_evidence(docs)

    if should_refuse(
        confidence=confidence_score,
        intent=intent,
        conflicts=conflicts,
    ):
        trace = build_trace(
            manuals=manuals,
            revision_selected=None,
            revision_candidates=revision_candidates,
            resolution="REFUSED_CONFLICTING_EVIDENCE",
            refusal_reason=conflict_reason or "CONFLICTING_EVIDENCE",
        )

        log_decision({
            "question": question,
            "status": "REFUSED",
            "reason": conflict_reason,
            "confidence": confidence_score,
            "trace": trace,
        })

        return {
            "status": "REFUSED",
            "reason": conflict_reason,
            "message": "Conflicting maintenance data detected. Manual review required.",
            "trace": trace,
        }

    # ===============================
    # 6. Policy: manual & authority
    # ===============================
    ok, reason = enforce_manual_policy(results)
    if not ok:
        trace = build_trace(
            manuals=manuals,
            revision_selected=None,
            revision_candidates=revision_candidates,
            resolution="REFUSED_POLICY",
            refusal_reason=reason,
        )

        log_decision({
            "question": question,
            "status": "REFUSED",
            "reason": reason,
            "confidence": confidence_score,
            "trace": trace,
        })

        return {
            "status": "REFUSED",
            "reason": reason,
            "message": "Cross-manual conflict detected.",
            "trace": trace,
        }

    ok, reason = authority_checks(results)
    if not ok:
        trace = build_trace(
            manuals=manuals,
            revision_selected=None,
            revision_candidates=revision_candidates,
            resolution="REFUSED_AUTHORITY",
            refusal_reason=reason,
        )

        log_decision({
            "question": question,
            "status": "REFUSED",
            "reason": reason,
            "confidence": confidence_score,
            "trace": trace,
        })

        return {
            "status": "REFUSED",
            "reason": reason,
            "message": "Multiple authorities detected.",
            "trace": trace,
        }

    # ===============================
    # 7. Policy: revision resolution
    # ===============================
    resolved_doc, resolution_status = revision_rules(results)

    if resolution_status != "AUTO_RESOLVED":
        trace = build_trace(
            manuals=manuals,
            revision_selected=None,
            revision_candidates=revision_candidates,
            resolution=resolution_status,
            refusal_reason=resolution_status,
        )

        log_decision({
            "question": question,
            "status": "REFUSED",
            "reason": resolution_status,
            "confidence": confidence_score,
            "trace": trace,
        })

        return {
            "status": "REFUSED",
            "reason": resolution_status,
            "message": "Manual review required.",
            "trace": trace,
        }

    # ===============================
    # 8. Synthesis (LLM-owned)
    # ===============================
    synthesized = synthesize_answer(
        question=question,
        evidence=resolved_doc.page_content,
        documents=[resolved_doc],
        llm=llm,
    )

    trace = build_trace(
        manuals=manuals,
        revision_selected=resolved_doc.metadata.get("revision"),
        revision_candidates=revision_candidates,
        resolution="LATEST_REVISION_SELECTED",
        refusal_reason=synthesized.refusal_reason,
    )

    log_decision({
        "question": question,
        "status": synthesized.status,
        "confidence": confidence_score,
        "trace": trace,
    })

    # ===============================
    # 9. Final response
    # ===============================
    if synthesized.status == "REFUSED":
        return {
            "status": "REFUSED",
            "reason": synthesized.refusal_reason,
            "message": "Unable to answer safely.",
            "trace": trace,
        }

    return {
        "status": "ANSWERED",
        "answer": synthesized.answer,
        "confidence": synthesized.confidence,
        "resolution": "LATEST_REVISION_SELECTED",
        "citations": [
            format_citation(resolved_doc.metadata)
        ],
        "trace": trace,
    }
