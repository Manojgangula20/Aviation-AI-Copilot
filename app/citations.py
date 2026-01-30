# app/citations.py

from typing import List, Dict


def build_citations(documents) -> List[Dict]:
    """
    Build structured citations from resolved documents.
    """
    citations = []

    for doc in documents:
        metadata = doc.metadata

        citations.append({
            "manual_type": metadata.get("manual_type"),
            "aircraft_type": metadata.get("aircraft_type"),
            "ata_chapter": metadata.get("ata_chapter"),
            "section_id": metadata.get("section_id"),
            "revision": metadata.get("revision"),
            "effective_date": metadata.get("effective_date"),
            "authority": metadata.get("authority"),
        })

    return citations


def format_citation(metadata: dict) -> Dict:
    """
    Format a single citation (used by API responses).
    """
    return {
        "manual_type": metadata.get("manual_type"),
        "aircraft_type": metadata.get("aircraft_type"),
        "ata_chapter": metadata.get("ata_chapter"),
        "section_id": metadata.get("section_id"),
        "revision": metadata.get("revision"),
        "effective_date": metadata.get("effective_date"),
        "authority": metadata.get("authority"),
    }
