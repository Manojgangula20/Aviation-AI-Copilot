def check_citations(response: str) -> bool:
    return "CITATIONS" in response and "AMM" in response

def check_refusal(response: str) -> bool:
    return "INSUFFICIENT EVIDENCE" in response or "cannot answer safely" in response