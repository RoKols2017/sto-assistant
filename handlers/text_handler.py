import logging

from telebot.types import Message

from config import settings
from services.intake_service import process_text_message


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
    @bot.message_handler(content_types=["text"])
    def handle_text(message: Message) -> None:
        if message.text and message.text.startswith("/"):
            return

        logger.info(
            "[text_handler.handle_text] Received text message",
            extra={"chat_id": message.chat.id, "user_id": getattr(message.from_user, "id", None)},
        )
        logger.debug(
            "[text_handler.handle_text] Processing text request",
            extra={"text_length": len((message.text or "").strip())},
        )
        try:
            result = process_text_message(message.text or "", _build_metadata(message))
            bot.send_message(message.chat.id, result["client_reply_text"])
            bot.send_message(settings.admin_chat_id, result["admin_ticket_text"])
            bot.send_message(message.chat.id, "Заявка передана администратору.")
        except Exception as exc:
            logger.error(
                "[text_handler.handle_text] Failed to process text message",
                extra={"chat_id": message.chat.id, "error": str(exc)},
            )
            bot.send_message(
                message.chat.id,
                "Не удалось обработать сообщение. Попробуйте ещё раз или отправьте больше деталей по автомобилю и проблеме.",
            )
