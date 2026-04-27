import os
from dataclasses import dataclass

from dotenv import load_dotenv


load_dotenv()


@dataclass
class Settings:
    """Конфигурация товарного бота."""

    telegram_token: str = os.getenv("TELEGRAM_BOT_TOKEN_PRODUCT", "")
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    openai_api_base: str | None = os.getenv("OPENAI_API_BASE") or None

    gpt_model: str = os.getenv("OPENAI_GPT_MODEL", "gpt-4o-mini")
    image_model: str = os.getenv("OPENAI_IMAGE_MODEL", "gpt-image-1")
    stt_model: str = os.getenv("OPENAI_STT_MODEL", "whisper-1")


settings = Settings()


