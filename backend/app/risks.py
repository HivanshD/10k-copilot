import os, re, faiss, numpy as np
from typing import List, Dict
from sentence_transformers import SentenceTransformer, util
from .store import paths, load_json
from .utils import clean_text

EMB_MODEL = os.getenv("EMB_MODEL", "sentence-transformers/all-MiniLM-L6-v2")

def extract_item_1a(chunks: List[Dict]) -> List[Dict]:
    # Very light heuristic: include chunks that mention 'risk factor' or are between 'Item 1A' and 'Item 1B'
    out = []
    in_section = False
    for ch in chunks:
        txt = ch["text"]
        if re.search(r"item\s*1a\.?\s*risk", txt, flags=re.I):
            in_section = True
        if in_section:
            out.append(ch)
        if in_section and re.search(r"item\s*1b\b", txt, flags=re.I):
            break
    # fallback: filter by keyword if no clear section
    if not out:
        out = [c for c in chunks if re.search(r"risk|uncertain|exposure|volatility", c["text"], flags=re.I)]
    return out

def semantic_diff(company: str, year: int, threshold_new: float = 0.72) -> List[Dict]:
    from_year = year - 1
    p_new = paths(company, year); p_old = paths(company, from_year)
    new_chunks = load_json(p_new["chunks"]); old_chunks = load_json(p_old["chunks"])

    new_risks = extract_item_1a(new_chunks)
    old_risks = extract_item_1a(old_chunks)

    model = SentenceTransformer(EMB_MODEL)
    new_texts = [c["text"] for c in new_risks]
    old_texts = [c["text"] for c in old_risks]
    if not new_texts or not old_texts:
        return []

    A = model.encode(new_texts, convert_to_tensor=True, normalize_embeddings=True)
    B = model.encode(old_texts, convert_to_tensor=True, normalize_embeddings=True)

    sim = util.cos_sim(A, B).cpu().numpy()  # shape [len(A), len(B)]
    results = []
    for i, row in enumerate(sim):
        best = float(row.max()) if row.size else 0.0
        if best < threshold_new:
            ch = new_risks[i]
            results.append({"page": ch["page"], "text": ch["text"], "similarity": best})
    return results
