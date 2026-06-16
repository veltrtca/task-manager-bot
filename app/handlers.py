"""Обработчики сообщений бота (aiogram 3)."""

import logging
import tempfile
from pathlib import Path

from aiogram import Bot, F, Router
from aiogram.filters import Command, CommandObject, CommandStart
from aiogram.types import Message

from app import speech, storage
from app.config import Settings
from app.formatting import format_short_datetime, h

logger = logging.getLogger(__name__)
router = Router()

HELP_TEXT = (
    "<b>Я бот — таск-менеджер с распознаванием речи.</b>\n\n"
    "Что я умею:\n"
    "• Пришли мне <b>текст</b> — я сохраню его как задачу.\n"
    "• Пришли <b>голосовое</b> или <b>аудиофайл</b> — я распознаю речь "
    "и создам задачу из текста.\n\n"
    "Команды:\n"
    "/tasks — список активных задач\n"
    "/done &lt;номер&gt; — отметить задачу выполненной\n"
    "/help — эта справка"
)


@router.message(CommandStart())
async def cmd_start(message: Message) -> None:
    await message.answer("Привет! 👋\n\n" + HELP_TEXT)


@router.message(Command("help"))
async def cmd_help(message: Message) -> None:
    await message.answer(HELP_TEXT)


@router.message(Command("tasks"))
async def cmd_tasks(message: Message, settings: Settings) -> None:
    tasks = storage.list_open_tasks(settings.db_path, message.chat.id)
    if not tasks:
        await message.answer("Активных задач нет. Пришли текст или голосовое, чтобы создать.")
        return

    lines = ["<b>Активные задачи:</b>"]
    for task in tasks:
        lines.append(
            f"<b>#{task['id']}</b> — {h(task['text'])}\n"
            f"  <i>создана {format_short_datetime(task['created_at'])} UTC</i>"
        )
    await message.answer("\n".join(lines))


@router.message(Command("done"))
async def cmd_done(message: Message, command: CommandObject, settings: Settings) -> None:
    arg = (command.args or "").strip()
    if not arg.isdigit():
        await message.answer("Использование: /done &lt;номер задачи&gt;, например /done 3")
        return

    task_id = int(arg)
    if storage.complete_task(settings.db_path, message.chat.id, task_id):
        await message.answer(f"Задача #{task_id} выполнена ✅")
    else:
        await message.answer(
            f"Задача #{task_id} не найдена среди активных. Проверь номер: /tasks"
        )


@router.message(F.voice | F.audio | (F.document & F.document.mime_type.startswith("audio/")))
async def handle_voice(message: Message, bot: Bot, settings: Settings) -> None:
    """Голос или аудиофайл: скачать → распознать → создать задачу."""
    media = message.voice or message.audio or message.document

    duration = getattr(media, "duration", None)
    if duration is not None and duration > settings.max_voice_seconds:
        await message.answer(
            f"Слишком длинная запись ({duration} с). "
            f"Максимум — {settings.max_voice_seconds} с."
        )
        return

    await message.answer("Распознаю речь, секунду... 🎙")

    tmp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(suffix=".ogg", delete=False) as tmp:
            tmp_path = Path(tmp.name)
        await bot.download(media, destination=tmp_path)

        text = await speech.transcribe_file(
            str(tmp_path), settings.whisper_model, settings.whisper_language
        )
    except Exception:
        logger.exception("Ошибка при распознавании речи")
        await message.answer("Не удалось распознать аудио 😔 Попробуй ещё раз.")
        return
    finally:
        if tmp_path is not None:
            tmp_path.unlink(missing_ok=True)

    if not text:
        await message.answer("Речь не распознана (пустой результат). Попробуй сказать чётче.")
        return

    task_id = storage.add_task(settings.db_path, message.chat.id, text)
    await message.answer(
        f"Распознал: «{h(text)}»\n\nЗадача <b>#{task_id}</b> создана ✅"
    )


@router.message(F.text & ~F.text.startswith("/"))
async def handle_text(message: Message, settings: Settings) -> None:
    """Любой текст (не команда) — новая задача."""
    text = message.text.strip()
    if not text:
        await message.answer("Пустое сообщение — задачу не создал.")
        return

    task_id = storage.add_task(settings.db_path, message.chat.id, text)
    await message.answer(f"Задача <b>#{task_id}</b> создана ✅\nСписок: /tasks")


@router.message()
async def handle_unknown(message: Message) -> None:
    """Неизвестные команды и прочие типы сообщений."""
    await message.answer("Не понял 🤔 Пришли текст, голосовое или /help.")
