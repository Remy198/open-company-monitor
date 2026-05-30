# Open Company Monitor

**A local-first, lawful and source-aware MVP for early company risk screening in Germany.**

Open Company Monitor is an open-source starter kit for reviewing user-provided company documents in a cautious, traceable way.

It helps users search demo company data, paste or upload documents, extract basic company and financial indicators, identify first risk signals, and generate a structured **Risk Evidence Pack**.

The core idea is simple:

A professional risk signal should not only say “green”, “yellow” or “red”.

It should show:

**source → extracted indicator → risk signal → business relevance → confidence → limitation → human review**

Open Company Monitor is intentionally local-first and demo-based. It does not scrape registers, build a shadow register, bypass access restrictions, or provide legal, credit, investment, accounting, or audit advice.

---

## Use Case: Early Company Risk Screening

Open Company Monitor supports an initial review of company-related documents such as:

* annual report excerpts
* management information
* financial summaries
* register excerpts provided by a user
* restructuring-related documents
* other company-related materials the user is allowed to analyse

The goal is not to replace professional review.

The goal is to create a structured first-pass screening that helps users understand:

* which risk signals were detected
* which indicator or text excerpt supports a signal
* why a signal may be business-relevant
* which information is missing
* which limitations apply
* what a human should review next

This can be useful for:

* restructuring advisors
* insolvency lawyers
* credit risk teams
* legal departments
* legal operations teams
* distressed M&A teams
* company research and compliance workflows

---

## Demo

Open Company Monitor provides a small browser-based local demo workflow.

### Dashboard

![Open Company Monitor demo dashboard](docs/assets/screenshot-demo-dashboard.png)

### Risk Evidence Pack

The Risk Evidence Pack turns a simple risk result into a reviewable structure with detected signals, business relevance, missing information, limitations, and human-review steps.

![Risk Evidence Pack overview](docs/assets/screenshot-risk-evidence-pack1.png)

![Risk Evidence Pack details](docs/assets/screenshot-risk-evidence-pack2.png)

### Sources And Limitations

![Sources and limitations](docs/assets/screenshot-sources-limitations.png)

---

## Demo Workflow

1. Search for the sample company `Hanse`.
2. Select the demo company.
3. Paste text from `examples/sample_annual_report_excerpt.txt` or upload a document.
4. Run the analysis.
5. Review extracted indicators and risk signals.
6. Review the Risk Evidence Pack.
7. Check missing information, limitations, and the human-review checklist.

The demo is intentionally local-first and works only with demo data or user-provided documents.

---

## Features

### Company And Document Review

* Demo company search using local JSON data.
* Company detail endpoint for synthetic sample records.
* Document upload and text input for `.txt`, `.pdf`, `.html`, and `.json`.
* Optional PDF text extraction using PyMuPDF.
* Extraction of basic company and financial indicators, including:

  * company name
  * fiscal year
  * equity
  * liabilities
  * revenue
  * net income
  * selected warning language

### Risk Signal Analysis

* Simple risk signals for:

  * negative equity
  * negative net income
  * going-concern wording
  * insolvency or restructuring keywords
  * losses
  * high liabilities
  * incomplete input data
  * missing official register verification
  * missing insolvency register verification

### Risk Evidence Packs

The Risk Evidence Pack is the main v0.2.0 upgrade.

It creates a structured JSON and Markdown output for early company risk screening.

Each Evidence Pack can include:

* use case
* intended user groups
* overall risk level
* short summary
* detected risk signals
* business relevance
* extracted indicator
* short evidence text
* source reference
* confidence
* limitations
* missing information
* recommended next steps
* human-review checklist
* disclaimer

Example files:

* `examples/risk_evidence_pack_hanse_robotics.json`
* `examples/risk_evidence_pack_hanse_robotics.md`

---

## What This Is Not

Open Company Monitor is deliberately limited.

It is:

* not a mass-scraping tool
* not a shadow company register
* not a register mirror
* not a commercial register bypass
* not an insolvency register monitor
* not a legal advice system
* not a credit decision system
* not investment advice
* not audit evidence
* not a replacement for human professional review

The project does not bypass logins, paywalls, captchas, robots policies where applicable, or technical access restrictions.

Risk Evidence Packs are demo outputs based only on the provided document or text input. They do not verify official filings, insolvency records, register events, current liquidity, or the completeness of source material.

A “green” result means only that no obvious warning indicator was detected in the provided demo or uploaded document. It does not mean that the company is risk-free or externally verified.

