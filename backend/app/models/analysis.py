from __future__ import annotations

from typing import Any, Literal, Optional

from pydantic import BaseModel, Field


class ExtractRequest(BaseModel):
    document_id: Optional[str] = None
    raw_text: Optional[str] = None


class ExtractedData(BaseModel):
    company_name: Optional[str] = None
    fiscal_year: Optional[int] = None
    balance_sheet_total: Optional[float] = None
    equity: Optional[float] = None
    liabilities: Optional[float] = None
    revenue: Optional[float] = None
    net_income: Optional[float] = None
    going_concern_indicators: list[str] = Field(default_factory=list)
    restructuring_or_crisis_keywords: list[str] = Field(default_factory=list)
    extracted_from: Optional[str] = None
    confidence_notes: list[str] = Field(default_factory=list)


class RiskAnalysisRequest(BaseModel):
    extracted_data: ExtractedData
    company_data: Optional[dict[str, Any]] = None


class RiskEvidenceSignal(BaseModel):
    signal_type: str
    severity: str
    business_relevance: str
    extracted_indicator: str
    evidence_text_short: str
    source_reference: str
    confidence: str
    limitation: str
    recommended_next_step: str


class RiskVerificationGap(BaseModel):
    gap_type: str
    status: str
    business_relevance: str
    limitation: str
    recommended_next_step: str


class RiskEvidencePack(BaseModel):
    use_case: str
    company_name: str
    analysis_timestamp: str
    overall_risk_level: Literal["green", "yellow", "red"]
    verification_status: Literal["unverified_demo_analysis"]
    human_review_required: bool
    intended_users: list[str] = Field(default_factory=list)
    summary: str
    signals: list[RiskEvidenceSignal] = Field(default_factory=list)
    verification_gaps: list[RiskVerificationGap] = Field(default_factory=list)
    missing_information: list[str] = Field(default_factory=list)
    limitations: list[str] = Field(default_factory=list)
    human_review_checklist: list[str] = Field(default_factory=list)
    disclaimer: str


class RiskAnalysisResponse(BaseModel):
    risk_level: Literal["green", "yellow", "red"]
    summary: str
    signals: list[str] = Field(default_factory=list)
    financials: dict[str, Any] = Field(default_factory=dict)
    source_references: list[dict[str, Any]] = Field(default_factory=list)
    limitations: list[str] = Field(default_factory=list)
    risk_evidence_pack: RiskEvidencePack
    risk_evidence_pack_markdown: str
