import os, io, json, faiss, pdfplumber, numpy as np
from typing import List, Dict, Tuple
from sentence_transformers import SentenceTransformer
from .store import paths, save_json
from .utils import clean_text, split_into_paragraphs

EMB_MODEL = os.getenv("EMB_MODEL", "sentence-transformers/all-MiniLM-L6-v2")

def extract_pages(pdf_path: str) -> List[Tuple[int,str]]:
    pages = []
    with pdfplumber.open(pdf_path) as pdf:
        for i, p in enumerate(pdf.pages, start=1):
            txt = p.extract_text() or ""
            pages.append((i, txt))
    return pages

def chunk_pages(pages: List[Tuple[int,str]], max_chars: int = 1200, overlap: int = 100) -> List[Dict]:
    chunks = []
    for page_no, text in pages:
        text = clean_text(text)
        if not text: continue
        paras = split_into_paragraphs(text)
        for para in paras:
            if len(para) <= max_chars:
                chunks.append({"page": page_no, "text": para})
            else:
                # sliding window
                start = 0
                while start < len(para):
                    end = min(len(para), start + max_chars)
                    chunk = para[start:end]
                    chunks.append({"page": page_no, "text": chunk})
                    if end == len(para): break
                    start = end - overlap
    return chunks

def embed_chunks(chunks: List[Dict]) -> np.ndarray:
    model = SentenceTransformer(EMB_MODEL)
    texts = [c["text"] for c in chunks]
    X = model.encode(texts, convert_to_numpy=True, normalize_embeddings=True)
    return X

def build_faiss(X: np.ndarray) -> faiss.IndexFlatIP:
    index = faiss.IndexFlatIP(X.shape[1])
    index.add(X)
    return index

def ingest_pdf(company: str, year: int, pdf_path: str):
    p = paths(company, year)
    os.makedirs(os.path.dirname(p["pdf"]), exist_ok=True)
    # Copy pdf
    import shutil; shutil.copyfile(pdf_path, p["pdf"])

    pages = extract_pages(p["pdf"])
    chunks = chunk_pages(pages)
    X = embed_chunks(chunks)
    index = build_faiss(X)

    # persist
    faiss.write_index(index, p["faiss"])
    np.save(p["emb"], X)
    save_json(p["chunks"], chunks)
    save_json(p["meta"], {"company": company, "year": year, "n_chunks": len(chunks)})
    return {"company": company, "year": year, "chunks": len(chunks)}
