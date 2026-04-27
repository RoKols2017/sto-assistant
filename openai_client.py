import base64
import json
import logging
from io import BytesIO
from typing import Any

from openai import OpenAI
from pypdf import PdfReader

from config import settings
from utils.file_utils import is_pdf_bytes
from utils.prompts import (
    CLIENT_REPLY_AGENT_PROMPT_RU,
    INTAKE_AGENT_PROMPT_RU,
    SERVICE_CLASSIFIER_AGENT_PROMPT_RU,
    TICKET_AGENT_PROMPT_RU,
    VISION_AGENT_PROMPT_RU,
)


logger = logging.getLogger(__name__)


def _build_client() -> OpenAI:
    logger.debug(
        "[openai_client._build_client] Creating OpenAI client",
        extra={"has_base_url": bool(settings.openai_api_base)},
    )
    if settings.openai_api_base:
        return OpenAI(api_key=settings.openai_api_key, base_url=settings.openai_api_base)
    return OpenAI(api_key=settings.openai_api_key)


client = _build_client()


def _normalize_json_response(raw_text: str, fallback: dict[str, Any]) -> dict[str, Any]:
    logger.debug(
        "[openai_client._normalize_json_response] Normalizing JSON response",
        extra={"response_length": len(raw_text)},
    )
    candidate = raw_text.strip()
    if candidate.startswith("```"):
        candidate = candidate.strip("`")
        if candidate.lower().startswith("json"):
            candidate = candidate[4:].strip()

    try:
        parsed = json.loads(candidate)
        if isinstance(parsed, dict):
            return parsed
        logger.warning(
            "[openai_client._normalize_json_response] Parsed non-dict JSON, using fallback",
            extra={"parsed_type": type(parsed).__name__},
        )
        return fallback
    except json.JSONDecodeError:
        logger.warning(
            "[openai_client._normalize_json_response] Invalid JSON response, using fallback",
            extra={"preview": raw_text[:200]},
        )
        return fallback


def _chat_json(system_prompt: str, user_content: str, *, operation: str, model: str) -> dict[str, Any]:
    logger.info(
        "[openai_client._chat_json] Executing chat JSON operation",
        extra={"operation": operation, "model": model},
    )
    logger.debug(
        "[openai_client._chat_json] Request payload prepared",
        extra={"operation": operation, "content_length": len(user_content)},
    )
    try:
        completion = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_content},
            ],
            temperature=0.1,
        )
    except Exception as exc:
        logger.error(
            "[openai_client._chat_json] OpenAI request failed",
            extra={"operation": operation, "error": str(exc)},
        )
        raise

    raw_text = completion.choices[0].message.content or "{}"
    logger.debug(
        "[openai_client._chat_json] Response received",
        extra={"operation": operation, "response_length": len(raw_text)},
    )
    return _normalize_json_response(raw_text, fallback={})


def _vision_json(system_prompt: str, user_text: str, image_bytes: bytes, *, operation: str) -> dict[str, Any]:
    logger.info(
        "[openai_client._vision_json] Executing vision JSON operation",
        extra={"operation": operation, "model": settings.vision_model},
    )
    logger.debug(
        "[openai_client._vision_json] Vision payload prepared",
        extra={"operation": operation, "image_bytes": len(image_bytes), "text_length": len(user_text)},
    )
    image_b64 = base64.b64encode(image_bytes).decode("utf-8")
    image_url = f"data:image/jpeg;base64,{image_b64}"

    try:
        completion = client.chat.completions.create(
            model=settings.vision_model,
            messages=[
                {"role": "system", "content": system_prompt},
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": user_text},
                        {"type": "image_url", "image_url": {"url": image_url}},
                    ],
                },
            ],
            temperature=0.1,
        )
    except Exception as exc:
        logger.error(
            "[openai_client._vision_json] OpenAI vision request failed",
            extra={"operation": operation, "error": str(exc)},
        )
        raise

    raw_text = completion.choices[0].message.content or "{}"
    logger.debug(
        "[openai_client._vision_json] Vision response received",
        extra={"operation": operation, "response_length": len(raw_text)},
    )
    return _normalize_json_response(raw_text, fallback={})


