from pathlib import Path
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings


class VectorIndex:
    def __init__(self, index_dir: str = "data/index"):
        self.index_dir = Path(index_dir)
        self.index_dir.mkdir(parents=True, exist_ok=True)

        self.embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )
        self.store = None

    def build(self, chunks):
        texts = [c.text for c in chunks]

        metadatas = [
            {
                "chunk_id": c.chunk_id,
                "parent_document_id": c.parent_document_id,
                "chunk_index": c.chunk_index,
                "aircraft_type": c.aircraft_type,
                "manual_type": c.manual_type,
                "ata_chapter": c.ata_chapter,
                "section_id": c.section_id,
                "revision": c.revision,
                "effective_date": c.effective_date.isoformat(),
                "authority": c.source_authority,
            }
            for c in chunks
        ]

        self.store = FAISS.from_texts(
            texts=texts,
            embedding=self.embeddings,
            metadatas=metadatas
        )

        

    def persist(self):
        if self.store is None:
            raise RuntimeError("Index not built; nothing to persist")

        self.store.save_local(str(self.index_dir))

    def load(self):
        if not self.index_dir.exists():
            raise RuntimeError("Index directory does not exist")

        self.store = FAISS.load_local(
            str(self.index_dir),
            embeddings=self.embeddings,
            allow_dangerous_deserialization=True
        )

    def search(self, query: str, k: int = 3):
        return self.store.similarity_search_with_score(query, k=k)
