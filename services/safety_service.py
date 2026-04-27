import logging
from typing import Any


logger = logging.getLogger(__name__)


VALID_SERVICE_TYPES = {
    "диагностика",
    "ремонт",
    "кузовной ремонт",
    "мойка",
    "подбор запчастей",
    "гарантия",
    "другое",
}


def _normalize_string(value: Any) -> str:
    if value is None:
        return ""
    text = str(value).strip()
    if text.lower() in {"none", "null", "unknown", "неизвестно", "n/a"}:
        return ""
    return text


def _normalize_list(value: Any) -> list[str]:
    if value is None:
        return []
    if isinstance(value, list):
        items = value
    else:
        items = [value]

    normalized: list[str] = []
    for item in items:
        text = _normalize_string(item)
        if text and text not in normalized:
            normalized.append(text)
    return normalized


def normalize_extracted_data(raw_data: dict[str, Any], *, source_type: str, source_text: str, attachment_summary: str) -> dict[str, Any]:
    logger.debug(
        "[safety_service.normalize_extracted_data] Normalizing extracted data",
        extra={"source_type": source_type},
    )
    normalized = {
        "source_type": source_type,
        "source_text": source_text.strip(),
        "customer_request": _normalize_string(raw_data.get("customer_request")) or source_text.strip(),
        "vehicle_make_model": _normalize_string(raw_data.get("vehicle_make_model")),
        "vehicle_year": _normalize_string(raw_data.get("vehicle_year")),
        "vin": _normalize_string(raw_data.get("vin")),
        "issue_description": _normalize_string(raw_data.get("issue_description")),
        "symptoms": _normalize_list(raw_data.get("symptoms")),
        "visible_damage": _normalize_list(raw_data.get("visible_damage")),
        "dashboard_indicators": _normalize_list(raw_data.get("dashboard_indicators")),
        "requested_service": _normalize_string(raw_data.get("requested_service")),
        "urgency": _normalize_string(raw_data.get("urgency")) or "не указана",
        "parts_details": _normalize_list(raw_data.get("parts_details")),
        "warranty_context": _normalize_string(raw_data.get("warranty_context")),
        "missing_information": _normalize_list(raw_data.get("missing_information")),
        "clarifying_questions": _normalize_list(raw_data.get("clarifying_questions")),
        "confidence_notes": _normalize_list(raw_data.get("confidence_notes")),
        "attachment_summary": _normalize_list(raw_data.get("attachment_summary")),
    }

    if attachment_summary and attachment_summary not in normalized["attachment_summary"]:
        normalized["attachment_summary"].append(attachment_summary)

    logger.info(
        "[safety_service.normalize_extracted_data] Extracted data normalized",
        extra={
            "source_type": source_type,
            "symptoms": len(normalized["symptoms"]),
            "missing": len(normalized["missing_information"]),
        },
    )
    return normalized


def normalize_classification(raw_data: dict[str, Any]) -> dict[str, str]:
    logger.debug("[safety_service.normalize_classification] Normalizing classification")
    raw_type = _normalize_string(raw_data.get("service_type")).lower()
    aliases = {
        "diagnostics": "диагностика",
        "repair": "ремонт",
        "body_repair": "кузовной ремонт",
        "car_wash": "мойка",
        "parts": "подбор запчастей",
        "warranty": "гарантия",
        "other": "другое",
    }
    service_type = aliases.get(raw_type, raw_type)
    if service_type not in VALID_SERVICE_TYPES:
        logger.warning(
            "[safety_service.normalize_classification] Unknown service type, falling back to 'другое'",
            extra={"service_type": raw_type},
        )
        service_type = "другое"

    return {
        "service_type": service_type,
        "reason": _normalize_string(raw_data.get("reason")),
    }


