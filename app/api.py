from fastapi import FastAPI
from retrieval.index import VectorIndex
from app.rag_pipeline import ask




app = FastAPI(debug=True)

# Load index once at startup
vector_index = VectorIndex()
vector_index.load()


@app.get("/health")
def health():
    return {"status": "ok", "index_loaded": True}


@app.post("/search")
def search(query: str, k: int = 3):
    results = vector_index.search(query, k=k)

    return [
        {
            "text": doc.page_content,
            "score": float(score),
            "metadata": doc.metadata
        }
        for doc, score in results
    ]

@app.post("/ask")
def ask_question(question: str, k: int = 3):
    return ask(question, k)




