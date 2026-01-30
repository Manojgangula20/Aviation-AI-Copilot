# eval/test_refusal_conflict.py

# -------------------------------
# Minimal Document stub
# -------------------------------
class Document:
    def __init__(self, page_content: str, metadata: dict):
        self.page_content = page_content
        self.metadata = metadata


from app import rag_pipeline


# -------------------------------
# Fake dependencies
# -------------------------------

class FakeVectorIndex:
    def search(self, query: str, k: int = 3):
        # Same ATA + section, different revisions → conflict
        return [
            (
                Document(
                    page_content="Procedure A (older)",
                    metadata={
                        "manual_type": "AMM",
                        "aircraft_type": "A320",
                        "ata_chapter": "29",
                        "section_id": "29-11-00",
                        "revision": "R10",
                        "effective_date": "2022-01-01",
                        "authority": "AIRBUS",
                    },
                ),
                0.15,
            ),
            (
                Document(
                    page_content="Procedure B (newer)",
                    metadata={
                        "manual_type": "AMM",
                        "aircraft_type": "A320",
                        "ata_chapter": "29",
                        "section_id": "29-11-00",
                        "revision": "R12",
                        "effective_date": "2024-06-01",
                        "authority": "AIRBUS",
                    },
                ),
                0.16,
            ),
        ]


class FakeLLM:
    def chat(self, messages):
        # Should never be called in refusal path
        raise AssertionError("LLM should not be invoked on refusal")


# -------------------------------
# Refusal golden test
# -------------------------------

def test_refusal_on_conflicting_revisions(monkeypatch):
    """
    Golden refusal test:
    - Conflicting revisions for same procedure
    - Must refuse before synthesis
    """

    # Patch vector index
    monkeypatch.setattr(
        rag_pipeline,
        "get_vector_index",
        lambda: FakeVectorIndex(),
    )

    # Patch LLM
    monkeypatch.setattr(
        rag_pipeline,
        "llm",
        FakeLLM(),
    )

    response = rag_pipeline.ask("How do I inspect hydraulic lines?")

    # -------------------------------
    # Assertions: refusal outcome
    # -------------------------------

    assert response["status"] == "REFUSED"
    assert response["reason"] is not None

    # -------------------------------
    # Assertions: trace
    # -------------------------------

    trace = response["trace"]

    assert trace["resolution"].startswith("REFUSED")
    assert "MULTIPLE_REVISIONS" in trace["refusal_reason"]
