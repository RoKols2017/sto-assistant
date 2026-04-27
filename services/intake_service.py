import logging
from typing import Any

from openai_client import (
    analyze_document_request,
    analyze_image_request,
    analyze_text_request,
    build_client_reply_request,
    build_ticket_payload_request,
    classify_service_request,
)
from services.safety_service import (
    normalize_classification,
    normalize_extracted_data,
    sanitize_ticket_payload,
)
from services.ticket_service import format_admin_ticket, format_client_reply


logger = logging.getLogger(__name__)


def _finalize_result(
    extracted_raw: dict[str, Any],
    *,
    source_type: str,
    source_text: str,
    attachment_summary: str,
    metadata: dict[str, Any],
) -> dict[str, Any]:
    logger.info(
        "[intake_service._finalize_result] Finalizing intake pipeline",
        extra={"source_type": source_type},
    )
    extracted_data = normalize_extracted_data(
        extracted_raw,
        source_type=source_type,
        source_text=source_text,
        attachment_summary=attachment_summary,
    )
    logger.debug(
        "[intake_service._finalize_result] Running service classifier",
        extra={"source_type": source_type},
    )
    classification_raw = classify_service_request(extracted_data)
    classification = normalize_classification(classification_raw)

    logger.debug(
        "[intake_service._finalize_result] Building admin ticket payload",
        extra={"service_type": classification['service_type']},
    )
    ticket_raw = build_ticket_payload_request(extracted_data, classification)
    ticket_payload = sanitize_ticket_payload(extracted_data, classification, ticket_raw)

    logger.debug(
        "[intake_service._finalize_result] Building client reply payload",
        extra={"service_type": classification['service_type']},
    )
    reply_raw = build_client_reply_request(ticket_payload)

    admin_ticket_text = format_admin_ticket(ticket_payload, metadata)
    client_reply_text = format_client_reply(reply_raw, ticket_payload)

    logger.info(
        "[intake_service._finalize_result] Intake payload completed",
        extra={
            "service_type": classification["service_type"],
            "missing_count": len(ticket_payload.get("missing_information", [])),
        },
    )
    return {
        "extracted_data": extracted_data,
        "classification": classification,
        "ticket_payload": ticket_payload,
        "admin_ticket_text": admin_ticket_text,
        "client_reply_text": client_reply_text,
    }


def process_text_message(user_text: str, metadata: dict[str, Any]) -> dict[str, Any]:
    logger.info(
        "[intake_service.process_text_message] Starting text intake",
        extra={"chat_id": metadata.get("chat_id")},
    )
    extracted_raw = analyze_text_request(user_text)
    return _finalize_result(
        extracted_raw,
        source_type="text",
        source_text=user_text,
        attachment_summary="",
        metadata=metadata,
    )


def process_voice_message(transcription: str, metadata: dict[str, Any]) -> dict[str, Any]:
    logger.info(
        "[intake_service.process_voice_message] Starting voice intake",
        extra={"chat_id": metadata.get("chat_id")},
    )
    extracted_raw = analyze_text_request(transcription)
    return _finalize_result(
        extracted_raw,
        source_type="voice",
        source_text=transcription,
        attachment_summary=metadata.get("attachment_summary", ""),
        metadata=metadata,
    )


def process_image_message(image_bytes: bytes, caption: str | None, metadata: dict[str, Any]) -> dict[str, Any]:
    logger.info(
        "[intake_service.process_image_message] Starting image intake",
        extra={"chat_id": metadata.get("chat_id")},
    )
    source_text = caption or ""
    extracted_raw = analyze_image_request(image_bytes, user_text=source_text)
    return _finalize_result(
        extracted_raw,
        source_type="photo",
        source_text=source_text,
        attachment_summary=metadata.get("attachment_summary", ""),
        metadata=metadata,
    )


def process_document_message(
    file_bytes: bytes,
    caption: str | None,
    file_name: str | None,
    mime_type: str | None,
    metadata: dict[str, Any],
) -> dict[str, Any]:
    logger.info(
        "[intake_service.process_document_message] Starting document intake",
        extra={"chat_id": metadata.get("chat_id"), "file_name": file_name, "mime_type": mime_type},
    )
    source_text = caption or ""
    extracted_raw = analyze_document_request(file_bytes, user_text=source_text)
    return _finalize_result(
        extracted_raw,
        source_type="document",
        source_text=source_text,
        attachment_summary=metadata.get("attachment_summary", ""),
        metadata=metadata,
    )
