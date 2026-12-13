# Product Description Agent (FastAPI + LangGraph)

```
basic -> (features | audience | seo) -> marketing -> final -> evaluate <-> improve
```

## Layout

```
app/
  main.py          FastAPI app
  config.py        environment settings
  llm.py           OpenRouter chat model
  schemas.py       request and response models
  api/routes.py    endpoints
  agent/state.py   graph state
  agent/nodes.py   node functions
  agent/graph.py   graph wiring
tests/test_api.py  tests with a fake model
```

## 1. Set up keys

Run every command from inside the `product-agent` folder.

macOS / Linux:

    cp .env.example .env

Windows (PowerShell):

    Copy-Item .env.example .env

Open `.env` and paste your OpenRouter and LangSmith keys (no quotes needed).

## 2a. Run with Docker Compose

Start Docker Desktop (or the Docker service), then:

    docker compose up --build -d
    docker compose ps
    docker compose logs -f api     # Ctrl+C stops following, not the app

Stop it with `docker compose down`. After editing code or `.env`, run
`docker compose up --build -d` again.

## 2b. Or run without Docker (Python 3.10+)

macOS / Linux:

    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    uvicorn app.main:app --reload

Windows (PowerShell):

    py -m venv .venv
    .venv\Scripts\Activate.ps1
    pip install -r requirements.txt
    uvicorn app.main:app --reload

## 3. Try it

Interactive docs: http://localhost:8000/docs

macOS / Linux:

    curl http://localhost:8000/health

    curl -X POST http://localhost:8000/api/v1/descriptions \
      -H "Content-Type: application/json" \
      -d '{"product_name": "Smart Water Bottle"}'

Windows (PowerShell):

    Invoke-RestMethod http://localhost:8000/health

    Invoke-RestMethod -Method Post -Uri http://localhost:8000/api/v1/descriptions -ContentType "application/json" -Body '{"product_name": "Smart Water Bottle"}'

A request makes at least 6 model calls, so give it some seconds.

## 4. Run the tests

With the virtual environment active:

    pip install -r requirements-dev.txt
    python -m pytest -q

## Troubleshooting

| Symptom | Fix |
|---|---|
| `.env` not found on `docker compose up` | Do step 1 |
| 503 "OPENROUTER_API_KEY is not set" | Add the key to `.env`, restart |
| 502 `AuthenticationError` | The OpenRouter key is wrong |
| 502 with another error | Check credits, model name and logs |
| Port 8000 in use | Compose: use `"127.0.0.1:8001:8000"`. Uvicorn: add `--port 8001` |
| No LangSmith traces | Check the key and `LANGSMITH_TRACING=true` (EU accounts also need `LANGSMITH_ENDPOINT=https://eu.api.smith.langchain.com`) |
| PowerShell blocks `Activate.ps1` | `Set-ExecutionPolicy -Scope Process RemoteSigned` |

## Changes from the notebook

- Keys come from `.env` instead of `getpass` prompts.
- The improve loop stops after `MAX_IMPROVEMENTS` (3). The notebook had no cap of its own.
- `LLM_MAX_TOKENS` is 800, not 300, because 300 cut the output off mid-sentence.
- Unused packages (wikipedia, google-search-results, langchain-experimental,
  langchain-community) are dropped.
- The quality score is still random, as in the notebook, so it does not judge the text.
