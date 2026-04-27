import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from services.safety_service import sanitize_ticket_payload
from services.ticket_service import format_admin_ticket, format_client_reply


def test_sanitize_ticket_payload_adds_required_missing_fields():
    extracted = {
        "vehicle_make_model": "",
        "vehicle_year": "",
        "vin": "",
        "issue_description": "Плохо заводится",
        "customer_request": "Хочу записаться на диагностику",
        "symptoms": ["Плохо заводится", "Горит Check Engine"],
        "visible_damage": [],
        "dashboard_indicators": ["Check Engine"],
        "urgency": "не указана",
        "missing_information": [],
        "clarifying_questions": [],
        "attachment_summary": ["Тип вложения: voice"],
        "confidence_notes": [],
    }
    classification = {"service_type": "диагностика", "reason": "Есть явные симптомы неисправности"}
    raw_ticket = {
        "customer_problem": "Плохо заводится, горит Check Engine",
        "recommended_action": "Предложить визит на диагностику.",
    }

    payload = sanitize_ticket_payload(extracted, classification, raw_ticket)

    assert payload["service_type"] == "диагностика"
    assert "Марка и модель автомобиля" in payload["missing_information"]
    assert "Год выпуска" in payload["missing_information"]
    assert "VIN" in payload["missing_information"]
    assert "Удобное время визита" in payload["missing_information"]


def test_format_admin_ticket_and_client_reply_fallback():
    ticket_payload = {
        "service_type": "подбор запчастей",
        "vehicle": "Ford Focus 2012",
        "vin": "XTA00000000000000",
        "customer_problem": "Нужны передние тормозные колодки",
        "known_symptoms": [],
        "visible_damage": [],
        "dashboard_indicators": [],
        "urgency": "средняя",
        "missing_information": ["Оригинал или аналог запчастей"],
        "clarifying_questions": ["Предпочитаете оригинал или аналог?"],
        "recommended_action": "Уточнить артикул и предложить варианты.",
        "attachments": ["Тип вложения: photo"],
        "confidence_notes": [],
    }
    metadata = {"full_name": "Иван Клиент", "username": "client", "chat_id": 42}

    admin_text = format_admin_ticket(ticket_payload, metadata)
    client_text = format_client_reply({}, ticket_payload)

    assert "Тип обращения: подбор запчастей" in admin_text
    assert "VIN: XTA00000000000000" in admin_text
    assert "Оригинал или аналог запчастей" in client_text
