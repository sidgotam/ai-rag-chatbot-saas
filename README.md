# AI RAG Chatbot SaaS

> A full-stack AI chatbot that answers questions **grounded in your own documents** — not from thin air.
> Upload a document, ask a question, and get an answer **with the exact sources it came from**.

![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-61DAFB?logo=react&logoColor=black)
![Vite](https://img.shields.io/badge/Vite-646CFF?logo=vite&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?logo=postgresql&logoColor=white)
![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)

**Built by [Siddhartha Kumar](https://github.com/sidgotam)** — B.Tech (IT), GATE 2026 Qualified (CS & IT) · Full-Stack Developer (React, Node.js, Python)

## What is this?

Most chatbots hallucinate. This one doesn't — at least, not about your documents.

You upload a `.txt` / `.md` file (an FAQ, a policy doc, a help guide), the app chunks and indexes it, and when you ask a question it:

1. **Retrieves** the most relevant chunks from your documents (RAG)
2. **Answers** using only that retrieved context, via Gemini, OpenAI, or an offline extractive fallback
3. **Cites its sources** — every answer shows which document and chunk it came from

No API key? No problem — the offline fallback still gives you a grounded, extractive answer from your own files.

## Demo (30 seconds)

```bash
# 1. Start the backend (http://localhost:8000)
cd backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000

# 2. Start the frontend (http://localhost:5173)
cd frontend
npm install
npm run dev
```

Then upload `backend/sample-faq.txt` and ask: **"What is the refund policy?"**
You will get the refund answer, with the source chunk shown underneath.

API docs (Swagger): `http://localhost:8000/docs`

## Features

- 📄 **Document upload** — `.txt` / `.md` files, auto-chunked and stored
- 🔍 **RAG retrieval** — transparent keyword/TF ranking (swap in pgvector for semantic search)
- 💬 **Chat with sources** — every answer cites its source documents
- 🧠 **LLM provider abstraction** — `fallback` (no key needed), `gemini`, `openai`
- 🗂️ **Conversation history** — conversations and messages persisted in the database
- 🎨 **React frontend** — upload, new chat, conversation picker, source display
- 🐳 **Docker-ready** — one `Dockerfile` for the backend

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.12, FastAPI, SQLAlchemy, httpx |
| Frontend | React 18, Vite, JavaScript |
| Database | SQLite (local demo) / PostgreSQL via `DATABASE_URL` (Supabase-ready) |
| AI | Google Gemini API, OpenAI API, offline extractive fallback |
| DevOps | Docker, `.env` config, GitHub Actions-ready |

## API

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/health` | Health check |
| `POST` | `/api/documents/upload` | Upload a `.txt` / `.md` document |
| `GET` | `/api/documents` | List uploaded documents |
| `DELETE` | `/api/documents/{id}` | Delete a document |
| `POST` | `/api/conversations` | Start a new conversation |
| `GET` | `/api/conversations` | List conversations with messages |
| `POST` | `/api/conversations/{id}/chat` | Ask a question (RAG + LLM) |

## Project Structure

```
ai-rag-chatbot-saas/
├── backend/            # FastAPI app — RAG, LLM providers, REST API
│   ├── main.py         # API routes
│   ├── rag.py          # Chunking + retrieval
│   ├── llm.py          # Gemini / OpenAI / fallback providers
│   ├── models.py       # SQLAlchemy models
│   └── sample-faq.txt  # Try-it-now sample document
├── frontend/           # React + Vite app — upload, chat, sources
│   └── src/
├── Dockerfile
└── README.md
```

## Configuration

Copy the example env file and add keys only if you want them — the app works without any key:

```bash
cp backend/.env.example backend/.env
# Optional:
# GEMINI_API_KEY=...
# OPENAI_API_KEY=...
# DATABASE_URL=postgresql://...   # Supabase Postgres in production
```

## Deploy

- **Backend:** `docker build -t rag-chatbot . && docker run -p 8000:8000 --env-file backend/.env rag-chatbot`, or Render / Railway with `DATABASE_URL` set to Supabase Postgres.
- **Frontend:** Vercel — set `VITE_API_URL` to your backend URL.

## Why this project matters

This is the exact stack real chatbot-MVP jobs ask for: **Python, FastAPI, RAG, OpenAI / Gemini, Supabase / Postgres, React** — file upload, retrieval with sources, chat history, and a production-ready deployment story, in one small, readable codebase.

## Roadmap

- [ ] pgvector embeddings for semantic retrieval
- [ ] PDF upload, user accounts + per-user documents
- [ ] Streaming responses

## Author

**Siddhartha Kumar** — Full-Stack Web Developer
- GitHub: https://github.com/sidgotam
- LinkedIn: https://www.linkedin.com/in/sidgautam04
- Email: siddharthakumar109@gmail.com

## License

MIT — see `LICENSE`.
