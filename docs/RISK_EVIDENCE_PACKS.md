# Risk Evidence Packs

Risk Evidence Packs are the v0.2.0 review layer for Open Company Monitor. They turn the existing local document extraction and heuristic risk analysis into a traceable package for early company risk screening from a user-provided company document.

The pack is designed for restructuring advisors, insolvency lawyers, credit risk teams, legal departments, legal operations teams, distressed M&A teams, company analysis, and compliance workflows. It is a demo output for human review and does not constitute legal, credit, investment, accounting, or audit advice.

## Use Case

Early company risk screening starts with a document supplied by the user, such as an annual report excerpt or other company document the user is allowed to analyse. The app extracts basic company and financial indicators, runs the existing heuristic risk analysis, and returns a `risk_evidence_pack` with:

- Source reference.
- Extracted indicator.
- Risk signal.
- Business relevance.
- Confidence.
- Limitation.
- Recommended human review step.
- Verification status and verification gaps.

No external registers, insolvency registers, paid sources, production scrapers, or private integrations are connected. A green risk level only describes the provided demo document; it is not a verified all-clear on official filings, insolvency records, register events, or current liquidity.

## API Shape

`POST /api/analysis/company-risk` still returns the existing fields (`risk_level`, `summary`, `signals`, `financials`, `source_references`, and `limitations`) and now also returns:

- `risk_evidence_pack`: structured JSON for the review pack.
- `risk_evidence_pack_markdown`: Markdown export for copying into notes or case files.

The core structure is:

```json
{
  "use_case": "early_company_risk_screening",
  "company_name": "Hanse Robotics GmbH",
  "analysis_timestamp": "2026-05-30T00:00:00Z",
  "overall_risk_level": "green",
  "verification_status": "unverified_demo_analysis",
  "human_review_required": true,
  "intended_users": [
    "restructuring advisors",
    "credit risk teams",
    "legal departments",
    "distressed M&A teams"
  ],
  "summary": "...",
  "signals": [],
  "verification_gaps": [],
  "missing_information": [],
  "limitations": [],
  "human_review_checklist": [],
  "disclaimer": "This evidence pack is a demo output and does not constitute legal, credit or investment advice."
}
```

## Signal Types

The pack uses cautious signal labels where the extracted data supports them:

- `negative_net_income`
- `negative_equity`
- `high_leverage_indicator`
- `liquidity_warning`
- `revenue_decline_indicator`
- `incomplete_data`

Register and insolvency checks are not treated as document-derived risk signals. They are recorded under `verification_gaps` and `missing_information` so users can distinguish extracted document indicators from sources that were not checked.

## Verification Status

Every demo evidence pack includes:

- `verification_status`: `unverified_demo_analysis`
- `human_review_required`: `true`
- `verification_gaps`: structured gaps for official register and insolvency register checks that were not performed.

These fields clarify that the demo did not verify official filings, insolvency records, register events, or current liquidity.

## Missing Information

The pack always records review gaps that are outside the local demo scope, including official financial statement verification, insolvency register checks, current liquidity status, register events, and source document completeness. Parser-level missing fields such as missing equity or net income are added when applicable.

## Markdown Export

The Markdown export follows this structure:

```md
# Risk Evidence Pack
## Use Case
## Summary
## Signals
## Missing Information
## Verification Gaps
## Limitations
## Human Review Checklist
## Disclaimer
```

The frontend exposes `Copy JSON` and `Copy Markdown` actions after analysis.

## Demo Examples

- `examples/risk_evidence_pack_hanse_robotics.json`
- `examples/risk_evidence_pack_hanse_robotics.md`

Both examples use synthetic demo data only.
