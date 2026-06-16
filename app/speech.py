"""Распознавание речи через faster-whisper.

Модель загружается лениво (при первом голосовом сообщении) и кэшируется.
Само распознавание — синхронное и тяжёлое, поэтому выносится в отдельный
поток через asyncio.to_thread, чтобы не блокировать event loop бота.
"""

import asyncio
import logging

logger = logging.getLogger(__name__)

_model = None
_model_name: str | None = None


def _get_model(model_name: str):
    """Возвращает закэшированную WhisperModel, загружая её при первом вызове."""
    global _model, _model_name
    if _model is None or _model_name != model_name:
        # Импорт внутри функции: тяжёлая библиотека не грузится,
        # пока пользователь не пришлёт первое голосовое.
        from faster_whisper import WhisperModel

        logger.info("Загружаю модель Whisper '%s' (первый раз может быть долго)...", model_name)
        _model = WhisperModel(model_name, device="cpu", compute_type="int8")
        _model_name = model_name
        logger.info("Модель Whisper загружена.")
    return _model


def _transcribe_sync(file_path: str, model_name: str, language: str | None) -> str:
    """Синхронное распознавание файла. Возвращает текст (может быть пустым)."""
    model = _get_model(model_name)
    segments, _info = model.transcribe(file_path, language=language)
    text = " ".join(segment.text.strip() for segment in segments)
    return text.strip()


async def transcribe_file(file_path: str, model_name: str, language: str | None) -> str:
    """Асинхронная обёртка: распознавание в отдельном потоке."""
    return await asyncio.to_thread(_transcribe_sync, file_path, model_name, language)
