from pydantic import BaseModel
from typing import Optional, List
from datetime import date


class AviationDocument(BaseModel):
    document_id: str # Unique ID
    aircraft_type: str # e.g. A320, B737
    manual_type: str # AMM | MEL | FIM | AD | SB
    ata_chapter: str # ATA code, e.g. 29
    section_id: str # Task or section reference
    title: str # Section title
    revision: str # Manual revision
    effective_date: date
    source_authority: str # FAA / EASA / OEM
    text: str # Normalized content


class DocumentChunk(BaseModel):
    chunk_id: str
    parent_document_id: str
    chunk_index: int
    text: str
    aircraft_type: str
    manual_type: str
    ata_chapter: str
    section_id: str
    revision: str
    effective_date: date
    source_authority: str


class SynthesizedAnswer(BaseModel):
    status: str
    answer: str | None = None
    confidence: str | None = None
    refusal_reason: str | None = None

    @classmethod
    def success(cls, answer, citations):
        return cls(
            status="ANSWERED",
            answer=answer,
            confidence="HIGH",
        )

    @classmethod
    def refusal(cls, reason):
        return cls(
            status="REFUSED",
            refusal_reason=reason,
        )
