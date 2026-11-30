"""Lightweight, dependency-free RAG.

Chunks uploaded text, scores chunks by word overlap with the question
(a transparent TF-style ranker — no embedding service needed for the demo),
and returns the top chunks as context. Swap `retrieve()` for a vector
store (pgvector / Supabase) when you need semantic search at scale.
"""
import re
from collections import Counter

STOPWORDS = set("a an the is are was were be been to of in on for and or with you your what how when where why can could should would do does did i me my we our this that it its as at by from".split())

def tokenize(text: str):
    return [w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOPWORDS]

def chunk_text(text: str, size: int = 800, overlap: int = 100):
    chunks, start = [], 0
    while start < len(text):
        end = min(start + size, len(text))
        # break on a sentence/space boundary when possible
        if end < len(text):
            cut = text.rfind(" ", start + size // 2, end)
            if cut > start:
                end = cut
        piece = text[start:end].strip()
        if piece:
            chunks.append(piece)
        start = max(end - overlap, start + 1) if end < len(text) else len(text)
    return chunks or [text]

def retrieve(query: str, chunks, top_k: int = 3):
    """chunks: list of dicts {id, text, filename}. Returns top_k by overlap score."""
    q = Counter(tokenize(query))
    if not q:
        return []
    scored = []
    for c in chunks:
        words = Counter(tokenize(c["text"]))
        score = sum(q[w] * words[w] for w in q)
        if score:
            scored.append((score, c))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [c for _, c in scored[:top_k]]
