from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Optional

from app.models.analysis import (
    ExtractedData,
    RiskAnalysisResponse,
    RiskEvidencePack,
    RiskEvidenceSignal,
    RiskVerificationGap,
)

DISCLAIMER = "This evidence pack is a demo output and does not constitute legal, credit or investment advice."
VERIFICATION_STATUS = "unverified_demo_analysis"
GREEN_SCOPE_NOTE = (
    "No obvious warning indicators were detected in the provided document. "
    "This does not verify official filings, insolvency records, register events or current liquidity."
)
INTENDED_USERS = [
    "restructuring advisors",
    "credit risk teams",
    "legal departments",
    "distressed M&A teams",
]
BASE_MISSING_INFORMATION = [
    "official annual financial statements not verified",
    "insolvency register not checked",
    "current liquidity status missing",
    "register events not checked",
    "source document completeness unknown",
]
BASE_HUMAN_REVIEW_CHECKLIST = [
    "Review the original source document and confirm whether the excerpt is complete.",
    "Verify the latest official annual financial statements through lawful official channels.",
    "Check current register events and insolvency notices through lawful official channels.",
    "Confirm liquidity position, covenants, maturity profile, and management explanations with qualified professionals.",
    "Document any professional judgement before using the output in a legal, credit, investment, or transaction workflow.",
]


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

    previous_equity = _get_previous_value(company_data, "equity")
    if previous_equity is not None and extracted.equity is not None and extracted.equity < previous_equity:
        score += 2
        signals.append("Equity appears lower than provided company reference data.")

    if not signals:
        signals.append("No major warning signals detected in the provided document.")

    if score >= 4:
        risk_level = "red"
        summary = "Material warning indicators were detected in the provided document. Review the original documents and context carefully."
    elif score >= 1:
        risk_level = "yellow"
        summary = "Some cautionary indicators or data gaps were detected in the provided document. Further review is recommended."
    else:
        risk_level = "green"
        summary = GREEN_SCOPE_NOTE

    source_references = _source_references(company_data, extracted)
    risk_evidence_pack = _build_risk_evidence_pack(
        extracted=extracted,
        company_data=company_data,
        risk_level=risk_level,
        summary=summary,
        limitations=limitations,
    )
    return RiskAnalysisResponse(
        risk_level=risk_level,
        summary=summary,
        signals=signals,
        financials=extracted.model_dump(),
        source_references=source_references,
        limitations=limitations,
        risk_evidence_pack=risk_evidence_pack,
        risk_evidence_pack_markdown=render_risk_evidence_pack_markdown(risk_evidence_pack),
    )


