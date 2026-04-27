import logging

from handlers.image_handler import register as register_image_handler
from handlers.pdf_handler import register as register_pdf_handler
from handlers.text_handler import register as register_text_handler
from handlers.voice_handler import register as register_voice_handler


logger = logging.getLogger(__name__)


def register_handlers(bot) -> None:
    logger.debug("[handlers.register_handlers] Registering Telegram handlers")

    @bot.message_handler(commands=["start"])
    def handle_start(message) -> None:
        logger.info(
            "[handlers.handle_start] Received /start",
            extra={"chat_id": getattr(message.chat, "id", None)},
        )
        bot.send_message(
            message.chat.id,
            (
                "Здравствуйте! Я STO Assistant.\n\n"
                "Принимаю:\n"
                "- текстовую заявку;\n"
                "- голосовое сообщение;\n"
                "- фото повреждения, VIN, приборной панели или детали;\n"
                "- PDF или документ, если нужно приложить материалы.\n\n"
                "Я сформирую краткий ответ клиенту и отдельную заявку для администратора."
            ),
        )

    register_text_handler(bot)
    register_image_handler(bot)
    register_pdf_handler(bot)
    register_voice_handler(bot)

    logger.info("[handlers.register_handlers] Handler registration completed")
