from pathlib import Path
from typing import List, Dict
from app.llm import LLMClient, LLMUnavailable
from app.schemas import SynthesizedAnswer
from app.citations import build_citations

PROMPT_DIR = Path("prompts")


def load_prompt(name: str) -> str:
    return (PROMPT_DIR / name).read_text(encoding="utf-8")


SYSTEM_PROMPT = load_prompt("system_prompt.txt")
ANSWER_PROMPT = load_prompt("answer_prompt.txt")
REFUSAL_PROMPT = load_prompt("refusal_prompt.txt")


# -------------------------------
# Helper (demoted responsibility)
# -------------------------------

def merge_steps(docs: List[List[str]]) -> List[str]:
    merged = []
    seen = set()

    for doc in docs:
        for step in doc:
            if step not in seen:
                merged.append(step)
                seen.add(step)

    return merged


# -------------------------------
# Main synthesis entrypoint
# -------------------------------

def synthesize_answer(
    *,
    question: str,
    evidence: str,
    documents,
    llm: LLMClient,
) -> SynthesizedAnswer:
    """
    Owns all LLM-facing reasoning.
    """

    user_prompt = f"""
Question:
{question}

Evidence:
{evidence}

{ANSWER_PROMPT}
"""

    try:
        content = llm.chat([
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ])

    except LLMUnavailable:
        return SynthesizedAnswer.refusal(
            reason="LLM_UNAVAILABLE"
        )

    if content.strip() == "INSUFFICIENT_EVIDENCE":
        return SynthesizedAnswer.refusal(
            reason="INSUFFICIENT_EVIDENCE"
        )

    citations = build_citations(documents)

    return SynthesizedAnswer.success(
        answer=content,
        citations=citations,
    )
