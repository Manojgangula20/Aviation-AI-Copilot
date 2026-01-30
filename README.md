# ✈️ Aviation AI Copilot – Safety‑Critical RAG System

A **regulator‑grade, safety‑first Retrieval‑Augmented Generation (RAG) copilot** for aircraft maintenance knowledge.

This project demonstrates how to build an AI system for **high‑risk domains** (aviation, healthcare, finance) where **determinism, authority, and auditability** matter more than raw generation.

> **Design principle**  
> LLMs are used *only* for language generation.  
> **All safety and authority decisions are deterministic, explainable, and test‑verified.**

---
## 🖥 Demo UI (Optional)

Below is a lightweight Streamlit demo UI that interacts with the safety-critical API.
All safety, policy, and refusal decisions are enforced server-side.

![Demo UI Screenshot](docs/demo-ui.png)

---

## 🧠 System Overview

➡️ See [RUNNING.md](RUNNING.md) for setup, execution, and test instructions.


The copilot answers maintenance questions using certified manuals while enforcing:

- **Evidence sufficiency** (no weak retrieval → no answer)
- **Manual authority boundaries** (no cross‑manual synthesis)
- **Revision correctness** (latest effective revision only)
- **Conflict detection** (ambiguous evidence → refuse)
- **Traceability & audit logging** (every decision is reconstructable)

The architecture is intentionally layered:

```
retrieval  →  safety  →  policy  →  synthesis  →  trace + audit
```

Each layer has a **single responsibility** and is independently testable.

---

## 🔁 Execution Flow

1. **Intent detection**  
   Classifies the user request (dispatch / informational / general).

2. **Retrieval**  
   FAISS‑based vector search returns ranked `(Document, distance)` results with rich metadata (ATA, section, revision, authority).

3. **Safety – Evidence integrity**  
   - Minimum evidence threshold
   - Conflicting revisions detection
   - Retrieval confidence scoring

4. **Policy – Authority & revision rules**  
   - Cross‑manual enforcement (AMM ≠ FIM ≠ FCOM)
   - Authority consistency checks
   - Deterministic revision resolution (latest effective revision)

5. **Synthesis (LLM‑owned)**  
   The LLM generates an answer **only after** safety and policy pass.

6. **Trace & Audit**  
   - Human‑readable explanation (`trace`)
   - Append‑only JSONL audit log (immutable)

---

## 🛡️ Safety Guarantees

This system explicitly prevents common RAG failure modes:

- ❌ Hallucinated procedures
- ❌ Cross‑manual synthesis
- ❌ Silent conflict resolution
- ❌ LLM‑driven policy decisions

Instead, it guarantees:

- ✅ Deterministic refusals when unsafe
- ✅ Explainable decision paths
- ✅ Authority‑aware answers
- ✅ Regulator‑ready audit logs

**If the system cannot answer safely, it refuses.**

---

## 🧪 Testing Strategy

The repository uses **golden tests** to verify end‑to‑end behavior.

### Golden Tests

- **Happy path** – safe auto‑resolution to latest revision
- **Refusal path** – conflicting revisions → deterministic refusal

These tests:
- Run without LangChain or OpenAI installed
- Use dependency injection and lazy loading
- Validate the *entire pipeline*, not isolated functions

Example:

```bash
pytest eval -v
```

Both positive and negative safety paths must pass for the build to be considered correct.

---

## 🗂️ Project Structure (Final)

```
aviation-ai-copilot/
├── app/
│   ├── api.py            # HTTP layer only
│   ├── rag_pipeline.py   # Orchestration spine
│   ├── intent.py         # Intent classification
│   ├── safety.py         # Evidence & refusal logic
│   ├── policy.py         # Authority & revision rules
│   ├── synthesis.py      # Prompting + LLM reasoning
│   ├── llm.py            # Thin LLM adapter (lazy)
│   ├── citations.py      # Source attribution
│   ├── trace.py          # Explainability + audit logs
│   └── schemas.py        # Typed response contracts
│
├── retrieval/
│   ├── index.py          # FAISS vector index
│   ├── ingest.py         # Offline ingestion
│   ├── chunking.py       # Document chunking
│   ├── filters.py        # Metadata filters
│   └── confidence.py     # Retrieval confidence signal
│
├── eval/
│   ├── test_golden_pipeline.py
│   └── test_refusal_conflict.py
│
├── audit_logs/
│   └── decisions.jsonl   # Append‑only audit trail
│
└── README.md
```
## 🎯 Intended Use

- Safety‑critical RAG research
- Regulated‑industry AI design patterns
- Portfolio / interview demonstration
- Reference architecture for agentic RAG systems

---

## 📄 Disclaimer

This project is for **educational and demonstration purposes only**.
It is **not certified** for operational aircraft maintenance use.

