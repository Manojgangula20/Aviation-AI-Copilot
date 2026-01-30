## 🚀 Running the Aviation AI Copilot

## This document describes how to run the system locally.


### 1. Create & activate virtual environment
```bash
python -m venv venv
source venv/bin/activate   # macOS / Linux
venv\Scripts\activate      # Windows
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Build the Retrieval Index
```bash
python build_index.py
```

### 4. Start the API
```bash
uvicorn app.api:app --reload
```
### 5. 🔍 Example Queries

### Safe maintenance query
```bash
curl -X POST -G "http://127.0.0.1:8000/ask"   --data-urlencode "question=Operational check for A320 hydraulic yellow system"
```

### Cross-manual conflict (expected refusal)
```bash
curl -X POST -G "http://127.0.0.1:8000/ask"   --data-urlencode "question=Hydraulic Yellow System fault isolation"
```

### 6. Running Tests
```bash
pytest eval -v
```

### 7. Notes
- LLM optional
- Works without OpenAI for tests
---