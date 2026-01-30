def compute_confidence(results) -> float:
    """
    Compute a normalized retrieval confidence score in [0, 1].

    results: List[(Document, score)]
    score semantics:
      - LOWER is better (distance-based)
    """

    if not results:
        return 0.0

    if len(results) == 1:
        return 1.0

    best_score = results[0][1]
    second_best = results[1][1]

    # Distance gap heuristic (smaller distance = better)
    gap = second_best - best_score

    # Normalize into [0, 1]
    confidence = gap / max(second_best, 1e-6)

    return round(min(max(confidence, 0.0), 1.0), 2)
