# Implementation Plan: Multimodal STO Assistant MVP

Branch: feature/sto-assistant-mvp
Created: 2026-04-27

## Settings
- Testing: yes
- Logging: verbose
- Docs: yes

## Goal
Собрать отдельный чистый мини-проект Telegram-бота для СТО на Python, запускаемый командой `python main.py` и в Docker, переиспользуя только полезные паттерны из учебного `multimodal_assistant` и убирая демо-функции, не относящиеся к intake-заявке в СТО.

## Additional Constraints
- Приложение должно запускаться локально и в Docker.
- Все Docker-имена должны начинаться с префикса `sto-as`.
- Секреты не должны попадать в Docker image; Docker использует тот же `.env`-контракт, что и локальный запуск.

## Reference Sources
- `.ai-factory/DESCRIPTION.md`
- `.ai-factory/ARCHITECTURE.md`
- `docs/homework-source.txt`
- `_lesson/ai assistent/multimodal_assistant/`
- `_lesson/ai_assistent.zip`

## Reuse From Lesson Code
- `main.py` pattern from `_lesson/ai assistent/multimodal_assistant/main.py`
- `config.py` pattern from `_lesson/ai assistent/multimodal_assistant/config.py`
- OpenAI wrapper boundaries from `_lesson/ai assistent/multimodal_assistant/openai_client.py`
- Handlers split by message type from `_lesson/ai assistent/multimodal_assistant/handlers/*.py`
- File helpers pattern from `_lesson/ai assistent/multimodal_assistant/utils/file_utils.py`
- Centralized prompt storage pattern from `_lesson/ai assistent/multimodal_assistant/utils/prompts.py`

## Do Not Reuse As-Is
- `_lesson/ai assistent/multimodal_assistant/openai_client.py::generate_visual`
- `_lesson/ai assistent/multimodal_assistant/openai_client.py::chat_answer`
- `_lesson/ai assistent/multimodal_assistant/openai_client.py::explain_image`
- `_lesson/ai assistent/multimodal_assistant/utils/file_utils.py::format_analysis_report`
- `_lesson/ai assistent/multimodal_assistant/utils/prompts.py` prompt texts
- `_lesson/ai assistent/multimodal_assistant/handlers/text_handler.py` keyword demo logic `покажи/объясни`
- Entire lesson apps `_lesson/ai assistent/{voice_assistant,image_generator,product_creator}/`

## Target Project Structure
```text
.
|- main.py
|- config.py
|- openai_client.py
|- requirements.txt
|- Dockerfile
|- compose.yml
|- .dockerignore
|- .env.example
|- .gitignore
|- README.md
|- handlers/
|  |- __init__.py
|  |- text_handler.py
|  |- image_handler.py
|  |- pdf_handler.py
|  \- voice_handler.py
|- services/
|  |- __init__.py
|  |- intake_service.py
|  |- ticket_service.py
|  \- safety_service.py
|- utils/
|  |- __init__.py
|  |- file_utils.py
|  \- prompts.py
|- tests/
|  |- test_config.py
|  |- test_ticket_service.py
|  \- test_formatting_or_normalization.py
\- docs/
   \- homework.md
```

## Planned Files To Create
- `main.py`
- `config.py`
- `openai_client.py`
- `requirements.txt`
- `Dockerfile`
- `compose.yml`
- `.dockerignore`
- `.env.example`
- `.gitignore`
- `README.md`
- `handlers/__init__.py`
- `handlers/text_handler.py`
- `handlers/image_handler.py`
- `handlers/pdf_handler.py`
- `handlers/voice_handler.py`
- `services/__init__.py`
- `services/intake_service.py`
- `services/ticket_service.py`
- `services/safety_service.py`
- `utils/__init__.py`
- `utils/file_utils.py`
- `utils/prompts.py`
- `tests/test_config.py`
- `tests/test_ticket_service.py`
- `tests/test_formatting_or_normalization.py`
- `docs/homework.md`

## Commit Plan
- **Commit 1** (after tasks 1-4): `feat: scaffold standalone sto bot project`
- **Commit 2** (after tasks 5-8): `build: add docker runtime for sto assistant`
- **Commit 3** (after tasks 9-11): `feat: add sto intake pipeline and handlers`
- **Commit 4** (after tasks 12-13): `test: cover formatting config and docker checks`
- **Commit 5** (after tasks 14-15): `docs: document sto assistant mvp`

## Tasks

