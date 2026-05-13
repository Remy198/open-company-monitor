from __future__ import annotations

from typing import Any, Optional

from pydantic import BaseModel, Field


class SourceReference(BaseModel):
    source_id: str
    source_name: str
    url: Optional[str] = None
    retrieved_at: Optional[str] = None
    notes: Optional[str] = None


class CompanySearchResult(BaseModel):
    company_id: str
    company_name: str
    register_number: Optional[str] = None
    court: Optional[str] = None
    legal_form: Optional[str] = None
    status: Optional[str] = None
    sources: list[SourceReference] = Field(default_factory=list)


class Company(CompanySearchResult):
    address: Optional[str] = None
    industry: Optional[str] = None
    demo_financials: dict[str, Any] = Field(default_factory=dict)
