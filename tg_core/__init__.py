
# -*- coding: utf-8 -*-
"""tg_core — motor de Telegram reutilizable. Sin dependencias de interfaz."""

import atexit

from .config import data_dir, load_keys, save_keys, session_path
from .engine import TelegramEngine, engine
from .errors import TgAuthError, TgError, TgFloodWait, TgTimeout
from .models import TgMessage

atexit.register(engine.stop)

__all__ = [
    "TelegramEngine", "engine", "TgMessage",
    "TgError", "TgAuthError", "TgFloodWait", "TgTimeout",
    "data_dir", "load_keys", "save_keys", "session_path",
]