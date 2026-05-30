from __future__ import annotations

import html
import json
import re
import uuid
from pathlib import Path
from typing import Any, Optional

from fastapi import UploadFile

from app.models.analysis import ExtractedData

BASE_DIR = Path(__file__).resolve().parents[2]
UPLOAD_DIR = BASE_DIR / "storage" / "uploads"
ALLOWED_EXTENSIONS = {".txt", ".pdf", ".html", ".json"}

GOING_CONCERN_TERMS = [
    "going concern",
    "fortführung des unternehmens",
    "fortführungsprognose",
    "bestandsgefährdung",
    "wesentliche unsicherheit",
]

CRISIS_TERMS = [
    "insolvenz",
    "zahlungsunfähigkeit",
    "überschuldung",
    "restructuring",
    "restrukturierung",
    "sanierung",
    "krise",
    "liquiditätsengpass",
    "covenant breach",
]


class DocumentParserError(ValueError):
    pass


def detect_type(filename: str) -> str:
    extension = Path(filename).suffix.lower()
    if extension not in ALLOWED_EXTENSIONS:
        allowed = ", ".join(sorted(ALLOWED_EXTENSIONS))
        raise DocumentParserError(f"Unsupported file type '{extension}'. Allowed types: {allowed}.")
    return extension.removeprefix(".")


async def save_upload(upload_file: UploadFile) -> dict[str, Any]:
    filename = Path(upload_file.filename or "uploaded-document").name
    detected_type = detect_type(filename)
    content = await upload_file.read()
    if not content:
        raise DocumentParserError("Uploaded file is empty.")

    document_id = str(uuid.uuid4())
    extension = Path(filename).suffix.lower()
    stored_path = UPLOAD_DIR / f"{document_id}{extension}"
    metadata_path = UPLOAD_DIR / f"{document_id}.metadata.json"
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    stored_path.write_bytes(content)

    text = extract_text_from_bytes(content, filename)
    metadata = {
        "document_id": document_id,
        "filename": filename,
        "stored_path": str(stored_path),
        "detected_type": detected_type,
        "text": text,
    }
    metadata_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")

    return {
        "document_id": document_id,
        "filename": filename,
        "text_preview": text[:700],
        "detected_type": detected_type,
    }


def load_document_text(document_id: str) -> str:
    metadata_path = UPLOAD_DIR / f"{document_id}.metadata.json"
    if not metadata_path.exists():
        raise DocumentParserError(f"Document '{document_id}' was not found.")

    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    text = metadata.get("text")
    if not isinstance(text, str) or not text.strip():
        raise DocumentParserError(f"Document '{document_id}' does not contain extractable text.")
    return text


def extract_text_from_bytes(content: bytes, filename: str) -> str:
    detected_type = detect_type(filename)
    if detected_type == "pdf":
        return _extract_pdf_text(content)
    if detected_type == "json":
        decoded = content.decode("utf-8", errors="replace")
        try:
            return json.dumps(json.loads(decoded), ensure_ascii=False, indent=2)
        except json.JSONDecodeError:
            return decoded
    if detected_type == "html":
        decoded = content.decode("utf-8", errors="replace")
        without_tags = re.sub(r"<[^>]+>", " ", decoded)
        return html.unescape(re.sub(r"\s+", " ", without_tags)).strip()
    return content.decode("utf-8", errors="replace")


def _extract_pdf_text(content: bytes) -> str:
    try:
        import fitz
    except ImportError as exc:
        raise DocumentParserError(
            "PDF extraction requires PyMuPDF. Install it with 'pip install PyMuPDF' or upload text/html/json."
        ) from exc

    try:
        with fitz.open(stream=content, filetype="pdf") as document:
            pages = [page.get_text("text") for page in document]
    except Exception as exc:  # PyMuPDF raises several document-specific exception classes.
        raise DocumentParserError(f"PDF text extraction failed: {exc}") from exc

    text = "\n".join(page.strip() for page in pages if page.strip())
    if not text:
        raise DocumentParserError("PDF text extraction completed, but no text was found.")
    return text