def _build_vehicle_label(extracted_data: dict[str, Any]) -> str:
    parts = [extracted_data.get("vehicle_make_model", ""), extracted_data.get("vehicle_year", "")]
    vehicle = " ".join(part for part in parts if part).strip()
    return vehicle or "не указано"


def compute_missing_information(extracted_data: dict[str, Any], classification_data: dict[str, Any]) -> list[str]:
    missing = list(extracted_data.get("missing_information", []))
    if not extracted_data.get("vehicle_make_model"):
        missing.append("Марка и модель автомобиля")
    if not extracted_data.get("vehicle_year"):
        missing.append("Год выпуска")
    if not extracted_data.get("vin"):
        missing.append("VIN")

    service_type = classification_data.get("service_type")
    if service_type in {"диагностика", "ремонт", "кузовной ремонт"}:
        missing.append("Удобное время визита")
    if service_type == "подбор запчастей":
        missing.append("Оригинал или аналог запчастей")

    unique_missing: list[str] = []
    for item in missing:
        text = _normalize_string(item)
        if text and text not in unique_missing:
            unique_missing.append(text)
    return unique_missing


def sanitize_ticket_payload(
    extracted_data: dict[str, Any],
    classification_data: dict[str, Any],
    raw_ticket_payload: dict[str, Any],
) -> dict[str, Any]:
    logger.debug("[safety_service.sanitize_ticket_payload] Sanitizing ticket payload")
    payload = {
        "service_type": classification_data["service_type"],
        "vehicle": _normalize_string(raw_ticket_payload.get("vehicle")) or _build_vehicle_label(extracted_data),
        "vin": _normalize_string(raw_ticket_payload.get("vin")) or extracted_data.get("vin", ""),
        "customer_problem": _normalize_string(raw_ticket_payload.get("customer_problem"))
        or extracted_data.get("issue_description")
        or extracted_data.get("customer_request", ""),
        "known_symptoms": _normalize_list(raw_ticket_payload.get("known_symptoms")) or extracted_data.get("symptoms", []),
        "visible_damage": _normalize_list(raw_ticket_payload.get("visible_damage")) or extracted_data.get("visible_damage", []),
        "dashboard_indicators": _normalize_list(raw_ticket_payload.get("dashboard_indicators")) or extracted_data.get("dashboard_indicators", []),
        "urgency": _normalize_string(raw_ticket_payload.get("urgency")) or extracted_data.get("urgency", "не указана"),
        "missing_information": compute_missing_information(extracted_data, classification_data),
        "clarifying_questions": _normalize_list(raw_ticket_payload.get("clarifying_questions")) or extracted_data.get("clarifying_questions", []),
        "recommended_action": _normalize_string(raw_ticket_payload.get("recommended_action")) or "Связаться с клиентом и уточнить детали перед записью.",
        "attachments": _normalize_list(raw_ticket_payload.get("attachments")) or extracted_data.get("attachment_summary", []),
        "confidence_notes": _normalize_list(raw_ticket_payload.get("confidence_notes")) or extracted_data.get("confidence_notes", []),
    }

    logger.info(
        "[safety_service.sanitize_ticket_payload] Ticket payload sanitized",
        extra={
            "service_type": payload["service_type"],
            "missing": len(payload["missing_information"]),
        },
    )
    return payload


def build_fallback_client_reply(ticket_payload: dict[str, Any]) -> str:
    logger.debug("[safety_service.build_fallback_client_reply] Building fallback client reply")
    service_type = ticket_payload.get("service_type", "обращение")
    problem = ticket_payload.get("customer_problem") or "ваше обращение"
    missing = ticket_payload.get("missing_information", [])[:3]
    reply = [f"Спасибо, мы приняли заявку на {service_type}.", f"Кратко зафиксировали: {problem}."]
    if missing:
        reply.append("Чтобы быстрее помочь, уточните: " + ", ".join(missing) + ".")
    else:
        reply.append("Администратор свяжется с вами для подтверждения деталей.")
    return " ".join(reply)
