from enum import Enum


class Intent(str, Enum):
    PROCEDURE = "procedure"
    DISPATCH = "dispatch"
    FAULT_DIAGNOSIS = "fault_diagnosis"
    GENERAL_INFO = "general_info"


KEYWORDS = {
    Intent.DISPATCH: ["dispatch", "defer", "mel", "go with", "can we fly"],
    Intent.PROCEDURE: ["procedure", "inspection", "check", "steps"],
    Intent.FAULT_DIAGNOSIS: ["fault", "warning", "ecam", "message"],
    }


def classify_intent(query: str) -> Intent:
    q = query.lower()
    for intent, words in KEYWORDS.items():
        if any(w in q for w in words):
            return intent
    return Intent.GENERAL_INFO