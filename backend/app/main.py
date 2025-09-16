import os, io, json
from typing import List, Optional
from fastapi import FastAPI, UploadFile, File, Form, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from apscheduler.schedulers.background import BackgroundScheduler

from .ingest import ingest_pdf
from .search import search, answer_extractive
from .risks import semantic_diff
from .store import paths

app = FastAPI(title="10K Copilot API", version="0.2.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

metrics = {"ingested_docs": 0, "queries_total": 0, "avg_latency_ms": 0.0, "answers_with_citations": 0}

class AskReq(BaseModel):
    question: str
    company: str
    year: int
    k: int = 5

@app.post("/ingest/pdf")
async def ingest_pdf_upload(company: str = Form(...), year: int = Form(...), file: UploadFile = File(...)):
    tmp = f"/tmp/{file.filename}"
    with open(tmp, "wb") as f:
        f.write(await file.read())
    res = ingest_pdf(company, year, tmp)
    metrics["ingested_docs"] += 1
    return res

@app.post("/ask")
async def ask(req: AskReq):
    res = search(req.company, req.year, req.question, req.k)
    answer = answer_extractive(res)
    metrics["queries_total"] += 1
    # citations
    citations = [{"page": r["page"], "snippet": r["text"][:200]} for r in res]
    if citations: metrics["answers_with_citations"] += 1
    return {"answer": answer, "citations": citations}

@app.get("/risks/new")
async def risks_new(company: str, year: int, threshold: float = 0.72):
    res = semantic_diff(company, year, threshold_new=threshold)
    return {"company": company, "year": year, "new_risks": res}

@app.get("/metrics")
async def get_metrics():
    return metrics

# simple scheduled task stub (runs every night at 2:00)
def nightly_job():
    # placeholder: in real use, re-fetch new filings and ingest
    pass

scheduler = BackgroundScheduler()
scheduler.add_job(nightly_job, "cron", hour=2, minute=0)
scheduler.start()

@app.get("/healthz")
async def healthz():
    return {"ok": True}