### Phase 1: Carve Out Standalone Project
- [x] Task 1: Создать чистый корневой каркас мини-проекта в `main.py`, `handlers/`, `services/`, `utils/`, `requirements.txt`, `Dockerfile`, `compose.yml`, `.dockerignore`, `.env.example`, `.gitignore`, `README.md`, `docs/homework.md` без копирования всего `_lesson/`. Явно зафиксировать, что запуск идёт через `python main.py`, а `_lesson/` остаётся только референсом.
  LOGGING REQUIREMENTS:
  - В `main.py` включить `logging.basicConfig` с `LOG_LEVEL` из окружения.
  - Логировать запуск приложения, регистрацию хендлеров и старт polling на уровнях `INFO/DEBUG`.
  - Ошибки старта и отсутствующие обязательные env-переменные логировать на `ERROR`.
  - Сохранять безопасные логи без секретов и токенов.

- [x] Task 2: Реализовать `config.py` на основе урока с `dotenv` и `Settings` dataclass: `TELEGRAM_BOT_TOKEN`, `OPENAI_API_KEY`, `OPENAI_API_BASE` optional, модельные env, `ADMIN_CHAT_ID`, `LOG_LEVEL`, `ENABLE_TTS`. Подготовить `.env.example` без реальных секретов и зафиксировать, что тот же env-контракт используется локально и в Docker.
  Files: `config.py`, `.env.example`
  LOGGING REQUIREMENTS:
  - Логировать успешную загрузку конфигурации на `DEBUG` без значений секретов.
  - Логировать, какие опциональные флаги включены (`ENABLE_TTS`, `LOG_LEVEL`) на `INFO`.
  - Ошибки обязательной конфигурации логировать на `ERROR` с названием переменной, но без её значения.
  Depends on: Task 1.

- [x] Task 3: Сконфигурировать зависимости и git hygiene: вынести минимальный `requirements.txt`, добавить `.gitignore` для `.env`, `.venv`, `__pycache__`, временных файлов Telegram/OpenAI и тестовых артефактов.
  Files: `requirements.txt`, `.gitignore`
  LOGGING REQUIREMENTS:
  - Отдельный runtime logging не требуется, но в README и коде указать, что уровень логирования управляется env.
  - При последующей реализации startup должен логировать версии ключевых интеграций только при необходимости и без внешних вызовов.
  Depends on: Task 1.

- [x] Task 4: Добавить Docker packaging для приложения: подготовить `Dockerfile` для запуска бота через `python main.py`, определить базовый Python image, рабочую директорию, установку зависимостей и безопасную передачу env без вшивания секретов.
  Files: `Dockerfile`
  LOGGING REQUIREMENTS:
  - В runtime-приложении логировать старт внутри контейнера на `INFO` с указанием containerized mode без секретов.
  - Логировать ошибки отсутствующей конфигурации в контейнере на `ERROR` так же, как и при локальном запуске.
  - Не логировать содержимое env и не печатать secrets в build/run output.
  Depends on: Tasks 2, 3.

- [x] Task 5: Добавить `.dockerignore`, чтобы исключить `.env`, `.venv`, `.git`, `_lesson/` при необходимости, тестовые артефакты, кеши и прочие лишние файлы из build context.
  Files: `.dockerignore`
  LOGGING REQUIREMENTS:
  - Runtime logging не требуется.
  - В документации зафиксировать, что `.env` не копируется в image и подключается только при запуске контейнера.
  Depends on: Tasks 3, 4.

- [x] Task 6: Добавить `compose.yml` для локального запуска Docker-версии с единым сервисом бота, env wiring и стабильным naming convention. Все имена Docker-сущностей должны начинаться с `sto-as`; минимум: `container_name: sto-as-bot`, image tag с префиксом `sto-as`, и при явном описании network/service names также использовать этот префикс.
  Files: `compose.yml`
  LOGGING REQUIREMENTS:
  - Приложение внутри compose должно писать логи в stdout/stderr без файлового логирования.
  - Логировать успешный startup и polling внутри контейнера на `INFO`.
  - Логировать graceful failure при отсутствии обязательных env на `ERROR`.
  Depends on: Tasks 2, 4, 5.

### Phase 2: OpenAI and Prompt Layer
- [x] Task 7: Адаптировать `openai_client.py` из учебного кода в STO-ориентированный слой: общий `AsyncOpenAI` клиент, STT для голоса, vision/document extraction для фото и PDF, нормализация JSON-ответов модели, генерация admin ticket data и client reply data. Убрать генерацию изображений и общий assistant-chat режим. TTS оставить опциональным за флагом `ENABLE_TTS`.
  Files: `openai_client.py`
  LOGGING REQUIREMENTS:
  - Логировать вход в каждую OpenAI-функцию на `DEBUG` с типом входа и размером payload.
  - Логировать выбор модели и тип операции (`stt`, `vision`, `ticket`, `reply`, `tts`) на `INFO`.
  - Логировать невалидный JSON/фоллбек-нормализацию на `WARN`.
  - Логировать исключения API на `ERROR` без секретов и без полного пользовательского контента.
  Depends on: Tasks 2, 3.

