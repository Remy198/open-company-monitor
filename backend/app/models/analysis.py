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


class RiskAnalysisResponse(BaseModel):
    risk_level: Literal["green", "yellow", "red"]
    summary: str
    signals: list[str] = Field(default_factory=list)
    financials: dict[str, Any] = Field(default_factory=dict)
    source_references: list[dict[str, Any]] = Field(default_factory=list)
    limitations: list[str] = Field(default_factory=list)
