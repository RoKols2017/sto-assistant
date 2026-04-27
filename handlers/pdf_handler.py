import logging

from telebot.types import Message

from config import settings
from services.intake_service import process_document_message
from utils.file_utils import build_attachment_summary, detect_document_kind, download_file_as_bytes


logger = logging.getLogger(__name__)


def _build_metadata(message: Message) -> dict:
    full_name = " ".join(
        part
        for part in [getattr(message.from_user, "first_name", None), getattr(message.from_user, "last_name", None)]
        if part
    ).strip()
    return {
        "chat_id": message.chat.id,
        "user_id": getattr(message.from_user, "id", None),
        "username": getattr(message.from_user, "username", None),
        "full_name": full_name,
    }


def register(bot) -> None:
    @bot.message_handler(content_types=["document"])
    def handle_document(message: Message) -> None:
        document = message.document
        if document is None:
            return

        logger.info(
            "[pdf_handler.handle_document] Received document",
            extra={
                "chat_id": message.chat.id,
                "user_id": getattr(message.from_user, "id", None),
                "file_name": getattr(document, "file_name", None),
                "mime_type": getattr(document, "mime_type", None),
            },
        )
        try:
            file_bytes = download_file_as_bytes(bot, document.file_id)
            kind = detect_document_kind(file_bytes, document.mime_type, document.file_name)
            if kind == "unsupported":
                logger.warning(
                    "[pdf_handler.handle_document] Unsupported document type",
                    extra={"mime_type": document.mime_type, "file_name": document.file_name},
                )
                bot.send_message(
                    message.chat.id,
                    "Пока поддерживаются PDF и изображения-документы. Попробуйте отправить PDF или фото/скан как изображение.",
                )
                return

            metadata = _build_metadata(message)
            metadata["attachment_summary"] = build_attachment_summary(kind, document.file_name, document.mime_type)
            result = process_document_message(
                file_bytes,
                getattr(message, "caption", None),
                document.file_name,
                document.mime_type,
                metadata,
            )
            bot.send_message(message.chat.id, result["client_reply_text"])
            bot.send_message(settings.admin_chat_id, result["admin_ticket_text"])
        except Exception as exc:
            logger.error(
                "[pdf_handler.handle_document] Failed to process document",
                extra={"chat_id": message.chat.id, "error": str(exc)},
            )
            bot.send_message(
                message.chat.id,
                "Не удалось обработать документ. Попробуйте PDF получше или приложите краткое описание проблемы текстом.",
            )
