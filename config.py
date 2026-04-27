import logging
import os
from dataclasses import dataclass

from dotenv import load_dotenv


load_dotenv()


def _parse_bool(raw_value: str | None, default: bool = False) -> bool:
    if raw_value is None:
        return default
    return raw_value.strip().lower() in {"1", "true", "yes", "on"}


def _parse_optional_int(raw_value: str | None) -> int | None:
    if raw_value is None or raw_value.strip() == "":
        return None
    try:
        return int(raw_value)
    except ValueError:
        return None


@dataclass(slots=True)
class Settings:
    telegram_bot_token: str = os.getenv("TELEGRAM_BOT_TOKEN", "")
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    openai_api_base: str | None = os.getenv("OPENAI_API_BASE") or None
    admin_chat_id: int | None = _parse_optional_int(os.getenv("ADMIN_CHAT_ID"))

    gpt_model: str = os.getenv("OPENAI_GPT_MODEL", "gpt-4o-mini")
    vision_model: str = os.getenv("OPENAI_VISION_MODEL", "gpt-4o-mini")
    stt_model: str = os.getenv("OPENAI_STT_MODEL", "whisper-1")
    tts_model: str = os.getenv("OPENAI_TTS_MODEL", "gpt-4o-mini-tts")
    tts_voice: str = os.getenv("OPENAI_TTS_VOICE", "alloy")

    log_level: str = os.getenv("LOG_LEVEL", "DEBUG").upper()
    enable_tts: bool = _parse_bool(os.getenv("ENABLE_TTS"), default=False)
    is_containerized: bool = _parse_bool(os.getenv("RUNNING_IN_DOCKER"), default=False)

    @property
    def log_level_value(self) -> int:
        return getattr(logging, self.log_level, logging.DEBUG)


settings = Settings()


def validate_required_settings() -> None:
    logger = logging.getLogger(__name__)
    logger.debug(
        "[config.validate_required_settings] Validating configuration",
        extra={
            "has_openai_base": bool(settings.openai_api_base),
            "has_admin_chat_id": settings.admin_chat_id is not None,
            "enable_tts": settings.enable_tts,
            "is_containerized": settings.is_containerized,
            "log_level": settings.log_level,
        },
    )

    missing: list[str] = []
    if not settings.telegram_bot_token:
        missing.append("TELEGRAM_BOT_TOKEN")
    if not settings.openai_api_key:
        missing.append("OPENAI_API_KEY")
    if settings.admin_chat_id is None:
        missing.append("ADMIN_CHAT_ID")

    if missing:
        logger.error(
            "[config.validate_required_settings] Missing required settings",
            extra={"missing": missing},
        )
        raise RuntimeError(f"Missing required environment variables: {', '.join(missing)}")

    logger.info(
        "[config.validate_required_settings] Configuration validated",
        extra={
            "enable_tts": settings.enable_tts,
            "is_containerized": settings.is_containerized,
        },
    )
