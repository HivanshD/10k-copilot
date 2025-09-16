import os, faiss, numpy as np
from typing import List, Dict, Tuple
from sentence_transformers import SentenceTransformer
from .store import paths, load_json
from .utils import Timer

EMB_MODEL = os.getenv("EMB_MODEL", "sentence-transformers/all-MiniLM-L6-v2")

def load_index(company: str, year: int):
    p = paths(company, year)
    index = faiss.read_index(p["faiss"])
    chunks = load_json(p["chunks"])
    return index, chunks

def encode_query(q: str):
    model = SentenceTransformer(EMB_MODEL)
    return model.encode([q], convert_to_numpy=True, normalize_embeddings=True)

def search(company: str, year: int, q: str, k: int = 5) -> List[Dict]:
    index, chunks = load_index(company, year)
    v = encode_query(q)
    with Timer() as t:
        D, I = index.search(v, k)
    results = []
    for score, idx in zip(D[0], I[0]):
        ch = chunks[int(idx)]
        results.append({"score": float(score), "page": ch["page"], "text": ch["text"]})
    return results

def answer_extractive(results: List[Dict], max_sentences: int = 5) -> str:
    # pick top snippets and stitch; naive but deterministic
    sents = []
    for r in results:
        sents.append(r["text"])
        if len(sents) >= max_sentences: break
    return " ".join(sents)
