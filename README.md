# Telegram-бот: таск-менеджер с распознаванием речи

Бот на **Python 3.10+** и **aiogram 3**. Задачи хранятся в **SQLite**, голосовые сообщения распознаются локально через **faster-whisper**.

## Возможности

- Любой текст → новая задача
- Голосовое сообщение или аудиофайл → распознавание речи → новая задача
- `/tasks` — список активных задач
- `/done <номер>` — отметить задачу выполненной
- `/start`, `/help` — справка

## Установка и запуск

1. Создать бота у [@BotFather](https://t.me/BotFather) и получить токен (`/newbot`).

2. Клонировать репозиторий и создать виртуальное окружение:

   **Windows (PowerShell):**
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   **Linux / macOS:**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. Установить зависимости:
   ```
   pip install -r requirements.txt
   ```

4. Создать `.env` из шаблона и вписать токен:
   ```
   copy .env.example .env   # Windows
   cp .env.example .env     # Linux / macOS
   ```

5. Запустить **из корня проекта**:
   ```
   python -m app
   ```

## Переменные окружения

| Переменная          | Обязательно | По умолчанию | Описание                                  |
| ------------------- | ----------- | ------------ | ----------------------------------------- |
| `BOT_TOKEN`         | да          | —            | Токен бота от @BotFather                  |
| `DB_PATH`           | нет         | `tasks.db`   | Путь к файлу SQLite                       |
| `WHISPER_MODEL`     | нет         | `tiny`       | Модель Whisper: `tiny` или `base`         |
| `WHISPER_LANGUAGE`  | нет         | `ru`         | Язык распознавания (`auto` — автоопределение) |
| `MAX_VOICE_SECONDS` | нет         | `120`        | Лимит длительности голосового сообщения   |

## Структура проекта

```
app/
  __init__.py      — пакет app
  __main__.py      — запуск: python -m app
  main.py          — точка входа: конфиг, БД, Dispatcher, polling
  config.py        — чтение .env, объект Settings
  handlers.py      — обработчики команд, текста и голоса
  storage.py       — SQLite: init_db, add_task, list_open_tasks, complete_task
  speech.py        — faster-whisper, распознавание в отдельном потоке
  middlewares.py   — внедрение Settings в хендлеры
  formatting.py    — экранирование HTML, формат даты
```

## Ограничения и замечания

- Распознавание идёт на **CPU**; первая обработка голосового скачивает веса модели с Hugging Face (нужен интернет, ~75 МБ для `tiny`).
- Файл базы `tasks.db` и `.env` в репозиторий не коммитятся (см. `.gitignore`).
- Голосовые длиннее 120 секунд отклоняются с пояснением.
