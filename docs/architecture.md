# Architecture

Open Company Monitor is a small, local-first MVP for source-aware company document analysis. Version 0.1 deliberately avoids production register scraping and uses synthetic demo company data, examples, user uploads, and simple service boundaries.

## Backend: FastAPI

The backend is located in `backend/app` and exposes a JSON API under `/api/*`.

- `main.py` creates the FastAPI app, serves the static frontend, configures local CORS, and registers routers.
- `routers/companies.py` exposes demo company search and company detail endpoints.
- `routers/documents.py` handles uploads and extraction requests.
- `routers/analysis.py` runs the risk analysis endpoint.
- `models/` contains Pydantic request and response models.
- `services/` contains the application logic for demo search, document parsing, risk analysis, and source metadata.

## Frontend: Static HTML/JS/CSS

The frontend in `frontend/` is a static single-page interface with no build step.

- `index.html` defines the demo workspace.
- `app.js` calls the local API, manages state, and renders results.
- `styles.css` contains the UI styling.

The UI supports demo company search, document upload, pasted text input, extraction, risk analysis, and display of sources and limitations.

## Examples

The `examples/` directory contains synthetic sample inputs for the demo:

- `sample_company.json`.
- `sample_annual_report_excerpt.txt`.

Examples must not contain real sensitive company data.

## Local-First Processing

The default workflow runs locally. Demo company data is loaded from local JSON. User-uploaded documents are stored under `backend/storage/uploads`. Extraction and risk analysis run through local backend services.

This design keeps the v0.1 demo transparent and easy to inspect. Operators remain responsible for securing their own runtime environment, uploaded documents, and retention policies.

## Current Source Metadata

The v0.1 source layer is represented by `services/source_registry.py` and synthetic demo records. It exists to keep provenance and limitation tracking visible before real source adapters are introduced.

## Future Source Adapter Layer

Future source adapters should be explicit modules for lawful public or user-configured sources. Each adapter should include:

- source-specific legal and access notes,
- provenance metadata,
- clear user configuration,
- rate and retention assumptions,
- fixture-based tests with mocked responses,
- no bypassing of login, payment, captcha, robots policies where applicable, or technical restrictions.

Adapters should return normalized company and document metadata rather than leaking source-specific structures into the rest of the app.

## Future Evidence Pack Layer

Risk Evidence Packs are planned as a later layer above extraction and analysis. They should collect traceable snippets, source references, analyst notes, confidence notes, and limitations for case-by-case review.

Evidence packs should support human review. They should not turn heuristic output into automated legal, credit, investment, accounting, or audit advice.
