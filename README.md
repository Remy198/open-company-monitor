# Open Company Monitor

**A local-first, lawful and source-aware MVP for company risk monitoring in Germany.**

Open Company Monitor is an open-source starter kit for reviewing company documents in a cautious, traceable way. It helps users search demo company data, paste or upload documents, extract basic company and financial indicators, review risk signals with source and limitation notes, and generate demo Risk Evidence Packs for human follow-up.

The problem: company risk review often starts with fragmented documents, unclear provenance, and manual copy/paste work. This MVP shows how a small local workflow can structure that review without mass scraping, shadow registers, or bypassing access restrictions.

## Who It Is For

- Restructuring teams.
- Credit risk analysts.
- Legal and regulatory teams.
- Company research workflows.
- Audit and compliance teams.

## Demo

![Open Company Monitor demo dashboard](docs/assets/screenshot-demo-dashboard.png)

Demo workflow:

1. Search for the sample company `Hanse`.
2. Select the demo company.
3. Paste text from `examples/sample_annual_report_excerpt.txt` or upload a document.
4. Run the analysis.
5. Review extracted indicators, risk signals, sources, limitations, and the Risk Evidence Pack.

The demo is intentionally local-first and works with demo data or user-provided documents only.

## Use Case: Early Company Risk Screening

A user can upload or paste a company document they are allowed to analyse and receive a review-friendly Risk Evidence Pack instead of only a simple traffic-light result. The pack is aimed at restructuring advisors, insolvency lawyers, banks and credit risk teams, legal departments, legal operations, distressed M&A teams, company analysis, and compliance workflows.

Each pack links the source reference to extracted document indicators, cautious risk signals, business relevance, confidence, limitations, and recommended human review steps. It also records `verification_status: unverified_demo_analysis`, `human_review_required: true`, verification gaps, and missing information such as official annual financial statement verification, insolvency register checks, current liquidity status, register events, and source document completeness.

The use case remains local-first and demo-based: no external data sources, production register scrapers, real company data, secrets, or automated legal, credit, or investment advice are included. A green result only refers to the provided demo document; external sources were not checked.

## Features v0.2.0

- Demo company search using local JSON data.
- Company detail endpoint for synthetic sample records.
- Document upload and text input for `.txt`, `.pdf`, `.html`, and `.json`.
- Optional PDF text extraction using PyMuPDF.
- Extraction of basic financial and company indicators, including fiscal year, equity, liabilities, revenue, net income, and selected warning language.
- Simple risk signals for negative equity, going-concern wording, insolvency or restructuring keywords, losses, high liabilities, and incomplete input data.
- Risk Evidence Packs that connect source reference, extracted document indicator, risk signal, business relevance, confidence, limitation, and recommended human review step.
- Verification status, mandatory human-review flag, verification-gap tracking, and missing-information tracking for unverified official financial statements, insolvency register checks, current liquidity, register events, and source document completeness.
- JSON and Markdown evidence-pack export from the API and demo UI.
- Source and limitation tracking so users can see where a result came from and what remains uncertain.
- Static single-page demo UI for search, upload, extraction, evidence-pack review, and export.

## What This Is Not

- No mass scraping.
- No shadow company register.
- No bypassing logins, paywalls, captchas, robots policies where applicable, or technical access restrictions.
- No reproduction or bulk mirroring of protected register data.
- No legal, credit, investment, accounting, or audit advice.
- No substitute for human review of original documents, source terms, and professional obligations.

## Architecture

Open Company Monitor is split into a local backend, a static frontend, examples, and documentation.

- `backend/app/main.py` starts the FastAPI application.
- `backend/app/routers/` contains API routes for companies, documents, and analysis.
- `backend/app/services/` contains demo search, parsing, risk analysis, and source metadata logic.
- `backend/app/models/` contains Pydantic models used by API responses and analysis.
- `frontend/` contains a static HTML/CSS/JavaScript browser UI.
- `examples/` contains synthetic sample data for the demo.
- `docs/` describes architecture, lawful use, the demo workflow, and the roadmap.

The v0.1 source layer is represented by demo data and source metadata. Future source adapters should be explicit, lawful, source-specific, rate-aware, and respectful of access terms.

## Local Quickstart

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8010
```

Healthcheck:

```bash
curl http://127.0.0.1:8010/api/health
```

Then open:

```text
http://127.0.0.1:8010
```

## Quickstart With Docker

Docker is optional. If you prefer containers:

```bash
docker compose up --build
```

The demo should be available at:

```text
http://127.0.0.1:8010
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
GET /api/companies/search?q=Hanse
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

The response includes the original risk fields plus `risk_evidence_pack` and `risk_evidence_pack_markdown`. See `docs/RISK_EVIDENCE_PACKS.md` and the Hanse Robotics examples in `examples/` for the full structure.

## Legal And Ethical Use

Use Open Company Monitor only with documents you are allowed to access and analyse. Respect source terms, intellectual property rights, database rights, data protection obligations, rate limits, robots policies where applicable, and access restrictions.

Do not use this project to reproduce protected register databases, bypass paid access, bypass login systems, bypass captchas, or mirror official register content at scale. Outputs are heuristic and incomplete. They can help structure a review, but they are not legal advice, audit evidence, a credit decision, investment advice, or a definitive risk assessment.

## Open Core

This repository is the open-source starter kit: local demo workflow, transparent extraction, source metadata, and documentation for lawful use.

Professional or hosted NATHAN/ECD workflows may add deployment, team processes, audit trails, richer integrations, and operational support. Those workflows are separate from this public starter repo and should not introduce private code, secrets, internal URLs, or restricted data here.

## Roadmap

- v0.1: Local Demo MVP.
- v0.1.1: Public positioning, screenshots, and documentation.
- v0.2.0: Risk Evidence Packs for early company risk screening.
- v0.3: Lawful Source Adapter Interface.
- v0.4: Watchlists.
- v0.5: Professional/Hosted NATHAN/ECD workflows.

Feedback, issues and pilot conversations are welcome.