- [x] Task 8: Переписать `utils/prompts.py` под целевую мультиагентную логику без тяжёлого оркестратора: prompts для `Intake Agent`, `Vision Agent`, `Service Classifier Agent`, `Ticket Agent`, `Client Reply Agent`, `Safety/Validation Agent`. Формат результата должен покрывать классификацию: диагностика, ремонт, кузовной ремонт, мойка, подбор запчастей, гарантия, другое.
  Files: `utils/prompts.py`
  LOGGING REQUIREMENTS:
  - Логировать загрузку prompt-набора и выбранный pipeline step на `DEBUG`.
  - Логировать срабатывание safety/validation ветки и случаи недостающих данных на `INFO/WARN`.
  - Не логировать полные prompt texts в runtime; при необходимости логировать только имя prompt-константы.
  Depends on: Task 7.

### Phase 3: Service Layer and Formatting
- [x] Task 9: Реализовать `services/intake_service.py` как центральную логическую оркестрацию: принять normalized input из text/voice/photo/document, объединить входные данные, вызвать нужные OpenAI-функции, определить missing fields, service type и единый structured intake payload.
  Files: `services/intake_service.py`
  LOGGING REQUIREMENTS:
  - Логировать начало intake-пайплайна на `INFO` с типом сообщения.
  - Логировать шаги merge/normalization/classification на `DEBUG`.
  - Логировать критические неполные данные и невозможность классификации на `WARN`.
  - Логировать финальную успешную сборку payload на `INFO` без чувствительных данных клиента.
  Depends on: Tasks 7, 8.

- [x] Task 10: Реализовать `services/ticket_service.py` и `services/safety_service.py`: форматировать структурированную заявку для администратора, короткий ответ клиенту, список недостающих данных и безопасные уточняющие вопросы. Safety-слой должен отбрасывать выдуманные/пустые поля и явно помечать uncertain/missing значения.
  Files: `services/ticket_service.py`, `services/safety_service.py`
  LOGGING REQUIREMENTS:
  - Логировать валидацию полей и удаление сомнительных значений на `DEBUG/WARN`.
  - Логировать формирование admin ticket и client reply на `INFO`.
  - Логировать обнаружение недостающих обязательных полей на `WARN`.
  Depends on: Task 9.

- [x] Task 11: Адаптировать `utils/file_utils.py` под новый проект: загрузка Telegram-файлов, определение PDF/изображения, безопасные helper-функции для имен вложений и форматирования attachment summary. Не переносить формат старого document-analysis report.
  Files: `utils/file_utils.py`
  LOGGING REQUIREMENTS:
  - Логировать загрузку файла из Telegram на `DEBUG` с `file_id`, mime type и размером.
  - Логировать ошибки скачивания/неподдерживаемый тип на `ERROR/WARN`.
  - Логировать детект типа вложения на `DEBUG`.
  Depends on: Tasks 3, 9.

### Phase 4: Telegram Integration
- [x] Task 12: Собрать тонкие message handlers и `main.py`: `text_handler.py`, `image_handler.py`, `pdf_handler.py`, `voice_handler.py` с единым вызовом service layer. Логика: клиенту отправляется короткий ответ, администратору отправляется структурированная заявка в `ADMIN_CHAT_ID`, при ошибке клиент получает понятное fallback-сообщение. `/start` должен объяснять поддерживаемые сценарии СТО.
  Files: `main.py`, `handlers/text_handler.py`, `handlers/image_handler.py`, `handlers/pdf_handler.py`, `handlers/voice_handler.py`, `handlers/__init__.py`
  LOGGING REQUIREMENTS:
  - Логировать входящие сообщения по типу и user/chat ids на `INFO`.
  - Логировать границы вызовов в service layer и факт отправки клиенту/администратору на `INFO/DEBUG`.
  - Логировать fallback-поведение и user-facing errors на `WARN/ERROR`.
  - Не логировать полный текст голосовой расшифровки и токены.
  Depends on: Tasks 9, 10, 11.

### Phase 5: Tests and Verification
- [x] Task 13: Добавить минимальные автоматические тесты на критичные чистые части: загрузка config, safety/normalization, форматирование admin ticket и client reply. При необходимости мокать OpenAI/Telegram границы, не писать интеграционные онлайн-тесты.
  Files: `tests/test_config.py`, `tests/test_ticket_service.py`, `tests/test_formatting_or_normalization.py`
  LOGGING REQUIREMENTS:
  - В тестах проверять, что ошибки конфигурации и fallback-ветки вызывают ожидаемые сообщения/исключения.
  - При добавлении test helpers логировать не нужно; использовать assertions вместо runtime logging.
  - В коде под тестом сохранить env-driven logging without test-specific branches.
  Depends on: Tasks 2, 9, 10, 11, 12.

