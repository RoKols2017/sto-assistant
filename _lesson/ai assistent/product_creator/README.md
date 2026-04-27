## Product Creator Bot

Бот для Telegram, который принимает текстовое описание товара и генерирует:

- продающее описание (маркетинговый текст);
- изображение товара для карточки интернет‑магазина.

### Установка

```bash
python -m venv .venv
.venv\Scripts\activate  # Windows
pip install -r product_creator/requirements.txt
```

### Настройка окружения

В корне проекта создайте `.env`:

```bash
TELEGRAM_BOT_TOKEN_PRODUCT=токен_вашего_бота_для_товаров
OPENAI_API_KEY=ваш_openai_api_key
```

Опционально:

```bash
# OPENAI_API_BASE=https://api.openai.com/v1
# OPENAI_GPT_MODEL=gpt-4o-mini
# OPENAI_IMAGE_MODEL=gpt-image-1
```

### Запуск

```bash
python -m product_creator.main
```

Далее отправляйте боту краткие описания товаров — в ответ он будет присылать продающий текст и сгенерированное изображение.


