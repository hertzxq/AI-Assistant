# AI Assistant for SaaS Support

A FastAPI prototype that answers product questions from a knowledge base, looks up demo billing details, and records support tickets. It demonstrates three ways to handle the same support request: a direct RAG pipeline, an assistant with tools, and an explicit routing workflow.

| Endpoint | What to try |
| --- | --- |
| `POST /ask` | Ask how to reset a password. Inspect the answer, source chunk IDs, and escalation flag. |
| `POST /ask/stream` | Receive the answer over Server-Sent Events. |
| `POST /agent` | Reuse a `thread_id` across turns. Ask about a subscription or request a support ticket. |
| `POST /workflow` | Compare how LangGraph routes a product question and a billing question. |

Markdown from [the demo knowledge base](data/docs/) is split into chunks and embedded with Gemini. PostgreSQL stores the vectors, and pgvector searches them by cosine distance using an HNSW index. The agent stores tickets in PostgreSQL and keeps conversation state in process memory. Billing tools use demo data.

## Run locally

Requires Python 3.12, Docker Compose, and a Gemini API key.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Create `.env` in the repository root.

```dotenv
CHAT_MODEL_API_KEY=your_gemini_api_key
CHAT_MODEL=gemini-3.6-flash
EMBEDDING_MODEL=google_genai:gemini-embedding-001
DATABASE_URL=postgresql+psycopg://course:course@127.0.0.1:55432/ai_course
```

```bash
docker compose up -d db
```

Once PostgreSQL is accepting connections, enable pgvector, apply the migrations, and index the sample documents once.

```bash
docker compose exec -T db psql -v ON_ERROR_STOP=1 -U course -d ai_course \
  -c 'CREATE EXTENSION IF NOT EXISTS vector;'
alembic upgrade head
python -m scripts.index_documents
python -m uvicorn app.main:app --reload
```

```bash
curl -fsS http://127.0.0.1:8000/ask \
  -H 'Content-Type: application/json' \
  -d '{"question":"Как сбросить пароль?"}'
```

Explore all four endpoints in [Swagger UI](http://127.0.0.1:8000/docs). Reindexing the same documents appends duplicate chunks.

## Code to explore

- [Retrieval](app/repositories/chunks.py) and [indexing](scripts/index_documents.py)
- [Agent tools](app/ai/agent.py) and [routing graph](app/ai/workflow.py)
- [Streaming and API responses](app/api/ask.py)
