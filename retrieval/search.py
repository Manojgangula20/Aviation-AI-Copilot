def hybrid_search(query, vector_results, keyword_results, alpha=0.6):
    results = {}


    for doc, score in vector_results:
        results[doc.metadata["chunk_id"]] = {
        "doc": doc,
        "vector": score,
        "keyword": 0
    }


    for doc, score in keyword_results:
        cid = doc.chunk_id
        if cid not in results:
            results[cid] = {"doc": doc, "vector": 0, "keyword": score}
        else:
            results[cid]["keyword"] = score


    for r in results.values():
        r["final_score"] = alpha * r["vector"] + (1 - alpha) * r["keyword"]

    ranked = sorted(results.values(), key=lambda x: x["final_score"], reverse=True)
    return ranked