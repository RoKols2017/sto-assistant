import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from services.safety_service import normalize_classification, normalize_extracted_data
from utils.file_utils import build_attachment_summary, detect_document_kind


def test_normalize_classification_maps_aliases():
    normalized = normalize_classification({"service_type": "parts", "reason": "VIN и колодки"})

    assert normalized["service_type"] == "подбор запчастей"
    assert normalized["reason"] == "VIN и колодки"


def test_normalize_extracted_data_keeps_attachment_summary():
    raw = {
        "customer_request": "Нужна мойка",
        "symptoms": None,
        "visible_damage": None,
        "dashboard_indicators": None,
        "missing_information": ["Удобное время"],
    }

    normalized = normalize_extracted_data(
        raw,
        source_type="text",
        source_text="Нужна мойка",
        attachment_summary="Тип вложения: text",
    )

    assert normalized["customer_request"] == "Нужна мойка"
    assert "Тип вложения: text" in normalized["attachment_summary"]


def test_detect_document_kind_by_signature_and_summary():
    pdf_bytes = b"%PDF-1.4 sample"
    kind = detect_document_kind(pdf_bytes, "application/octet-stream", "scan.bin")
    summary = build_attachment_summary(kind, "scan.bin", "application/octet-stream")

    assert kind == "pdf"
    assert "Тип вложения: pdf" in summary
