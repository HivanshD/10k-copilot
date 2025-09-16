import os, json
from pathlib import Path
from typing import Dict, Tuple

DATA = Path(os.getenv("DATA_DIR", "../data")).resolve()

def ensure_company_dir(company: str, year: int) -> Path:
    d = DATA / company / str(year)
    d.mkdir(parents=True, exist_ok=True)
    return d

def paths(company: str, year: int) -> Dict[str, str]:
    d = ensure_company_dir(company, year)
    return {
        "dir": str(d),
        "pdf": str(d / "filing.pdf"),
        "chunks": str(d / "chunks.json"),
        "meta": str(d / "meta.json"),
        "faiss": str(d / "index.faiss"),
        "emb": str(d / "emb.npy"),
    }

def save_json(path: str, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f: json.dump(obj, f, indent=2)

def load_json(path: str):
    with open(path, "r", encoding="utf-8") as f: return json.load(f)