---

## Architecture

Open Company Monitor is split into a local backend, a static frontend, examples, and documentation.

* `backend/app/main.py` starts the FastAPI application.
* `backend/app/routers/` contains API routes for companies, documents, and analysis.
* `backend/app/services/` contains demo search, document parsing, risk analysis, and source metadata logic.
* `backend/app/models/` contains Pydantic models used by API responses and analysis.
* `frontend/` contains a static HTML/CSS/JavaScript browser UI.
* `examples/` contains synthetic sample data and demo evidence-pack outputs.
* `docs/` describes architecture, lawful use, the demo workflow, Risk Evidence Packs, and the roadmap.

The current source layer is represented by demo data and source metadata. Future source adapters should be explicit, lawful, source-specific, rate-aware, and respectful of access terms.

---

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

---

## Quickstart With Docker

Docker is optional. If you prefer containers:

```bash
docker compose up --build
```

The demo should be available at:

```text
http://127.0.0.1:8010
```

---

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

The response includes the basic risk result and, from v0.2.0 onward, a structured `risk_evidence_pack` and a Markdown representation.

---

## Example Risk Evidence Pack

A simplified example:

```json
{
  "use_case": "early_company_risk_screening",
  "company_name": "Hanse Robotics GmbH",
  "overall_risk_level": "yellow",
  "summary": "Potential warning indicators were detected in the provided document. External sources were not verified.",
  "signals": [
    {
      "signal_type": "negative_net_income",
      "severity": "medium",
      "business_relevance": "May indicate reduced profitability and need for deeper review.",
      "extracted_indicator": "Net income: -25000 EUR",
      "evidence_text_short": "The uploaded document indicates a negative annual result.",
      "source_reference": "uploaded_document",
      "confidence": "medium",
      "limitation": "The figure was extracted from user-provided text and not verified against official filings.",
      "recommended_next_step": "Verify against official annual financial statements and request current liquidity information."
    }
  ],
  "missing_information": [
    "official annual financial statements not verified",
    "insolvency register not checked",
    "current liquidity status missing",
    "register events not checked",
    "source document completeness unknown"
  ],
  "human_review_required": true,
  "disclaimer": "This evidence pack is a demo output and does not constitute legal, credit or investment advice."
}
```

---

## Legal And Ethical Use

Use Open Company Monitor only with documents you are allowed to access and analyse.

Respect:

* source terms
* intellectual property rights
* database rights
* data protection obligations
* rate limits
* robots policies where applicable
* technical and contractual access restrictions

Do not use this project to reproduce protected register databases, bypass paid access, bypass login systems, bypass captchas, or mirror official register content at scale.

Outputs are heuristic and incomplete. They can help structure an initial review, but they are not legal advice, audit evidence, a credit decision, investment advice, or a definitive risk assessment.

Human review of original documents and relevant official sources remains required.

---

## Open Core

This repository is the open-source starter kit:

* local demo workflow
* transparent extraction
* basic risk signal analysis
* Risk Evidence Packs
* source and limitation notes
* documentation for lawful use

Professional or hosted NATHAN/ECD workflows may add:

* deployment
* team workflows
* richer audit trails
* watchlists
* source-specific monitoring
* report generation
* operational support
* additional integrations

Those workflows are separate from this public starter repository and should not introduce private code, secrets, internal URLs, or restricted data here.

---

## Roadmap

* v0.1: Local Demo MVP.
* v0.1.1: Public positioning, screenshots, and documentation.
* v0.2.0: Risk Evidence Packs for early company risk screening.
* v0.3: Lawful Source Adapter Interface.
* v0.4: Watchlists.
* v0.5: Professional/Hosted NATHAN/ECD workflows.

---

## Contributing

Contributions are welcome if they respect the project scope.

Please do not submit pull requests that:

* bypass logins, paywalls, captchas, or access controls
* mass-mirror protected register data
* include real sensitive company data
* include secrets, API keys, internal URLs, or private infrastructure details
* turn the project into a legal, credit, investment, accounting, or audit advice system

Good contributions include:

* clearer documentation
* better local parsing
* better demo data
* safer source metadata
* improved evidence-pack structure
* tests
* UI improvements for transparency and human review

---

## Feedback

Feedback, issues, and pilot conversations are welcome.

The project is intentionally small, but it reflects a larger direction:

professional research tools should not only provide outputs — they should make sources, assumptions, limitations, and human-review steps visible.
