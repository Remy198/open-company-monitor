from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query

from app.models.company import Company, CompanySearchResult
from app.services.company_search import get_company, search_companies

router = APIRouter(prefix="/api/companies", tags=["companies"])


@router.get("/search", response_model=list[CompanySearchResult])
def search(q: str = Query(..., min_length=1)) -> list[CompanySearchResult]:
    return search_companies(q)


@router.get("/{company_id}", response_model=Company)
def detail(company_id: str) -> Company:
    company = get_company(company_id)
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")
    return company
