def detect_hallucination(response: str, context: str) -> bool:
    for line in response.split(" "):
        if line.strip() and line not in context:
            return True
    return False