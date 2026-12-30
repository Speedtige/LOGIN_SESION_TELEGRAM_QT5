# -*- coding: utf-8 -*-
"""Contrato de datos. Objetos planos, sin Qt."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class TgMessage:
    chat_id: int
    message_id: int
    chat_title: str
    peer_kind: str
    query: str
    date: Optional[datetime] = None
    views: Optional[int] = None
    snippet: str = ""
    has_video: bool = False
    has_doc: bool = False
    username: Optional[str] = None

    @property
    def tiene_archivo(self):
        return self.has_video or self.has_doc

    @property
    def url(self):
        if self.username:
            return f"https://t.me/{self.username}/{self.message_id}"
        if self.peer_kind == "channel":
            desnudo = str(abs(self.chat_id))
            if desnudo.startswith("100"):
                desnudo = desnudo[3:]
            return f"https://t.me/c/{desnudo}/{self.message_id}"
        return ""

    def to_dict(self):
        return {
            "chat_id": self.chat_id,
            "message_id": self.message_id,
            "chat_title": self.chat_title,
            "url": self.url,
            "fecha": self.date.isoformat() if self.date else "",
            "vistas": self.views or 0,
            "snippet": self.snippet,
            "tiene_video": self.has_video,
            "query": self.query,
            "tiene_archivo": self.tiene_archivo,
        }