- [x] Task 14: Провести ручную verification-подготовку через команды локального и Docker-запуска: voice diagnostics, bumper damage photo, VIN + parts request, plain text wash/repair request. Добавить Docker smoke checks на startup, env loading, `docker compose ps/logs` и проверку, что фактические имена контейнеров начинаются с `sto-as`.
  Files: `README.md`, `docs/homework.md`
  LOGGING REQUIREMENTS:
  - Добавить в документацию список ключевых лог-событий, по которым видно прохождение пайплайна.
  - Указать, какие ошибки должны попадать в `ERROR`, а какие кейсы неполных данных в `WARN`.
  - Для Docker-сценариев указать ожидаемые startup logs контейнера и failure logs при отсутствии env.
  Depends on: Tasks 6, 12, 13.

### Phase 6: Documentation
- [x] Task 15: Подготовить финальные `README.md` и `docs/homework.md`: цель MVP, структура проекта, env setup, запуск `python main.py`, supported inputs, как работает pipeline, какие части переиспользованы из урока, ограничения MVP, сценарии проверки и материалы для сдачи ДЗ. Обязательно описать Docker prerequisites, `docker build`, `docker compose up/down`, просмотр логов и naming convention `sto-as*`.
  Files: `README.md`, `docs/homework.md`
  LOGGING REQUIREMENTS:
  - В README описать переменную `LOG_LEVEL`, флаг `ENABLE_TTS` и безопасную работу с `.env`.
  - Указать, какие логи полезны для отладки каждого этапа: intake, STT, vision, classification, ticket send.
  - Описать, что Docker использует те же env-переменные без вшивания секретов в image.
  Depends on: Tasks 3, 6, 12, 13, 14.

## Definition of Done
- Запускается командой `python main.py` из корня mini-project.
- Запускается локально и в Docker.
- Секреты не захардкожены; используются только `.env`, а в репозитории есть `.env.example`.
- В репозитории есть `Dockerfile`, `compose.yml` и `.dockerignore`.
- Поддержаны входы: text, voice, photo, PDF/document.
- Реализованы STT, vision/document extraction, LLM intake analysis и классификация обращения.
- Формируется отдельная заявка администратору и отдельный короткий ответ клиенту.
- Нет генерации изображений, product creator, универсального assistant-chat и других демо-функций.
- Нет БД, CRM, оплаты, календаря и web UI.
- TTS либо отключаем через env, либо работает как опция без усложнения основного пайплайна.
- Имена Docker-сущностей, определяемых проектом, начинаются с `sto-as`.
- README и `docs/homework.md` описывают запуск, структуру, ограничения и сценарии сдачи.
- Есть базовые тесты на чистые сервисные части.

## Verification Commands
- `python -m venv .venv`
- `source .venv/bin/activate`
- `pip install -r requirements.txt`
- `python -m compileall .`
- `pytest`
- `python main.py`
- `docker build -t sto-as-bot .`
- `docker compose up --build`
- `docker compose ps`
- `docker compose logs bot`
- `docker compose down`

## Risks and Constraints
- Vision/STT качество зависит от качества фото, сканов и голосовых сообщений.
- Без БД состояние диалога и история заявки будут минимальными или одношаговыми.
- Telegram routing и OpenAI calls останутся синхронно обёрнутыми через `asyncio.run(...)`, если не появится отдельная причина менять execution model.
- Отправка администратору требует корректного `ADMIN_CHAT_ID`; без него MVP не выполняет ключевой business output.
- Неправильная настройка `compose.yml` или naming convention может нарушить требование по именам контейнеров `sto-as*`.
- PDF поддерживается как optional-support path; основная ценность MVP в text/voice/photo.
- TTS не должен блокировать готовность MVP; если усложняет поток, он остаётся отключаемой опцией.

## README.md Should Include
- Что делает бот и для кого он нужен.
- Какие входы поддерживаются.
- Какие типы обращений классифицируются.
- Как настроить `.env` и `.env.example`.
- Как установить зависимости и запустить `python main.py`.
- Как собрать и запустить проект в Docker.
- Как посмотреть логи, остановить контейнеры и проверить имя `sto-as*`.
- Как выглядит ответ клиенту и заявка администратору.
- Ограничения MVP и роль опционального TTS.

## docs/homework.md Should Include
- Краткое описание бизнес-задачи для ДЗ.
- Пайплайн: input -> STT/Vision -> classification -> ticket -> client reply.
- Какие части взяты из урока и как были адаптированы.
- 3-4 сценария проверки из homework-source.
- Как выглядит Docker-запуск и почему контейнеры называются с префиксом `sto-as`.
- Ограничения, риски и ожидаемая экономия времени администратора.