def extract_financial_data(text: str, source_label: Optional[str] = None) -> ExtractedData:
    normalized = re.sub(r"\s+", " ", text)
    lower_text = normalized.casefold()

    data = ExtractedData(
        company_name=_find_company_name(normalized),
        fiscal_year=_find_year(normalized),
        balance_sheet_total=_find_amount(normalized, ["balance sheet total", "bilanzsumme"]),
        equity=_find_amount(normalized, ["equity", "eigenkapital"]),
        liabilities=_find_amount(normalized, ["liabilities", "verbindlichkeiten", "rückstellungen und verbindlichkeiten"]),
        revenue=_find_amount(normalized, ["revenue", "umsatz", "umsatzerlöse"]),
        net_income=_find_amount(normalized, ["net income", "jahresüberschuss", "jahresfehlbetrag", "net loss"]),
        going_concern_indicators=_find_terms(lower_text, GOING_CONCERN_TERMS),
        restructuring_or_crisis_keywords=_find_terms(lower_text, CRISIS_TERMS),
        extracted_from=source_label or "raw_text",
    )

    missing = [
        label
        for label, value in {
            "company_name": data.company_name,
            "fiscal_year": data.fiscal_year,
            "balance_sheet_total": data.balance_sheet_total,
            "equity": data.equity,
            "liabilities": data.liabilities,
            "revenue": data.revenue,
            "net_income": data.net_income,
        }.items()
        if value is None
    ]
    if missing:
        data.confidence_notes.append("Missing or unrecognized fields: " + ", ".join(missing))
    data.confidence_notes.append("Extraction is heuristic and should be checked against the original document.")
    return data


def _find_company_name(text: str) -> Optional[str]:
    patterns = [
        r"(?:company|unternehmen|firma)\s*[:\-]\s*([A-ZÄÖÜ][\wÄÖÜäöüß&.,\- ]{2,90})",
        r"\b([A-ZÄÖÜ][A-Za-zÄÖÜäöüß&.\- ]{2,80}\s(?:GmbH|AG|SE|KG|OHG|UG))\b",
    ]
    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            return match.group(1).strip(" .,-")
    return None


def _find_year(text: str) -> Optional[int]:
    patterns = [
        r"(?:fiscal year|geschäftsjahr|financial year)\s*[:\-]?\s*(20\d{2})",
        r"\b(20\d{2})\b",
    ]
    for pattern in patterns:
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if match:
            return int(match.group(1))
    return None


def _find_amount(text: str, labels: list[str]) -> Optional[float]:
    for label in labels:
        pattern = rf"{re.escape(label)}\s*(?:total)?\s*[:\-]?\s*(?:EUR|€)?\s*(-?\d[\d., ]*)"
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if match:
            return _parse_number(match.group(1))

        reversed_pattern = rf"(?:EUR|€)?\s*(-?\d[\d., ]*)\s*(?:EUR|€)?\s+{re.escape(label)}"
        match = re.search(reversed_pattern, text, flags=re.IGNORECASE)
        if match:
            return _parse_number(match.group(1))
    return None


def _parse_number(value: str) -> Optional[float]:
    cleaned = value.strip().replace(" ", "")
    if not cleaned:
        return None

    if "," in cleaned and "." in cleaned:
        if cleaned.rfind(",") > cleaned.rfind("."):
            cleaned = cleaned.replace(".", "").replace(",", ".")
        else:
            cleaned = cleaned.replace(",", "")
    elif "," in cleaned:
        parts = cleaned.split(",")
        cleaned = cleaned.replace(",", ".") if len(parts[-1]) <= 2 else cleaned.replace(",", "")
    elif cleaned.count(".") > 1:
        cleaned = cleaned.replace(".", "")

    try:
        return float(cleaned)
    except ValueError:
        return None


def _find_terms(lower_text: str, terms: list[str]) -> list[str]:
    matches: list[str] = []
    for term in terms:
        needle = term.casefold()
        start = lower_text.find(needle)
        while start != -1:
            context = lower_text[max(0, start - 60) : start + len(needle) + 40]
            if not _is_negated_context(context):
                matches.append(term)
                break
            start = lower_text.find(needle, start + len(needle))
    return matches


def _is_negated_context(context: str) -> bool:
    negation_markers = [
        "does not report",
        "does not indicate",
        "not report",
        "not indicate",
        "no material",
        "no going concern",
        "keine wesentliche",
        "keine hinweise",
        "nicht berichtet",
    ]
    return any(marker in context for marker in negation_markers)
