import re, time
from typing import List, Tuple

def clean_text(t: str) -> str:
    t = re.sub(r'\s+', ' ', t).strip()
    return t

def split_into_paragraphs(text: str, min_len: int = 200) -> List[str]:
    paras = [p.strip() for p in re.split(r'\n{2,}', text) if p.strip()]
    out = []
    cur = ""
    for p in paras:
        if len(p) < min_len:
            cur = (cur + " " + p).strip()
            continue
        if cur: out.append(cur); cur = ""
        out.append(p)
    if cur: out.append(cur)
    return out

class Timer:
    def __enter__(self):
        self.t0 = time.time(); return self
    def __exit__(self, *exc):
        self.ms = (time.time() - self.t0) * 1000.0
