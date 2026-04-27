import logging

import telebot

from config import settings, validate_required_settings
from handlers import register_handlers


def configure_logging() -> None:
    logging.basicConfig(
        level=settings.log_level_value,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )


logger = logging.getLogger(__name__)


def build_bot() -> telebot.TeleBot:
    logger.debug("[main.build_bot] Building Telegram bot instance")
    return telebot.TeleBot(settings.telegram_bot_token, parse_mode="HTML")


def main() -> None:
    configure_logging()
    logger.info(
        "[main.main] Starting Multimodal STO Assistant",
        extra={
            "containerized": settings.is_containerized,
            "tts_enabled": settings.enable_tts,
        },
    )
    validate_required_settings()

    bot = build_bot()
    register_handlers(bot)

    logger.info("[main.main] Handler registration completed")
    logger.info("[main.main] Starting Telegram polling")
    bot.infinity_polling(skip_pending=True)


if __name__ == "__main__":
    main()
