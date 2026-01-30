
from rank_bm25 import BM25Okapi


class KeywordIndex:
    def __init__(self, chunks):
        self.texts = [c.text for c in chunks]
        self.metadatas = [c for c in chunks]
        tokenized = [t.lower().split() for t in self.texts]
        self.bm25 = BM25Okapi(tokenized)


    def search(self, query: str, k: int = 5):
        scores = self.bm25.get_scores(query.lower().split())
        ranked = sorted(enumerate(scores), key=lambda x: x[1], reverse=True)
        return [(self.metadatas[i], score) for i, score in ranked[:k]]