import importlib
import sys
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


CONFIG_ENV_KEYS = [
    "TELEGRAM_BOT_TOKEN",
    "OPENAI_API_KEY",
    "OPENAI_API_BASE",
    "ADMIN_CHAT_ID",
    "OPENAI_GPT_MODEL",
    "OPENAI_VISION_MODEL",
    "OPENAI_STT_MODEL",
    "OPENAI_TTS_MODEL",
    "OPENAI_TTS_VOICE",
    "LOG_LEVEL",
    "ENABLE_TTS",
    "RUNNING_IN_DOCKER",
]


def _reload_config(monkeypatch, **env_values):
    for key in CONFIG_ENV_KEYS:
        monkeypatch.delenv(key, raising=False)
    for key, value in env_values.items():
        monkeypatch.setenv(key, value)

    sys.modules.pop("config", None)
    import config  # noqa: WPS433

    return importlib.reload(config)


def test_validate_required_settings_success(monkeypatch):
    config = _reload_config(
        monkeypatch,
        TELEGRAM_BOT_TOKEN="telegram-token",
        OPENAI_API_KEY="openai-key",
        ADMIN_CHAT_ID="123456",
        ENABLE_TTS="true",
        LOG_LEVEL="INFO",
    )

    config.validate_required_settings()

    assert config.settings.enable_tts is True
    assert config.settings.admin_chat_id == 123456
    assert config.settings.log_level == "INFO"


def test_validate_required_settings_missing_values(monkeypatch):
    config = _reload_config(
        monkeypatch,
        TELEGRAM_BOT_TOKEN="",
        OPENAI_API_KEY="",
        ADMIN_CHAT_ID="",
    )

    with pytest.raises(RuntimeError) as exc_info:
        config.validate_required_settings()

    error_text = str(exc_info.value)
    assert "TELEGRAM_BOT_TOKEN" in error_text
    assert "OPENAI_API_KEY" in error_text
    assert "ADMIN_CHAT_ID" in error_text
