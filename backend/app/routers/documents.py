from __future__ import annotations

from fastapi import APIRouter, File, HTTPException, UploadFile

from app.models.analysis import ExtractRequest, ExtractedData
from app.services.document_parser import (
    DocumentParserError,
    extract_financial_data,
    load_document_text,
    save_upload,
)

router = APIRouter(prefix="/api/documents", tags=["documents"])


@router.post("/upload")
async def upload_document(file: UploadFile = File(...)) -> dict[str, str]:
    try:
        return await save_upload(file)
    except DocumentParserError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/extract", response_model=ExtractedData)
def extract_document(payload: ExtractRequest) -> ExtractedData:
    if payload.raw_text and payload.raw_text.strip():
        return extract_financial_data(payload.raw_text, source_label="raw_text")
    if payload.document_id:
        try:
            text = load_document_text(payload.document_id)
        except DocumentParserError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        return extract_financial_data(text, source_label=f"document:{payload.document_id}")
    raise HTTPException(status_code=400, detail="Provide either document_id or raw_text.")
