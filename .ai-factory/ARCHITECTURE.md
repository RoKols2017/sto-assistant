# Architecture

## Components

- `main.py` — Telegram bot entrypoint, logging setup, bot startup and handler registration.
- `handlers/` — transport layer for Telegram `text`, `photo`, `document`, `voice` inputs.
- `openai_client.py` — OpenAI integration layer for STT, vision/document analysis, classifier, ticket builder and client reply generation.
- `services/intake_service.py` — orchestration layer that unifies text/voice/photo/document flows.
- `services/safety_service.py` — local normalization, fallback logic and missing-field detection.
- `services/ticket_service.py` — admin ticket formatting and client reply formatting.
- `utils/file_utils.py` — Telegram file download and attachment/document helpers.
- `utils/prompts.py` — centralized prompts for logical agents.
- `config.py` — environment-driven configuration via `.env`.
- Docker runtime — `Dockerfile` and `compose.yml` for containerized запуск with `sto-as*` naming.

## Flow

1. Клиент отправляет `text`, `voice`, `photo` или `document` в Telegram.
2. Соответствующий handler скачивает данные и передаёт их в `intake_service`.
3. Для `voice` сначала вызывается STT.
4. Для `photo/document` вызывается vision/document analysis.
5. Intake Agent извлекает первичные факты.
6. Service Classifier Agent определяет тип обращения.
7. Ticket Agent готовит структуру заявки.
8. Safety/Validation layer очищает данные, фиксирует missing fields и fallback cases.
9. Client Reply Agent генерирует короткий ответ клиенту.
10. Бот отправляет клиенту ответ, а администратору — отдельную структурированную заявку.

## Folder Boundaries

- `handlers/` не содержит бизнес-логики, только транспортный слой и user-facing fallback messages.
- `services/` содержит orchestration, normalization и formatting.
- `openai_client.py` инкапсулирует все внешние OpenAI-вызовы.
- `utils/` содержит только чистые вспомогательные функции и prompts.

## Constraints

- No secrets in source code.
- All tokens and model names are loaded from `.env`.
- MVP first, no database, no CRM, no payments, no calendar, no web UI.
- Telegram is the only interface.
- TTS is optional.
- Application must run both locally and in Docker.
- Explicit Docker names used by the project must start with `sto-as`.
