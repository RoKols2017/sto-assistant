import logging
from typing import Any

from services.safety_service import build_fallback_client_reply


logger = logging.getLogger(__name__)


def _format_list(items: list[str]) -> str:
    if not items:
        return "- не указано"
    return "\n".join(f"- {item}" for item in items)


def _build_client_label(metadata: dict[str, Any]) -> str:
    full_name = (metadata.get("full_name") or "").strip()
    username = (metadata.get("username") or "").strip()
    if username:
        username = f"@{username}"
    parts = [part for part in (full_name, username) if part]
    return " ".join(parts) or "не указано"


def format_admin_ticket(ticket_payload: dict[str, Any], metadata: dict[str, Any]) -> str:
    logger.info(
        "[ticket_service.format_admin_ticket] Formatting admin ticket",
        extra={"service_type": ticket_payload.get("service_type")},
    )
    lines = [
        "Заявка для администратора STO Assistant",
        "",
        f"Клиент: {_build_client_label(metadata)}",
        f"Chat ID: {metadata.get('chat_id', 'не указано')}",
        f"Тип обращения: {ticket_payload.get('service_type', 'другое')}",
        f"Автомобиль: {ticket_payload.get('vehicle') or 'не указано'}",
        f"VIN: {ticket_payload.get('vin') or 'не указан'}",
        "",
        "Проблема / пожелание клиента:",
        ticket_payload.get("customer_problem") or "не указано",
        "",
        "Симптомы:",
        _format_list(ticket_payload.get("known_symptoms", [])),
        "",
        "Видимые повреждения:",
        _format_list(ticket_payload.get("visible_damage", [])),
        "",
        "Индикаторы панели:",
        _format_list(ticket_payload.get("dashboard_indicators", [])),
        "",
        f"Срочность: {ticket_payload.get('urgency') or 'не указана'}",
        "",
        "Что нужно уточнить:",
        _format_list(ticket_payload.get("missing_information", [])),
        "",
        "Уточняющие вопросы клиенту:",
        _format_list(ticket_payload.get("clarifying_questions", [])),
        "",
        f"Рекомендуемое действие: {ticket_payload.get('recommended_action') or 'Уточнить детали и предложить запись.'}",
        "",
        "Вложения:",
        _format_list(ticket_payload.get("attachments", [])),
    ]

    confidence_notes = ticket_payload.get("confidence_notes", [])
    if confidence_notes:
        lines.extend(["", "Замечания по качеству данных:", _format_list(confidence_notes)])

    return "\n".join(lines)


def format_client_reply(raw_reply_payload: dict[str, Any], ticket_payload: dict[str, Any]) -> str:
    logger.info("[ticket_service.format_client_reply] Formatting client reply")
    reply_text = (raw_reply_payload.get("reply_text") or "").strip()
    if reply_text:
        return reply_text
    logger.warning("[ticket_service.format_client_reply] Empty LLM reply, using fallback text")
    return build_fallback_client_reply(ticket_payload)
