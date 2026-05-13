from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Optional

from app.models.company import Company, CompanySearchResult

DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "demo_companies.json"


@lru_cache(maxsize=1)
def load_demo_companies() -> list[Company]:
    with DATA_PATH.open("r", encoding="utf-8") as handle:
        raw_companies = json.load(handle)
    return [Company.model_validate(item) for item in raw_companies]


def search_companies(query: str) -> list[CompanySearchResult]:
    normalized_query = query.strip().casefold()
    if not normalized_query:
        return []

    matches: list[CompanySearchResult] = []
    for company in load_demo_companies():
        searchable = " ".join(
            filter(
                None,
                [
                    company.company_name,
                    company.register_number,
                    company.court,
                    company.legal_form,
                    company.status,
                    company.industry,
                ],
            )
        ).casefold()
        if normalized_query in searchable:
            matches.append(CompanySearchResult.model_validate(company.model_dump()))
    return matches


def get_company(company_id: str) -> Optional[Company]:
    for company in load_demo_companies():
        if company.company_id == company_id:
            return company
    return None
