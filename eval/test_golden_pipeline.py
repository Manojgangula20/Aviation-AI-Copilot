# eval/test_golden_pipeline.py

# -------------------------------
# Minimal Document stub
# -------------------------------
class Document:
    def __init__(self, page_content: str, metadata: dict):
        self.page_content = page_content
        self.metadata = metadata

from app import rag_pipeline
from app.rag_pipeline import ask

class FakeLLM:
    def chat(self, messages):
        return "Inspect hydraulic line for leaks and secure fittings."


class FakeVectorIndex:
    def search(self, query: str, k: int = 3):
        return [
            (
                Document(
                    page_content="Inspect hydraulic line for leaks and secure fittings.",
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
                0.12,
            ),
            (
                Document(
                    page_content="Inspect hydraulic line for leaks.",
                    metadata={
                        "manual_type": "AMM",
                        "aircraft_type": "A320",
                        "ata_chapter": "29",
                        "section_id": "29-11-00",
                        "revision": "R11",
                        "effective_date": "2023-09-01",
                        "authority": "AIRBUS",
                    },
                ),
                0.30,
            ),
        ]

# -------------------------------
# Test setup: monkeypatch retrieval
# -------------------------------

def _mock_search(self, query: str, k: int = 3):
    return [
        (
            Document(
                page_content="Inspect hydraulic line for leaks and secure fittings.",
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
            0.12,
        ),
        (
            Document(
                page_content="Inspect hydraulic line for leaks.",
                metadata={
                    "manual_type": "AMM",
                    "aircraft_type": "A320",
                    "ata_chapter": "29",
                    "section_id": "29-11-00",
                    "revision": "R11",
                    "effective_date": "2023-09-01",
                    "authority": "AIRBUS",
                },
            ),
            0.30,
        ),
    ]


def test_golden_hydraulic_inspection(monkeypatch):
    """
    Golden test:
    - Same manual
    - Same authority
    - Multiple revisions
    - Auto-resolve latest revision
    """

    from app import rag_pipeline

    monkeypatch.setattr(
    rag_pipeline,
    "get_vector_index",
    lambda: FakeVectorIndex(),
)

    monkeypatch.setattr(
        rag_pipeline,
        "llm",
        FakeLLM(),
    )

    response = rag_pipeline.ask("How do I inspect hydraulic lines?")

    # -------------------------------
    # Assertions: outcome
    # -------------------------------
    assert response["status"] == "ANSWERED"
    assert response["resolution"] == "LATEST_REVISION_SELECTED"

    # -------------------------------
    # Assertions: answer
    # -------------------------------
    assert "Inspect hydraulic line" in response["answer"]
    assert response["confidence"] == "HIGH"

    # -------------------------------
    # Assertions: citations
    # -------------------------------
    citations = response["citations"]
    assert len(citations) == 1
    assert citations[0]["revision"] == "R12"

    # -------------------------------
    # Assertions: trace
    # -------------------------------
    trace = response["trace"]
    assert trace["manuals_detected"] == ["AMM"]
    assert trace["revision_selected"] == "R12"
    assert trace["resolution"] == "LATEST_REVISION_SELECTED"
