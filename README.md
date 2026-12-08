# DocFlow AI v2
Independent portfolio prototype for synthetic enterprise document workflows. Not a production system or verified employer assignment.

## Windows setup (Command Prompt)
Extract the ZIP into Downloads, open the inner docflow-ai-v2 folder containing requirements.txt, press Ctrl+L, type cmd and press Enter. Stop v1 with Ctrl+C or use port 8001.

```cmd
py -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python -m uvicorn backend.main:app --port 8001
```
Open http://127.0.0.1:8001. Select accounting, local mode and both files from samples/accounting. Process, inspect trace, approve. Repeat with only invoice and request changes. Local mode uses regex extraction and bag-of-words cosine retrieval, not semantic AI.

## Optional AI mode
In Command Prompt, stop server, set `OPENAI_API_KEY` to your own API key using `set OPENAI_API_KEY=your-key` (never share it), then restart server. Choose OpenAI mode. API usage is billed separately; synthetic document text is transmitted to OpenAI. Optional `OPENAI_MODEL` defaults to gpt-4o-mini. Embeddings use text-embedding-3-small. No automatic fallback on API failures. Never commit keys.

## Architecture
Static HTML/CSS/JS dashboard -> FastAPI -> LangGraph conditional workflow -> SQLite (optional PostgreSQL). Extract -> validate -> retrieve policy -> draft remediation only if issues -> human review. Local fallback executes equivalent steps if LangGraph is absent. OpenAI extraction checks that returned field values occur in the source, but this does not guarantee correctness. Retrieval ranks four synthetic policy chunks using cosine similarity; no persistent vector DB. Drafts are templates, never sent. Timings are recorded per stage. Approval is blocked when issues exist. All decisions require human review.

## Tests
`python -m pytest -q` from project root. Tests cover local workflows and API behavior. Live API, LangGraph, PostgreSQL and browser rendering require separate verification. Docker configuration inherited from v1; not tested. No public deployment, authentication, OCR, production security or real regulatory policy. Do not expose publicly or upload real documents. No React in v2: dependency-free frontend chosen for reliable local setup.

## Interview talking points
Explain conditional routing, structured extraction vs deterministic validation, cosine similarity, prompt injection risks, evidence checks, latency and cost, human review and how to add authentication, robust evaluations and a vector database. Describe AI-assisted development accurately. Demonstrate clean and missing-document cases; do not claim production experience from this prototype.
