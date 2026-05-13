# Open Company Monitor

Open Company Monitor is a small open-source toolkit for company document analysis. It helps users inspect lawfully accessible or user-provided company documents, extract basic financial indicators, and generate a cautious risk summary.

The project is intentionally modest in scope. Version 0.1 does not scrape registers, does not build a mass database, and does not provide legal or investment advice.

## What This Is

- A local FastAPI backend for company lookup, document upload, extraction, and simple risk analysis.
- A lightweight HTML/CSS/JavaScript frontend with no build step.
- A demo-first architecture that can later support lawful source adapters.
- A transparent starting point for analysing annual report excerpts, register-style metadata, and user-provided documents.

## What This Is Not

- Not a scraper.
- Not a tool for bypassing login, fee, captcha, robots, or access-control systems.
- Not a complete commercial register mirror or mass data repository.
- Not a legal, accounting, audit, credit, or investment advisory product.
- Not a substitute for professional review of original documents and source terms.

## Features v0.1

- Local demo company search.
- Company detail endpoint backed by demo JSON data.
- Upload support for `.txt`, `.pdf`, `.html`, and `.json` files.
- Optional PDF text extraction using PyMuPDF.
- Heuristic extraction of selected financial and warning indicators.
- Simple green/yellow/red risk analysis with signals and limitations.
- Single-page frontend for search, upload, extraction, and risk display.

## Architecture

Open Company Monitor is split into a backend, a static frontend, and documentation.

- `backend/app/main.py` starts the FastAPI application.
- `backend/app/routers/` contains API routes for companies, documents, and analysis.
- `backend/app/services/` contains modular logic for demo search, parsing, risk analysis, and source metadata.
- `backend/app/models/` contains Pydantic models used by API responses and analysis.
- `frontend/` contains a static browser UI that talks to `http://127.0.0.1:8010`.
- `docs/` describes architecture, legal positioning, and roadmap.

The source adapter layer is represented in v0.1 by a registry service and demo data. Future adapters should be explicit, lawful, rate-limited, source-specific, and respectful of access terms.

## Quickstart With Docker

```bash
cd open-company-monitor
docker compose up --build
```

The backend will be available at:

```text
http://127.0.0.1:8010
```

Open the frontend directly in your browser:

```text
open-company-monitor/frontend/index.html
```

## Local Quickstart Without Docker

```bash
cd open-company-monitor/backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8010
```

Then open:

```text
open-company-monitor/frontend/index.html
```

## API Endpoints

### Health

```http
GET /api/health
```

Returns:

```json
{"status":"ok","service":"open-company-monitor"}
```

### Company Search

```http
GET /api/companies/search?q=demo
```

Searches local demo data and returns matching company records.

### Company Detail

```http
GET /api/companies/{company_id}
```

Returns one demo company record.

### Document Upload

```http
POST /api/documents/upload
```

Accepts `.txt`, `.pdf`, `.html`, and `.json` files as multipart form uploads. Files are stored locally under `backend/storage/uploads`.

### Document Extraction

```http
POST /api/documents/extract
Content-Type: application/json
```

Example body:

```json
{
  "raw_text": "Example AG Jahresabschluss 2024 Umsatz 1000000 Eigenkapital 300000"
}
```

or:

```json
{
  "document_id": "uploaded-document-id"
}
```

### Company Risk Analysis

```http
POST /api/analysis/company-risk
Content-Type: application/json
```

Example body:

```json
{
  "extracted_data": {
    "company_name": "Example AG",
    "fiscal_year": 2024,
    "equity": 300000,
    "liabilities": 500000,
    "net_income": 25000
  }
}
```

## Legal And Ethical Use

Use Open Company Monitor only with documents you are allowed to access and analyse. Respect source terms, intellectual property rights, database rights, rate limits, robots policies where applicable, and access restrictions. Do not use this project to reproduce protected register databases or bypass paid access, login systems, captchas, or technical controls.

The output is heuristic and incomplete. It can help structure a review, but it should not be treated as legal advice, audit evidence, a credit decision, or a definitive risk assessment.

## Roadmap

- v0.1: Local document analysis with demo data and uploads.
- v0.2: Lawful source adapter interfaces and source metadata.
- v0.3: Monitoring and watchlists for user-selected companies.
- v0.4: Risk evidence packs with traceable references.
- v0.5: Hosted version and enterprise deployment options.

Future extensions may include configurable source adapters, team workflows, audit trails, alerting, richer document extraction, hosted deployment templates, and integration with internal compliance systems.