def _build_risk_evidence_pack(
    extracted: ExtractedData,
    company_data: Optional[dict[str, Any]],
    risk_level: str,
    summary: str,
    limitations: list[str],
) -> RiskEvidencePack:
    pack_signals: list[RiskEvidenceSignal] = []
    source_reference = _document_source_reference(extracted)

    if extracted.net_income is not None and extracted.net_income < 0:
        pack_signals.append(
            _signal(
                signal_type="negative_net_income",
                severity="medium",
                business_relevance="A net loss can indicate pressure on profitability, cash generation, or turnaround options.",
                extracted_indicator=f"net_income={_format_amount(extracted.net_income)}",
                evidence_text_short=f"Net income: {_format_amount(extracted.net_income)}",
                source_reference=source_reference,
                confidence="medium",
                limitation="The parser extracts a single value and does not validate accounting context, period comparability, or audit status.",
                recommended_next_step="Review the original income statement, notes, and management commentary for the same period.",
            )
        )

    if extracted.equity is not None and extracted.equity < 0:
        pack_signals.append(
            _signal(
                signal_type="negative_equity",
                severity="high",
                business_relevance="Negative equity may indicate balance-sheet stress and can be relevant for restructuring, solvency, and credit review.",
                extracted_indicator=f"equity={_format_amount(extracted.equity)}",
                evidence_text_short=f"Equity: {_format_amount(extracted.equity)}",
                source_reference=source_reference,
                confidence="medium",
                limitation="The value is extracted heuristically and has not been verified against official filed accounts.",
                recommended_next_step="Verify the equity figure in the official financial statements and assess local solvency implications with qualified counsel or advisors.",
            )
        )

    if extracted.equity is not None and extracted.liabilities is not None:
        debt_to_equity = None if extracted.equity == 0 else extracted.liabilities / abs(extracted.equity)
        if extracted.equity == 0 or (debt_to_equity is not None and debt_to_equity > 3):
            ratio_text = "undefined because equity is zero" if debt_to_equity is None else f"{debt_to_equity:.2f}"
            pack_signals.append(
                _signal(
                    signal_type="high_leverage_indicator",
                    severity="medium",
                    business_relevance="High liabilities relative to equity can be relevant for covenant review, debt capacity, and restructuring triage.",
                    extracted_indicator=f"liabilities={_format_amount(extracted.liabilities)}, equity={_format_amount(extracted.equity)}, liabilities_to_equity={ratio_text}",
                    evidence_text_short=f"Liabilities: {_format_amount(extracted.liabilities)}; equity: {_format_amount(extracted.equity)}",
                    source_reference=source_reference,
                    confidence="medium",
                    limitation="This is a simple balance-sheet ratio and does not include maturity profile, collateral, off-balance-sheet items, or cash position.",
                    recommended_next_step="Review debt schedule, maturity profile, security package, covenants, and current liquidity information.",
                )
            )

    liquidity_terms = extracted.going_concern_indicators + extracted.restructuring_or_crisis_keywords
    if liquidity_terms:
        terms = ", ".join(liquidity_terms)
        pack_signals.append(
            _signal(
                signal_type="liquidity_warning",
                severity="high",
                business_relevance="Going-concern, insolvency, restructuring, or liquidity wording can be relevant for urgent legal, credit, and stakeholder review.",
                extracted_indicator=f"matched_terms={terms}",
                evidence_text_short=f"Matched terms: {terms}",
                source_reference=source_reference,
                confidence="low",
                limitation="Keyword extraction does not prove an actual liquidity issue and may miss negation or explanatory context.",
                recommended_next_step="Read the original paragraph around each term and verify liquidity status, going-concern assessment, and any insolvency duties with qualified professionals.",
            )
        )

    previous_revenue = _get_previous_value(company_data, "revenue")
    if previous_revenue is not None and extracted.revenue is not None and extracted.revenue < previous_revenue:
        pack_signals.append(
            _signal(
                signal_type="revenue_decline_indicator",
                severity="medium",
                business_relevance="A revenue decline can indicate demand pressure, customer loss, or execution issues relevant to credit and transaction review.",
                extracted_indicator=f"revenue={_format_amount(extracted.revenue)}, reference_revenue={_format_amount(previous_revenue)}",
                evidence_text_short=f"Revenue: {_format_amount(extracted.revenue)}; reference revenue: {_format_amount(previous_revenue)}",
                source_reference=source_reference,
                confidence="low",
                limitation="The comparison uses provided demo reference data and may not represent the prior official reporting period.",
                recommended_next_step="Verify period comparability and review revenue bridge, order backlog, customer concentration, and management explanations.",
            )
        )

    missing_core = [
        field
        for field in ["equity", "liabilities", "revenue", "net_income"]
        if getattr(extracted, field) is None
    ]
    if missing_core:
        pack_signals.append(
            _signal(
                signal_type="incomplete_data",
                severity="medium",
                business_relevance="Missing core financial indicators limit the reliability of early risk screening and may hide material issues.",
                extracted_indicator="missing_fields=" + ", ".join(missing_core),
                evidence_text_short="Missing financial fields: " + ", ".join(missing_core),
                source_reference=source_reference,
                confidence="high",
                limitation="The missing-field signal reflects parser output only; the original document may contain the information in an unsupported format.",
                recommended_next_step="Check the original document manually and add any missing financial figures before relying on the screening output.",
            )
        )

    verification_gaps = _verification_gaps()
    missing_information = _missing_information(extracted)
    pack_limitations = _pack_limitations(extracted, limitations)
    company_name = extracted.company_name or _company_name_from_company_data(company_data) or "unknown company"

    return RiskEvidencePack(
        use_case="early_company_risk_screening",
        company_name=company_name,
        analysis_timestamp=datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        overall_risk_level=risk_level,  # type: ignore[arg-type]
        verification_status=VERIFICATION_STATUS,  # type: ignore[arg-type]
        human_review_required=True,
        intended_users=INTENDED_USERS,
        summary=_pack_summary(company_name, risk_level, summary, pack_signals, missing_information, verification_gaps),
        signals=pack_signals,
        verification_gaps=verification_gaps,
        missing_information=missing_information,
        limitations=pack_limitations,
        human_review_checklist=BASE_HUMAN_REVIEW_CHECKLIST,
        disclaimer=DISCLAIMER,
    )


