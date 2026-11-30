"""LLM provider abstraction — Gemini / OpenAI / offline fallback.

Fallback mode (no API key) answers extractively from retrieved RAG chunks,
so the demo works out of the box. With a key set, the same prompt is sent
to Gemini or OpenAI and the answer is grounded in the same retrieved context.
"""
import os
import httpx

PROVIDER = os.getenv("LLM_PROVIDER", "fallback").lower()

async def generate_answer(question: str, context_chunks) -> str:
    context = "\n\n".join(f"[{c.get('filename','doc')}] {c['text']}" for c in context_chunks)
    if not context_chunks:
        return ("I couldn't find anything about that in the uploaded documents. "
                "Upload a document (FAQ, policy, product guide) first, then ask again.")
    if PROVIDER == "gemini" and os.getenv("GEMINI_API_KEY"):
        return await _gemini(question, context)
    if PROVIDER == "openai" and os.getenv("OPENAI_API_KEY"):
        return await _openai(question, context)
    # Offline fallback: extractive answer from the best chunk.
    best = context_chunks[0]["text"]
    return (f"Based on the uploaded documents:\n\n{best}\n\n"
            f"(Demo mode — no LLM key set. Set LLM_PROVIDER=gemini/openai + an API key "
            f"in .env for a generated answer.)")

async def _gemini(question, context):
    model = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    payload = {"contents": [{"parts": [{"text": f"Answer using only this context:\n{context}\n\nQuestion: {question}"}]}]}
    async with httpx.AsyncClient(timeout=60) as client:
        r = await client.post(url, params={"key": os.getenv("GEMINI_API_KEY")}, json=payload)
        r.raise_for_status()
        return r.json()["candidates"][0]["content"]["parts"][0]["text"]

async def _openai(question, context):
    url = "https://api.openai.com/v1/chat/completions"
    payload = {
        "model": os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        "messages": [
            {"role": "system", "content": "Answer using only the provided context. If it is not in the context, say so."},
            {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"},
        ],
    }
    headers = {"Authorization": f"Bearer {os.getenv('OPENAI_API_KEY')}"}
    async with httpx.AsyncClient(timeout=60) as client:
        r = await client.post(url, json=payload, headers=headers)
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"]
