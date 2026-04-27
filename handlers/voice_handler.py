import logging

from telebot.types import Message

from config import settings
from openai_client import generate_voice_reply, transcribe_audio
from services.intake_service import process_voice_message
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
    @bot.message_handler(content_types=["voice"])
    def handle_voice(message: Message) -> None:
        voice = message.voice
        if voice is None:
            return

        logger.info(
            "[voice_handler.handle_voice] Received voice message",
            extra={
                "chat_id": message.chat.id,
                "user_id": getattr(message.from_user, "id", None),
                "duration": getattr(voice, "duration", None),
            },
        )
        try:
            audio_bytes = download_file_as_bytes(bot, voice.file_id)
            transcription = transcribe_audio(audio_bytes)
            if not transcription:
                logger.warning(
                    "[voice_handler.handle_voice] Empty transcription",
                    extra={"chat_id": message.chat.id},
                )
                bot.send_message(
                    message.chat.id,
                    "Не удалось распознать голосовое сообщение. Попробуйте отправить его ещё раз или напишите текстом.",
                )
                return

            metadata = _build_metadata(message)
            metadata["attachment_summary"] = build_attachment_summary("voice")
            result = process_voice_message(transcription, metadata)
            bot.send_message(message.chat.id, result["client_reply_text"])
            bot.send_message(settings.admin_chat_id, result["admin_ticket_text"])
            bot.send_message(message.chat.id, "Заявка передана администратору.")

            if settings.enable_tts:
                voice_reply = generate_voice_reply(result["client_reply_text"])
                bot.send_voice(message.chat.id, voice_reply)
        except Exception as exc:
            logger.error(
                "[voice_handler.handle_voice] Failed to process voice message",
                extra={"chat_id": message.chat.id, "error": str(exc)},
            )
            bot.send_message(
                message.chat.id,
                "Не удалось обработать голосовое сообщение. Попробуйте ещё раз или отправьте текстовое описание проблемы.",
            )