def transcribe_audio(audio_bytes: bytes) -> str:
    logger.info(
        "[openai_client.transcribe_audio] Sending audio to STT",
        extra={"model": settings.stt_model},
    )
    logger.debug(
        "[openai_client.transcribe_audio] STT payload prepared",
        extra={"audio_bytes": len(audio_bytes)},
    )
    buffer = BytesIO(audio_bytes)
    buffer.name = "voice.ogg"

    try:
        transcription = client.audio.transcriptions.create(
            model=settings.stt_model,
            file=buffer,
            response_format="text",
            language="ru",
        )
    except Exception as exc:
        logger.error(
            "[openai_client.transcribe_audio] STT request failed",
            extra={"error": str(exc)},
        )
        raise

    if isinstance(transcription, str):
        text = transcription
    else:
        text = getattr(transcription, "text", "")

    logger.info(
        "[openai_client.transcribe_audio] STT completed",
        extra={"text_length": len(text)},
    )
    return text.strip()


def analyze_text_request(user_text: str) -> dict[str, Any]:
    return _chat_json(
        INTAKE_AGENT_PROMPT_RU,
        user_text,
        operation="intake_text",
        model=settings.gpt_model,
    )


def analyze_image_request(image_bytes: bytes, user_text: str | None = None) -> dict[str, Any]:
    request_text = user_text or "Проанализируй фото клиента для заявки в СТО."
    return _vision_json(
        VISION_AGENT_PROMPT_RU,
        request_text,
        image_bytes,
        operation="vision_image",
    )


def _extract_pdf_text(pdf_bytes: bytes) -> str:
    logger.debug(
        "[openai_client._extract_pdf_text] Extracting text from PDF",
        extra={"pdf_bytes": len(pdf_bytes)},
    )
    reader = PdfReader(BytesIO(pdf_bytes))
    pages: list[str] = []
    for page in reader.pages[:5]:
        try:
            pages.append(page.extract_text() or "")
        except Exception as exc:
            logger.warning(
                "[openai_client._extract_pdf_text] Failed to extract PDF page text",
                extra={"error": str(exc)},
            )
    text = "\n\n".join(pages).strip()
    return text or "Текст из PDF не извлечён. Определи, каких данных не хватает для заявки в СТО."


def analyze_document_request(file_bytes: bytes, user_text: str | None = None) -> dict[str, Any]:
    logger.info(
        "[openai_client.analyze_document_request] Analyzing document",
        extra={"bytes": len(file_bytes), "is_pdf": is_pdf_bytes(file_bytes)},
    )
    if is_pdf_bytes(file_bytes):
        document_text = _extract_pdf_text(file_bytes)
        content = (
            (user_text or "")
            + "\n\n"
            + "Текст документа или скана:\n"
            + document_text
        ).strip()
        return _chat_json(
            VISION_AGENT_PROMPT_RU,
            content,
            operation="document_pdf",
            model=settings.gpt_model,
        )

    return analyze_image_request(file_bytes, user_text=user_text)


def classify_service_request(extracted_data: dict[str, Any]) -> dict[str, Any]:
    return _chat_json(
        SERVICE_CLASSIFIER_AGENT_PROMPT_RU,
        json.dumps(extracted_data, ensure_ascii=False),
        operation="service_classifier",
        model=settings.gpt_model,
    )


def build_ticket_payload_request(
    extracted_data: dict[str, Any],
    classification_data: dict[str, Any],
) -> dict[str, Any]:
    payload = {
        "extracted_data": extracted_data,
        "classification": classification_data,
    }
    return _chat_json(
        TICKET_AGENT_PROMPT_RU,
        json.dumps(payload, ensure_ascii=False),
        operation="ticket_builder",
        model=settings.gpt_model,
    )


def build_client_reply_request(ticket_payload: dict[str, Any]) -> dict[str, Any]:
    return _chat_json(
        CLIENT_REPLY_AGENT_PROMPT_RU,
        json.dumps(ticket_payload, ensure_ascii=False),
        operation="client_reply",
        model=settings.gpt_model,
    )


def generate_voice_reply(text: str) -> bytes:
    logger.info(
        "[openai_client.generate_voice_reply] Generating TTS reply",
        extra={"model": settings.tts_model},
    )
    logger.debug(
        "[openai_client.generate_voice_reply] TTS payload prepared",
        extra={"text_length": len(text)},
    )
    try:
        response = client.audio.speech.create(
            model=settings.tts_model,
            voice=settings.tts_voice,
            input=text,
            response_format="mp3",
        )
    except Exception as exc:
        logger.error(
            "[openai_client.generate_voice_reply] TTS request failed",
            extra={"error": str(exc)},
        )
        raise

    if isinstance(response, (bytes, bytearray)):
        audio_bytes = bytes(response)
    elif hasattr(response, "read"):
        audio_bytes = response.read()
    else:
        audio_bytes = bytes(response)

    logger.info(
        "[openai_client.generate_voice_reply] TTS completed",
        extra={"audio_bytes": len(audio_bytes)},
    )
    return audio_bytes
