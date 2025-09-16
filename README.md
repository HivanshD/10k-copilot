# 10K Copilot — Ask 10‑Ks simple questions & spot **new risks**

**What it is:** a small tool that helps you read SEC 10‑K filings faster.  
Upload a PDF, ask a question in plain English, and get an answer **with page‑level citations**.  
Compare this year’s filing to last year and see **newly introduced risk statements** called out for you.

> This is a demo/learning project — not investment advice or a replacement for professional analysis.

---

## What you can do in 2 minutes

1. **Start the app**
   ```bash
   docker compose up --build
   # UI → http://localhost:5173   |   API docs → http://localhost:8000/docs
   ```

2. **Load the sample filings** (ACME 2023 & 2024 are included so you can try it right away).  
   In the UI, click **Upload 10‑K PDF**, pick the files in `sample_filings`, and submit.

3. **Ask a question**
   - Example: *“What are the main supply‑chain risks?”*  
   - The app returns a short answer and **citations** (file page and snippet) so you can jump to the source.

4. **Find “new risks” vs last year**
   - Open the **New risks** panel, select company **ACME**, year **2024** → you’ll see sentences that **weren’t in 2023**, like
     “*Introduction of new AI regulations may restrict certain data processing activities*”.

---

## Why this matters (impact)

- **Faster scanning:** jump straight to the most relevant pages instead of reading 100+ pages line‑by‑line.  
- **Trust, not vibes:** answers come with **citations**, so you always see where the claim came from.  
- **What changed?** The **New Risk** detector highlights fresh risks that didn’t appear in the prior year’s filing.  
- **Portable:** runs locally with Docker; no external services required by default.

---

## Screens you’ll use

- **Q&A** — textbox for your question, results with **page tags** and snippets.  
- **New risks** — list of new/changed risk sentences (Item 1A), each with a page tag.  
- **Upload** — drag‑and‑drop a new 10‑K PDF (choose company + year).

> Tip: Keep your real filings in `data/<Company>/<Year>/filing.pdf` once ingested; the app will reuse them on restart.

---

## Quick setup (without Docker)

```bash
# Backend
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Ingest the included sample PDFs
python -m app.ingest --company ACME --year 2023 --pdf ../sample_filings/ACME_2023.pdf
python -m app.ingest --company ACME --year 2024 --pdf ../sample_filings/ACME_2024.pdf

# Run API
uvicorn app.main:app --reload  # http://localhost:8000/docs

# Frontend
cd ../frontend
npm i
npm run dev  # http://localhost:5173
```

---

## How it works (plain English)

- **Ingest:** The API reads each PDF, slices it into readable chunks, and turns each chunk into a compact vector (“embedding”).  
- **Search:** When you ask a question, it finds the **most similar chunks** and shows them back as **citations**.  
- **Answer:** By default, it stitches the top snippets into a concise, **extractive** answer (no hallucinations).  
- **New risks:** It compares **Item 1A (Risk Factors)** across two years. If a sentence in the new year doesn’t match anything similar in the old one, it’s flagged as **new**.

> You can point it at real 10‑Ks anytime — just upload the PDFs via the UI or `POST /ingest/pdf`.

---

## Features at a glance

- ✅ **Q&A with citations** (page + snippet)  
- ✅ **New‑risk radar** (2024 vs 2023, etc.)  
- ✅ **Local‑only by default** (no external APIs needed)  
- ✅ **React UI** (upload, ask, review)  
- ✅ **FastAPI** endpoints with docs at `/docs`  
- ✅ **Docker Compose** & **CI** workflow

**Optional:** If you set `OPENAI_API_KEY`, you can swap the answer step for a short, fluent summary — still backed by the same citations.

---

## API you might call

- `POST /ingest/pdf` — multipart upload with `company`, `year`, `file` (PDF)  
- `POST /ask` — `{ "question": "...", "company": "ACME", "year": 2024, "k": 5 }` → `answer` + `citations[]`  
- `GET /risks/new?company=ACME&year=2024` → `new_risks[]` (page + text)  
- `GET /metrics` — simple counters (ingestions, queries, etc.)

Open the interactive docs at **`http://localhost:8000/docs`**.

---

## Data & limitations

- **Sample PDFs:** The included **ACME** filings are tiny synthetic documents to demonstrate features. Use real SEC filings for real analysis.  
- **Scope:** Designed for **10‑K** (especially Item 1A). It’ll still ingest other docs, but risk detection rules are tuned for 10‑Ks.  
- **Accuracy:** Extractive answers only repeat content they find; they’re not advice. Always read the cited pages yourself.

---

## Tech peek (just one paragraph)

- Embeddings with **sentence‑transformers (MiniLM)** and a **FAISS** vector index on disk.  
- PDF parsing via **pdfplumber**.  
- **FastAPI** for endpoints, **React** for UI.  
- Simple job scheduler (stub) if you want to fetch new filings nightly.

---

## Contributing / customizing

- Replace or add your own filings via the **Upload** panel.  
- Tweak chunk size or matching thresholds in `backend/app/*.py`.  
- Wire in an **EDGAR fetcher** (by CIK/ticker) if you want automatic downloads.

---

## License & disclaimer

This repository is intended for education and demonstration. It should not be used to make investment decisions.
