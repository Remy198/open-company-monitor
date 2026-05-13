from __future__ import annotations

from fastapi import APIRouter

from app.models.analysis import RiskAnalysisRequest, RiskAnalysisResponse
from app.services.risk_analysis import analyse_company_risk

router = APIRouter(prefix="/api/analysis", tags=["analysis"])


@router.post("/company-risk", response_model=RiskAnalysisResponse)
def company_risk(payload: RiskAnalysisRequest) -> RiskAnalysisResponse:
    return analyse_company_risk(payload.extracted_data, payload.company_data)
