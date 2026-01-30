from pathlib import Path
from retrieval.ingest import ingest_markdown
from retrieval.chunking import chunk_document
from retrieval.index import VectorIndex
from retrieval.metadata import parse_metadata_from_markdown

RAW_DOCS_DIR = Path("data/raw_docs")

index = VectorIndex()
all_chunks = []

for md_file in RAW_DOCS_DIR.glob("*.md"):
    print(f"Ingesting: {md_file.name}")

    text = md_file.read_text(encoding="utf-8")
    metadata = parse_metadata_from_markdown(text)

    doc = ingest_markdown(text, metadata)

    chunks = chunk_document(doc)
    all_chunks.extend(chunks)

index.build(all_chunks)
index.persist()

print(f"Indexed {len(all_chunks)} chunks")
