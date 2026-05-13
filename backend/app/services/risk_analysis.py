from __future__ import annotations

from typing import Any, Optional

from app.models.analysis import ExtractedData, RiskAnalysisResponse


def analyse_company_risk(extracted: ExtractedData, company_data: Optional[dict[str, Any]] = None) -> RiskAnalysisResponse:
    signals: list[str] = []
    limitations: list[str] = [
        "This is a heuristic screening result, not legal, audit, credit, or investment advice.",
        "Original documents and source terms should be reviewed before relying on any conclusion.",
    ]
    score = 0

    if extracted.equity is not None and extracted.equity < 0:
        score += 4
        signals.append("Negative equity detected.")

    if extracted.going_concern_indicators:
        score += 4
        signals.append("Going-concern warning language detected.")

    if extracted.restructuring_or_crisis_keywords:
        score += 4
        keywords = ", ".join(extracted.restructuring_or_crisis_keywords)
        signals.append(f"Restructuring or crisis keywords detected: {keywords}.")

    if extracted.net_income is not None and extracted.net_income < 0:
        score += 2
        signals.append("Net loss detected.")

    if extracted.equity is not None and extracted.liabilities is not None:
        debt_to_equity = None if extracted.equity == 0 else extracted.liabilities / abs(extracted.equity)
        if extracted.equity == 0 or (debt_to_equity is not None and debt_to_equity > 3):
            score += 2
            signals.append("High liabilities relative to equity detected.")

    missing_core = [
        field
        for field in ["equity", "liabilities", "revenue", "net_income"]
        if getattr(extracted, field) is None
    ]
    if missing_core:
        score += 1
        signals.append("Incomplete financial data limits confidence.")
        limitations.append("Missing financial fields: " + ", ".join(missing_core) + ".")

    previous_equity = _get_previous_equity(company_data)
    if previous_equity is not None and extracted.equity is not None and extracted.equity < previous_equity:
        score += 2
        signals.append("Equity appears lower than provided company reference data.")

    if not signals:
        signals.append("No major warning signals detected in the provided data.")

    if score >= 4:
        risk_level = "red"
        summary = "Material warning indicators were detected. Review the original documents and context carefully."
    elif score >= 1:
        risk_level = "yellow"
        summary = "Some cautionary indicators or data gaps were detected. Further review is recommended."
    else:
        risk_level = "green"
        summary = "No obvious warning indicators were detected in the provided demo or uploaded data."

    source_references = _source_references(company_data, extracted)
    return RiskAnalysisResponse(
        risk_level=risk_level,
        summary=summary,
        signals=signals,
        financials=extracted.model_dump(),
        source_references=source_references,
        limitations=limitations,
    )


def _get_previous_equity(company_data: Optional[dict[str, Any]]) -> Optional[float]:
    if not company_data:
        return None
    financials = company_data.get("demo_financials")
    if not isinstance(financials, dict):
        return None
    equity = financials.get("equity")
    return float(equity) if isinstance(equity, (int, float)) else None


def _source_references(company_data: Optional[dict[str, Any]], extracted: ExtractedData) -> list[dict[str, Any]]:
    references: list[dict[str, Any]] = []
    if company_data and isinstance(company_data.get("sources"), list):
        references.extend(company_data["sources"])
    references.append(
        {
            "source_id": "document_analysis",
            "source_name": "Uploaded or provided document text",
            "notes": f"Extraction source: {extracted.extracted_from or 'unknown'}",
        }
    )
    return references
