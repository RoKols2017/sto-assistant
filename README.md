# Multimodal STO Assistant

Учебный standalone MVP Telegram-бота для малого автосервиса / СТО. Бот принимает текст, голос, фото и PDF/документы, анализирует обращение через OpenAI и формирует:

- короткий ответ клиенту;
- структурированную заявку для администратора.

Проект запускается отдельно от учебных примеров в `_lesson/` и использует их только как референс.

## Что умеет MVP

- принимать текстовую заявку;
- принимать голосовые сообщения и делать STT;
- принимать фото повреждения, VIN, приборной панели, детали или документа;
- принимать PDF/документ, если клиент прикладывает материалы;
- классифицировать тип обращения:
  - диагностика
  - ремонт
  - кузовной ремонт
  - мойка
  - подбор запчастей
  - гарантия
  - другое
- формировать заявку администратору и ответ клиенту.

## Структура проекта

```text
.
|- main.py
|- config.py
|- openai_client.py
|- handlers/
|- services/
|- utils/
|- tests/
|- docs/
|- Dockerfile
|- compose.yml
|- .dockerignore
|- .env.example
\- requirements.txt
```

## Переменные окружения

Скопируйте `.env.example` в `.env` и заполните:

- `TELEGRAM_BOT_TOKEN`
- `OPENAI_API_KEY`
- `ADMIN_CHAT_ID`

Опционально:

- `OPENAI_API_BASE`
- `OPENAI_GPT_MODEL`
- `OPENAI_VISION_MODEL`
- `OPENAI_STT_MODEL`
- `OPENAI_TTS_MODEL`
- `OPENAI_TTS_VOICE`
- `LOG_LEVEL`
- `ENABLE_TTS`

## Локальный запуск

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

## Docker-запуск

Требования:

- установлен Docker;
- установлен Docker Compose plugin;
- рядом с `compose.yml` есть заполненный `.env`.

Сборка и запуск:

```bash
docker build -t sto-as-bot .
docker compose up --build
```

Проверка статуса и логов:

```bash
docker compose ps
docker compose logs bot
```

Остановка:

```bash
docker compose down
```

## Naming Convention Docker

- имя compose project: `sto-as`
- имя контейнера: `sto-as-bot`
- image tag: `sto-as-bot`

Все Docker-сущности, которые задаются проектом явно, должны начинаться с `sto-as`.

## Полезные логи

При `LOG_LEVEL=DEBUG` полезно смотреть такие этапы:

- startup приложения: `[main.main]`
- валидация env: `[config.validate_required_settings]`
- STT / Vision / ticket / reply вызовы: `[openai_client.*]`
- orchestration intake: `[intake_service.*]`
- нормализация и safety: `[safety_service.*]`
- отправка клиенту и администратору: `[handlers.*]`

## Smoke-сценарии

1. Голос: клиент говорит, что машина плохо заводится и горит `Check Engine`.
2. Фото повреждения: клиент отправляет фото бампера после ДТП.
3. VIN + запчасти: клиент отправляет фото VIN и пишет про тормозные колодки.
4. Текст: клиент просит записать на мойку или диагностику.

## Ограничения MVP

- без БД;
- без CRM;
- без календаря и оплат;
- без web-интерфейса;
- TTS опционален и включается только через `ENABLE_TTS=true`.

## Источник референса

За основу взяты только полезные паттерны из `_lesson/ai assistent/multimodal_assistant`, а не весь учебный код целиком.
