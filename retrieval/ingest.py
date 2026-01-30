import uuid
from datetime import date
from app.schemas import AviationDocument


def ingest_markdown(md_text: str, metadata: dict) -> AviationDocument:
    return AviationDocument(
    document_id=str(uuid.uuid4()),
    aircraft_type=metadata["aircraft_type"],
    manual_type=metadata["manual_type"],
    ata_chapter=metadata["ata_chapter"],
    section_id=metadata["section_id"],
    title=metadata["title"],
    revision=metadata["revision"],
    effective_date=date.fromisoformat(metadata["effective_date"]),
    source_authority=metadata["authority"],
    text=md_text.strip()
    )