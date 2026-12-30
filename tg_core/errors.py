
# -*- coding: utf-8 -*-
"""Excepciones propias del motor. Nada de mensajes crípticos de Telethon."""


class TgError(Exception):
    """Fallo genérico del motor."""


class TgAuthError(TgError):
    """Sin credenciales, sin sesión o credenciales rechazadas."""


class TgFloodWait(TgError):
    """Telegram pidió esperar."""


class TgTimeout(TgError):
    """La operación excedió el presupuesto de tiempo."""