def _verification_gaps() -> list[RiskVerificationGap]:
    return [
        RiskVerificationGap(
            gap_type="missing_official_register_verification",
            status="not_checked",
            business_relevance="Official register status, events, and filings may materially affect legal, credit, and transaction analysis.",
            limitation="The demo intentionally does not connect to official registers or production scrapers.",
            recommended_next_step="Check current official register records through lawful official channels before making decisions.",
        ),
        RiskVerificationGap(
            gap_type="missing_insolvency_register_verification",
            status="not_checked",
            business_relevance="Insolvency notices or proceedings can materially change restructuring, credit, legal, and M&A workflows.",
            limitation="The demo intentionally does not query insolvency registers or other external data sources.",
            recommended_next_step="Check current insolvency notices through lawful official channels and document the review result.",
        ),
    ]


def _signal(
    signal_type: str,
    severity: str,
    business_relevance: str,
    extracted_indicator: str,
    evidence_text_short: str,
    source_reference: str,
    confidence: str,
    limitation: str,
    recommended_next_step: str,
) -> RiskEvidenceSignal:
    return RiskEvidenceSignal(
        signal_type=signal_type,
        severity=severity,
        business_relevance=business_relevance,
        extracted_indicator=extracted_indicator,
        evidence_text_short=evidence_text_short,
        source_reference=source_reference,
        confidence=confidence,
        limitation=limitation,
        recommended_next_step=recommended_next_step,
    )


def _missing_information(extracted: ExtractedData) -> list[str]:
    missing = list(BASE_MISSING_INFORMATION)
    field_labels = {
        "company_name": "company name missing or unrecognized",
        "fiscal_year": "fiscal year missing or unrecognized",
        "balance_sheet_total": "balance sheet total missing or unrecognized",
        "equity": "equity missing or unrecognized",
        "liabilities": "liabilities missing or unrecognized",
        "revenue": "revenue missing or unrecognized",
        "net_income": "net income missing or unrecognized",
    }
    for field, label in field_labels.items():
        if getattr(extracted, field) is None:
            missing.append(label)
    return missing


def _pack_limitations(extracted: ExtractedData, limitations: list[str]) -> list[str]:
    pack_limitations = list(dict.fromkeys(limitations + extracted.confidence_notes))
    pack_limitations.extend(
        [
            "The evidence pack uses only demo data and user-provided document text.",
            "Green, yellow, or red risk levels refer only to the provided document and local demo data.",
            "No external data sources, official registers, insolvency registers, or production scrapers are connected.",
            "Extracted indicators are heuristic and may be incomplete, stale, duplicated, or misread.",
            "The output is intended to structure human review, not to automate legal, credit, investment, audit, or accounting decisions.",
        ]
    )
    return list(dict.fromkeys(pack_limitations))


