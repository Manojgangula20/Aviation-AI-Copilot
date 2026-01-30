from eval.rules import *
from eval.hallucination import detect_hallucination




def evaluate(test_case, response, context):
    results = {}
    results["citations_ok"] = check_citations(response)
    results["hallucination"] = detect_hallucination(response, context)
    results["passed"] = results["citations_ok"] and not results["hallucination"]
    return results