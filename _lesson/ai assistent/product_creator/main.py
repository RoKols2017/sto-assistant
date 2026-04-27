import asyncio
import logging

import telebot
from telebot.types import Message

from config import settings
from openai_client import (
    generate_product_description,
    generate_product_image,
    transcribe_audio,
)


if not settings.telegram_token:
    raise RuntimeError("TELEGRAM_BOT_TOKEN_PRODUCT is not set.")


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

bot = telebot.TeleBot(settings.telegram_token, parse_mode="HTML")


@bot.message_handler(commands=["start"])
def handle_start(message: Message) -> None:
    """Приветственное сообщение для товарного бота."""
    logger.info("product_creator: /start от user_id=%s", getattr(message.from_user, "id", None))
    bot.send_message(
        message.chat.id,
        "🛒 Привет! Я бот для создания карточек товаров.\n\n"
        "Отправь мне голосовое сообщение с описанием товара (что это, для кого, ключевые особенности),\n"
        "а я сгенерирую продающее описание и изображение для карточки.\n\n"
        "Также можно просто прислать текстовое описание.",
    )


@bot.message_handler(content_types=["voice"])
def handle_product_voice(message: Message) -> None:
    """Обработка голосовых описаний товара: STT → маркетинговый текст + картинка."""
    voice = message.voice
    if voice is None:
        return

    logger.info(
        "product_creator: голосовое описание от user_id=%s, duration=%s",
        getattr(message.from_user, "id", None),
        getattr(voice, "duration", None),
    )

    file_info = bot.get_file(voice.file_id)
    audio_bytes = bot.download_file(file_info.file_path)

    raw_description = asyncio.run(transcribe_audio(audio_bytes))
    if not raw_description:
        logger.warning("product_creator: не удалось распознать голосовое описание товара")
        bot.send_message(message.chat.id, "Не удалось распознать голосовое сообщение с описанием товара.")
        return

    logger.info("product_creator: распознанное описание товара=%r", raw_description[:200])
    bot.send_message(message.chat.id, "Создаю продающее описание и изображение товара…")

    marketing_text = asyncio.run(generate_product_description(raw_description))
    image_bytes = asyncio.run(generate_product_image(raw_description))

    bot.send_message(message.chat.id, marketing_text)
    bot.send_photo(message.chat.id, image_bytes, caption="Предложение для карточки товара.")


@bot.message_handler(content_types=["text"])
def handle_product_text(message: Message) -> None:
    """Обработка текстовых описаний товаров: маркетинговый текст + картинка."""
    raw_description = (message.text or "").strip()
    if not raw_description or raw_description.startswith("/"):
        return

    logger.info(
        "product_creator: текстовый запрос от user_id=%s, описание=%r",
        getattr(message.from_user, "id", None),
        raw_description[:200],
    )
    bot.send_message(message.chat.id, "Создаю продающее описание и изображение товара…")

    marketing_text = asyncio.run(generate_product_description(raw_description))
    image_bytes = asyncio.run(generate_product_image(raw_description))

    bot.send_message(message.chat.id, marketing_text)
    bot.send_photo(message.chat.id, image_bytes, caption="Предложение для карточки товара.")


if __name__ == "__main__":
    logger.info("product_creator: бот запущен")
    bot.infinity_polling()


