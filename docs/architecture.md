# Architecture

Open Company Monitor is a small, modular MVP for local company document analysis. Version 0.1 deliberately avoids external scraping and uses demo data, user uploads, and service boundaries that can later support lawful source adapters.

## FastAPI Backend

The backend is located in `backend/app`. It exposes a JSON API under `/api/*` and keeps routing thin:

- `main.py` creates the FastAPI app, configures local CORS, and registers routers.
- `routers/companies.py` exposes demo company search and company detail endpoints.
- `routers/documents.py` handles uploads and extraction requests.
- `routers/analysis.py` runs the risk analysis endpoint.

## Source Adapter Layer

The source layer is represented by `services/source_registry.py` and the local `demo_companies.json` file. In v0.1 the only built-in company source is synthetic demo data.

Future adapters should be explicit modules with:

- source-specific legal and access notes,
- clear user configuration,
- rate limiting,
- provenance metadata,
- no bypassing of login, payment, captcha, or technical restrictions.

Adapters should return normalized company and document metadata rather than leaking source-specific structures into the rest of the app.

## Document Parser

`services/document_parser.py` handles:

- allowed file type checks,
- local upload storage,
- text extraction for `.txt`, `.html`, `.json`, and optionally `.pdf`,
- heuristic extraction of company name, fiscal year, core financials, going-concern indicators, and crisis keywords.

The parser is intentionally transparent and conservative. It returns structured data plus confidence notes instead of pretending to provide audited extraction quality.

## Risk Engine

`services/risk_analysis.py` maps extracted data to a simple green/yellow/red risk status.

Red indicators include negative equity, going-concern language, and insolvency or restructuring keywords. Yellow indicators include losses, high liabilities relative to equity, falling equity compared with provided company reference data, and incomplete data. Green is reserved for records without obvious warning signals in the provided inputs.

The engine returns signals, financials, source references, and limitations so users can inspect why a result was produced.

## Frontend

The frontend in `frontend/` is a static single-page interface. It uses plain HTML, CSS, and JavaScript. `app.js` talks to the backend at `http://127.0.0.1:8010`.

The interface supports:

- demo company search,
- document upload,
- optional pasted text,
- extraction,
- risk analysis,
- display of sources and limitations.

## Later Lawful Public Source Adapters

Future source adapters can support lawful public sources where access terms allow the intended use. Each adapter should be documented with its scope, terms, data categories, retention assumptions, and any operational constraints. The project should remain focused on user-directed, case-by-case analysis rather than mass reproduction of official register content.
