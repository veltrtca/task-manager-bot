"""Конфигурация: чтение переменных окружения из .env."""

import os
from dataclasses import dataclass

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    """Все настройки бота в одном объекте."""

    bot_token: str
    db_path: str
    whisper_model: str
    whisper_language: str | None  # None = автоопределение языка
    max_voice_seconds: int


def load_settings() -> Settings:
    """Загружает .env и собирает объект Settings.

    Бросает RuntimeError, если не задан обязательный BOT_TOKEN.
    """
    load_dotenv()

    token = os.getenv("BOT_TOKEN", "").strip()
    if not token:
        raise RuntimeError(
            "BOT_TOKEN не задан. Скопируйте .env.example в .env "
            "и впишите токен от @BotFather."
        )

    language = os.getenv("WHISPER_LANGUAGE", "ru").strip().lower()

    return Settings(
        bot_token=token,
        db_path=os.getenv("DB_PATH", "tasks.db"),
        whisper_model=os.getenv("WHISPER_MODEL", "tiny"),
        whisper_language=None if language == "auto" else language,
        max_voice_seconds=int(os.getenv("MAX_VOICE_SECONDS", "120")),
    )
