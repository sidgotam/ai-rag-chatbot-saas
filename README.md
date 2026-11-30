# AI RAG Chatbot SaaS

A full-stack chatbot that answers questions **grounded in your own documents** (FAQ / RAG).
Upload a `.txt` / `.md` file, ask a question, and get an answer with sources — no hallucinated
guessing from thin air.

![Stack](https://img.shields.io/badge/FastAPI-009688?logo=fastapi) ![React](https://img.shields.io/badge/React-61DAFB?logo=react) ![SQLite/Postgres](https://img.shields.io/badge/Postgres-4169E1?logo=postgresql)

## What it proves (for jobs / freelance)
- **AI / chatbot roles & the $1,200 Upwork chatbot MVP job** (Python, FastAPI, OpenAI, Supabase):
  RAG retrieval, LLM provider abstraction (Gemini / OpenAI / offline fallback), chat history.
- **Full-stack API work:** REST APIs, file upload + chunking, SQLAlchemy models, CORS, Swagger docs.
- **Production-ready thinking:** Postgres/Supabase via `DATABASE_URL`, Docker, `.env` config, no secrets in code.

## Features
- Upload documents → auto-chunked and stored (SQLite locally, Postgres in production)
- RAG retrieval (transparent keyword/TF ranking — swap in pgvector for semantic search)
- Chat with sources cited per answer; conversation history persisted
- LLM providers: `fallback` (works with no key — extractive demo answer), `gemini`, `openai`
- React frontend: upload, new chat, conversation picker, source display
- FastAPI Swagger docs at `/docs`

## Stack
Backend: Python 3.12, FastAPI, SQLAlchemy, httpx · Frontend: React 18 + Vite
DB: SQLite (demo) / PostgreSQL (set `DATABASE_URL`, e.g. Supabase)

## Run locally
```bash
# Backend
cd backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # optionally set GEMINI_API_KEY / OPENAI_API_KEY
uvicorn main:app --reload --port 8000
# Frontend (new terminal)
cd frontend
npm install
npm run dev   # http://localhost:5173
```
Try it: upload `backend/sample-faq.txt`, then ask **"What is the refund policy?"**

## API
| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Health check |
| POST | `/api/documents/upload` | Upload .txt/.md |
| GET | `/api/documents` | List documents |
| DELETE | `/api/documents/{id}` | Delete document |
| POST | `/api/conversations` | New conversation |
| GET | `/api/conversations` | List conversations + messages |
| POST | `/api/conversations/{id}/chat` | Ask a question (RAG + LLM) |

## Deploy
- Backend: `docker build -t rag-chatbot . && docker run -p 8000:8000 --env-file backend/.env rag-chatbot`,
  or Render/Railway with `DATABASE_URL` set to Supabase Postgres.
- Frontend: Vercel — set `VITE_API_URL` to your backend URL.

## Roadmap
- [ ] pgvector embeddings for semantic retrieval
- [ ] PDF upload, user accounts + per-user documents
- [ ] Streaming responses

## License
MIT — see `LICENSE`.
