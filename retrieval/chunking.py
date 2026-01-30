from app.schemas import DocumentChunk, AviationDocument

MAX_CHARS = 800


def chunk_document(doc: AviationDocument):
    chunks = []
    paragraphs = doc.text.split("\n")
    buffer = ""
    idx = 0

    for p in paragraphs:
        if len(buffer) + len(p) < MAX_CHARS:
            buffer += p + "\n"
        else:
            chunks.append(DocumentChunk(
                chunk_id=f"{doc.document_id}-{idx}",
                parent_document_id=doc.document_id,
                chunk_index=idx,
                text=buffer.strip(),

                aircraft_type=doc.aircraft_type,
                manual_type=doc.manual_type,
                ata_chapter=doc.ata_chapter,
                section_id=doc.section_id,
                revision=doc.revision,

                # 🔑 ADD THESE TWO LINES
                effective_date=doc.effective_date,
                source_authority=doc.source_authority,
            ))
            idx += 1
            buffer = p + "\n"

    if buffer:
        chunks.append(DocumentChunk(
            chunk_id=f"{doc.document_id}-{idx}",
            parent_document_id=doc.document_id,
            chunk_index=idx,
            text=buffer.strip(),

            aircraft_type=doc.aircraft_type,
            manual_type=doc.manual_type,
            ata_chapter=doc.ata_chapter,
            section_id=doc.section_id,
            revision=doc.revision,

            # 🔑 ADD THESE TWO LINES
            effective_date=doc.effective_date,
            source_authority=doc.source_authority,
        ))

    return chunks
