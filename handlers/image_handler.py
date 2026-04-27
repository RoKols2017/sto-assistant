import logging

from telebot.types import Message

from config import settings
from openai_client import generate_voice_reply
from services.intake_service import process_image_message
from utils.file_utils import build_attachment_summary, download_file_as_bytes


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
    @bot.message_handler(content_types=["photo"])
    def handle_photo(message: Message) -> None:
        logger.info(
            "[image_handler.handle_photo] Received photo",
            extra={"chat_id": message.chat.id, "user_id": getattr(message.from_user, "id", None)},
        )
        try:
            photo = message.photo[-1]
            file_bytes = download_file_as_bytes(bot, photo.file_id)
            metadata = _build_metadata(message)
            metadata["attachment_summary"] = build_attachment_summary("photo")

            result = process_image_message(file_bytes, message.caption, metadata)
            bot.send_message(message.chat.id, result["client_reply_text"])
            bot.send_message(settings.admin_chat_id, result["admin_ticket_text"])
            bot.send_message(message.chat.id, "Заявка передана администратору.")

            if settings.enable_tts:
                audio_bytes = generate_voice_reply(result["client_reply_text"])
                bot.send_voice(message.chat.id, audio_bytes)
        except Exception as exc:
            logger.error(
                "[image_handler.handle_photo] Failed to process photo",
                extra={"chat_id": message.chat.id, "error": str(exc)},
            )
            bot.send_message(
                message.chat.id,
                "Не удалось обработать фото. Попробуйте отправить более чёткое изображение или добавьте текстовое описание проблемы.",
            )