def _pack_summary(
    company_name: str,
    risk_level: str,
    summary: str,
    signals: list[RiskEvidenceSignal],
    missing_information: list[str],
    verification_gaps: list[RiskVerificationGap],
) -> str:
    material_signals = [signal.signal_type for signal in signals if signal.severity in {"medium", "high"}]
    document_summary = summary.replace(
        " This does not verify official filings, insolvency records, register events or current liquidity.",
        "",
    )
    verification_text = (
        "This does not verify official filings, insolvency records, register events or current liquidity. "
        f"Human review is required; {len(verification_gaps)} verification gaps and "
        f"{len(missing_information)} missing-information items are recorded."
    )
    if material_signals:
        signal_text = ", ".join(material_signals)
        return (
            f"Early screening for {company_name} returned an overall {risk_level} document-level risk level. "
            f"The main extracted review signals are: {signal_text}. {document_summary} {verification_text}"
        )
    return (
        f"Early screening for {company_name} returned an overall {risk_level} document-level risk level. "
        f"{document_summary} {verification_text}"
    )


def render_risk_evidence_pack_markdown(pack: RiskEvidencePack) -> str:
    lines = [
        "# Risk Evidence Pack",
        "",
        "## Use Case",
        f"{pack.use_case}",
        "",
        f"Company: {pack.company_name}",
        f"Analysis timestamp: {pack.analysis_timestamp}",
        f"Overall risk level: {pack.overall_risk_level}",
        f"Verification status: {pack.verification_status}",
        f"Human review required: {str(pack.human_review_required).lower()}",
        "",
        "Relevant for: " + ", ".join(pack.intended_users),
        "",
        "## Summary",
        pack.summary,
        "",
        "## Signals",
    ]

    if pack.signals:
        for signal in pack.signals:
            lines.extend(
                [
                    f"### {signal.signal_type}",
                    f"- Severity: {signal.severity}",
                    f"- Extracted indicator: {signal.extracted_indicator}",
                    f"- Evidence: {signal.evidence_text_short}",
                    f"- Source reference: {signal.source_reference}",
                    f"- Business relevance: {signal.business_relevance}",
                    f"- Confidence: {signal.confidence}",
                    f"- Limitation: {signal.limitation}",
                    f"- Recommended next step: {signal.recommended_next_step}",
                    "",
                ]
            )
    else:
        lines.extend(["No document-derived warning signals generated from the provided data.", ""])

    lines.extend(["## Missing Information"])
    lines.extend(_markdown_list(pack.missing_information))
    lines.extend(["", "## Verification Gaps"])
    if pack.verification_gaps:
        for gap in pack.verification_gaps:
            lines.extend(
                [
                    f"### {gap.gap_type}",
                    f"- Status: {gap.status}",
                    f"- Business relevance: {gap.business_relevance}",
                    f"- Limitation: {gap.limitation}",
                    f"- Recommended next step: {gap.recommended_next_step}",
                    "",
                ]
            )
    else:
        lines.extend(["- None recorded.", ""])
    lines.extend(["## Limitations"])
    lines.extend(_markdown_list(pack.limitations))
    lines.extend(["", "## Human Review Checklist"])
    lines.extend(_markdown_list(pack.human_review_checklist))
    lines.extend(["", "## Disclaimer", pack.disclaimer, ""])
    return "\n".join(lines)


def _markdown_list(items: list[str]) -> list[str]:
    if not items:
        return ["- None recorded."]
    return [f"- {item}" for item in items]


def _get_previous_value(company_data: Optional[dict[str, Any]], key: str) -> Optional[float]:
    if not company_data:
        return None
    financials = company_data.get("demo_financials")
    if not isinstance(financials, dict):
        return None
    value = financials.get(key)
    return float(value) if isinstance(value, (int, float)) else None


def _company_name_from_company_data(company_data: Optional[dict[str, Any]]) -> Optional[str]:
    if not company_data:
        return None
    company_name = company_data.get("company_name")
    return company_name if isinstance(company_name, str) and company_name.strip() else None


def _format_amount(value: Optional[float]) -> str:
    if value is None:
        return "missing"
    return f"EUR {value:,.0f}"


def _document_source_reference(extracted: ExtractedData) -> str:
    source = extracted.extracted_from or "unknown document source"
    return f"Uploaded or provided document text ({source})"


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
