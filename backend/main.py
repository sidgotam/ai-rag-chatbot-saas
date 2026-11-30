"""AI RAG Chatbot SaaS — FastAPI backend.

Endpoints:
  GET  /health                         health check
  POST /api/documents/upload           upload .txt/.md file -> chunked + stored
  GET  /api/documents                  list uploaded documents
  DELETE /api/documents/{id}           delete a document + its chunks
  POST /api/conversations              create a conversation
  GET  /api/conversations              list conversations (with messages)
  POST /api/conversations/{id}/chat    ask a question -> RAG retrieve + LLM answer, saved
Run:  uvicorn main:app --reload --port 8000   (from backend/)
Docs: http://localhost:8000/docs
"""
import os
from dotenv import load_dotenv
from fastapi import Depends, FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy.orm import Session

from database import Base, engine, get_db
from llm import generate_answer
from models import Chunk, Conversation, Document, Message
from rag import chunk_text, retrieve

load_dotenv()
Base.metadata.create_all(bind=engine)

app = FastAPI(title="AI RAG Chatbot SaaS", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "http://localhost:5173").split(","),
    allow_credentials=True, allow_methods=["*"], allow_headers=["*"],
)

class ChatRequest(BaseModel):
    question: str

class ConversationCreate(BaseModel):
    title: str = "New chat"

@app.get("/health")
def health():
    return {"status": "ok", "provider": os.getenv("LLM_PROVIDER", "fallback")}

@app.post("/api/documents/upload", status_code=201)
async def upload_document(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename.lower().endswith((".txt", ".md")):
        raise HTTPException(400, "Only .txt / .md files are supported in this demo")
    content = (await file.read()).decode("utf-8", errors="ignore")
    if not content.strip():
        raise HTTPException(400, "Uploaded file is empty")
    doc = Document(filename=file.filename, content=content)
    db.add(doc); db.flush()
    for i, piece in enumerate(chunk_text(content)):
        db.add(Chunk(document_id=doc.id, text=piece, chunk_index=i))
    db.commit()
    return {"id": doc.id, "filename": doc.filename, "chunks": len(chunk_text(content))}

@app.get("/api/documents")
def list_documents(db: Session = Depends(get_db)):
    docs = db.query(Document).order_by(Document.created_at.desc()).all()
    return [{"id": d.id, "filename": d.filename, "created_at": str(d.created_at)} for d in docs]

@app.delete("/api/documents/{doc_id}")
def delete_document(doc_id: int, db: Session = Depends(get_db)):
    doc = db.query(Document).filter(Document.id == doc_id).first()
    if not doc:
        raise HTTPException(404, "Document not found")
    db.delete(doc); db.commit()
    return {"deleted": doc_id}

@app.post("/api/conversations", status_code=201)
def create_conversation(payload: ConversationCreate, db: Session = Depends(get_db)):
    conv = Conversation(title=payload.title)
    db.add(conv); db.commit(); db.refresh(conv)
    return {"id": conv.id, "title": conv.title}

@app.get("/api/conversations")
def list_conversations(db: Session = Depends(get_db)):
    out = []
    for c in db.query(Conversation).order_by(Conversation.created_at.desc()).all():
        out.append({"id": c.id, "title": c.title,
                    "messages": [{"role": m.role, "content": m.content, "sources": m.sources}
                                 for m in c.messages]})
    return out

@app.post("/api/conversations/{conv_id}/chat")
async def chat(conv_id: int, payload: ChatRequest, db: Session = Depends(get_db)):
    conv = db.query(Conversation).filter(Conversation.id == conv_id).first()
    if not conv:
        raise HTTPException(404, "Conversation not found")
    if not payload.question.strip():
        raise HTTPException(400, "Question is empty")
    chunks = db.query(Chunk).join(Document).all()
    pool = [{"id": ch.id, "text": ch.text, "filename": ch.document.filename} for ch in chunks]
    top = retrieve(payload.question, pool, top_k=3)
    answer = await generate_answer(payload.question, top)
    db.add(Message(conversation_id=conv.id, role="user", content=payload.question))
    db.add(Message(conversation_id=conv.id, role="assistant", content=answer,
                   sources=",".join(str(c["id"]) for c in top)))
    db.commit()
    return {"answer": answer, "sources": [{"filename": c["filename"], "text": c["text"][:300]} for c in top]}
