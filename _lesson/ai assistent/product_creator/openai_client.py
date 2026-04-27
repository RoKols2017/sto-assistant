import base64
import logging
from io import BytesIO

import requests
from openai import AsyncOpenAI

from config import settings


logger = logging.getLogger(__name__)


def _build_client() -> AsyncOpenAI:
    if settings.openai_api_base:
        return AsyncOpenAI(api_key=settings.openai_api_key, base_url=settings.openai_api_base)
    return AsyncOpenAI(api_key=settings.openai_api_key)


client = _build_client()


async def transcribe_audio(audio_bytes: bytes) -> str:
    """Транскрибирует голосовое описание товара в текст."""
    logger.info("product_creator: STT, размер аудио=%d байт", len(audio_bytes))
    buffer = BytesIO(audio_bytes)
    buffer.name = "audio.ogg"

    transcription = await client.audio.transcriptions.create(
        model=settings.stt_model,
        file=buffer,
        response_format="text",
        language="ru",
    )

    if isinstance(transcription, str):
        text = transcription
    else:
        text = getattr(transcription, "text", "")

    logger.info("product_creator: STT готово, длина текста=%d", len(text))
    return text


async def generate_product_description(raw_description: str) -> str:
    """
    Генерирует продающее описание товара по краткому вводу пользователя.
    """
    logger.info("product_creator: генерация описания товара, сырой ввод=%r", raw_description[:200])
    system_prompt = (
        "Ты маркетолог и копирайтер для интернет‑магазина.\n"
        "На основе короткого описания товара составь продающее описание на русском языке:\n"
        "- 2–3 предложения выгоды для клиента;\n"
        "- список из 3–7 ключевых преимуществ (маркированный список);\n"
        "- в конце призыв к действию.\n"
        "Тон — дружелюбный, но без лишней 'воды'."
    )
    completion = await client.chat.completions.create(
        model=settings.gpt_model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": raw_description},
        ],
        temperature=0.7,
    )
    text = completion.choices[0].message.content or ""
    logger.info("product_creator: описание товара получено, длина=%d", len(text))
    return text


async def generate_product_image(raw_description: str) -> bytes:
    """
    Генерирует изображение товара для карточки в интернет‑магазине.
    Возвращает байты изображения, готовые для отправки в Telegram.
    """
    prompt = (
        "Фотографический рендер товара для интернет‑магазина, на нейтральном фоне, "
        "хорошее освещение, фокус на продукте. Описание товара: " + raw_description
    )
    logger.info("product_creator: генерация изображения товара, промпт=%r", prompt[:200])
    response = await client.images.generate(
        model=settings.image_model,
        prompt=prompt,
        size="1024x1024",
        n=1,
    )
    data = response.data[0]

    b64 = getattr(data, "b64_json", None)
    if b64:
        image_bytes = base64.b64decode(b64)
        logger.info("product_creator: картинка из base64, размер=%d байт", len(image_bytes))
        return image_bytes

    url = getattr(data, "url", None)
    if url:
        resp = requests.get(url, timeout=30)
        resp.raise_for_status()
        image_bytes = resp.content
        logger.info("product_creator: картинка скачана по URL, размер=%d байт", len(image_bytes))
        return image_bytes

    logger.error("product_creator: не удалось получить данные сгенерированного изображения")
    raise RuntimeError("Не удалось получить данные сгенерированного изображения.")


