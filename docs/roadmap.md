# Roadmap

## v0.1 Local Demo MVP

- Local FastAPI backend and static browser UI.
- Demo company search from synthetic local JSON data.
- User document upload and pasted text input.
- Heuristic extraction of basic company and financial indicators.
- Simple green/yellow/red risk signals.
- Source references and limitation notes.

## v0.1.1 Public Positioning, Screenshots And Documentation

- Clear public README and German short README.
- Demo workflow documentation.
- Screenshot-backed repository presentation.
- Sharper lawful-use, architecture, security, and contribution guidance.
- Issue templates for bugs, features, and lawful source adapter proposals.

## v0.2.0 Risk Evidence Packs

- Implemented `risk_evidence_pack` on the company risk analysis response.
- Added JSON and Markdown evidence-pack exports for early company risk screening from user-provided documents.
- Added cautious document-derived signal types for negative net income, negative equity, high leverage, liquidity wording, revenue decline, and incomplete data.
- Added `verification_status`, `human_review_required`, `verification_gaps`, missing-information, limitation, and human-review checklist sections for case-by-case professional review.
- Kept the workflow local-first and demo-based with no external data sources or production register scrapers.

## v0.3 Lawful Source Adapter Interface

- Formal adapter interface for lawful public or user-configured sources.
- Source-specific legal, access, provenance, retention, and rate-limit metadata.
- Fixture-based adapter tests with mocked responses.
- No bypassing of restricted, paid, login, captcha-protected, or technically protected systems.

## v0.4 Watchlists

- User-selected watchlists for companies or source records.
- Scheduled checks only where monitoring is lawful and technically permitted.
- Change summaries with provenance and limitation notes.
- Local-first retention controls.

## v0.5 Professional/Hosted NATHAN/ECD Workflows

- Hosted or professional deployment options for teams.
- Authentication, roles, audit logs, and retention controls.
- Integration points for internal compliance, legal, risk, and research workflows.
- Operational support, richer extraction, and evidence workflows outside this starter repo.
