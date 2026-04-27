# AGENTS.md

> Project map for AI agents. Keep this file up-to-date as the project evolves.

## Project Overview
Standalone учебный MVP Telegram-бота для малого автосервиса/СТО. Бот принимает текст, голос, фото и документы, анализирует их через OpenAI и формирует структурированную заявку для администратора вместе с коротким ответом клиенту; запускается локально и в Docker.

## Tech Stack
- **Language:** Python
- **Framework:** pyTelegramBotAPI (telebot)
- **Database:** None
- **ORM:** None

## Project Structure
```text
.
|- main.py                           # Standalone bot entrypoint for local run via python main.py
|- config.py                         # Environment-driven app settings and validation
|- openai_client.py                  # OpenAI API wrapper for STT, vision, classifier, ticket and reply generation
|- handlers/                         # Telegram transport layer split by message type
|- services/                         # Intake orchestration, safety normalization and ticket formatting
|- utils/                            # File helpers and centralized prompts
|- tests/                            # Pure unit tests for config, normalization and formatting
|- Dockerfile                        # Container image definition for the bot runtime
|- compose.yml                       # Local Docker Compose setup with sto-as naming
|- .dockerignore                     # Docker build context exclusions
|- .env.example                      # Safe example env file without real secrets
|- README.md                         # Main usage and runtime documentation
|- docs/
|  \- homework.md                   # Final homework-oriented project notes
|- .opencode/                       # Local skill packages and tool dependencies
```

## Key Entry Points
| File | Purpose |
|------|---------|
| `main.py` | Starts the standalone Telegram bot, configures logging and registers handlers |
| `config.py` | Loads bot token, OpenAI credentials, runtime flags and Docker-aware settings from `.env` |
| `openai_client.py` | Wraps OpenAI calls for STT, vision/document analysis, classification, ticket creation and optional TTS |
| `handlers/text_handler.py` | Handles free-form text requests and routes them into the intake pipeline |
| `handlers/image_handler.py` | Handles photo uploads and vision-based analysis |
| `handlers/pdf_handler.py` | Handles PDF/image documents and document analysis |
| `handlers/voice_handler.py` | Handles Telegram voice messages and STT/TTS flow |
| `services/intake_service.py` | Central orchestration for text/voice/photo/document processing |
| `services/ticket_service.py` | Formats admin ticket text and client reply text |
| `services/safety_service.py` | Normalizes extracted data, missing fields and fallback replies |
| `utils/prompts.py` | Stores logical-agent prompts for intake, vision, classification and replies |

## Documentation
| Document | Path | Description |
|----------|------|-------------|
| Main README | `README.md` | Setup, local/Docker run instructions, supported flows and constraints |
| Homework notes | `docs/homework.md` | Final project notes and verification scenarios for the homework |

## AI Context Files
| File | Purpose |
|------|---------|
| `AGENTS.md` | This file - project structure map |
