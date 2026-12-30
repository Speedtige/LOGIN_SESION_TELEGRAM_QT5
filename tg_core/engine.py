# -*- coding: utf-8 -*-
"""
Motor de búsqueda en Telegram.

Un solo cliente y un solo bucle asyncio en un hilo propio, arrancado una vez
y reutilizado. La API pública es síncrona: bloquea al llamador y devuelve
objetos TgMessage. Nunca importa PyQt.

Estrategia: búsqueda global de Telegram y, si falla, recorrido de diálogos.
"""

from __future__ import annotations

import asyncio
import concurrent.futures
import threading
import time
from datetime import datetime, timezone
from typing import Callable, List, Optional

from telethon import TelegramClient, errors, utils
from telethon.tl.functions.messages import SearchGlobalRequest
from telethon.tl.types import (
    InputMessagesFilterEmpty, InputPeerEmpty, Message as TlMessage,
    PeerChannel, PeerChat, PeerUser,
)

from .config import load_keys, session_path
from .errors import TgAuthError, TgError, TgTimeout
from .models import TgMessage

Log = Optional[Callable[[str], None]]
Progreso = Optional[Callable[[int, int], None]]


def _log(cb, texto):
    if cb:
        try:
            cb(texto)
        except Exception:
            pass


class TelegramEngine:
    MAX_DIALOGOS = 200
    POR_DIALOGO = 20
    TOPE_FLOOD = 60
    PRESUPUESTO = 45

    def __init__(self):
        self._client = None
        self._loop = None
        self._hilo = None
        self._listo = threading.Event()
        self._cerrojo = threading.RLock()

    # ------------------------------------------------------------------ infra
    def _bucle(self):
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        self._loop = loop
        self._listo.set()
        try:
            loop.run_forever()
        finally:
            try:
                tareas = [t for t in asyncio.all_tasks(loop) if not t.done()]
                for t in tareas:
                    t.cancel()
                if tareas:
                    loop.run_until_complete(
                        asyncio.gather(*tareas, return_exceptions=True))
            except Exception:
                pass
            loop.close()

    def _asegurar_bucle(self):
        if self._loop and self._hilo and self._hilo.is_alive():
            return
        self._listo.clear()
        self._hilo = threading.Thread(target=self._bucle, name="tg-engine", daemon=True)
        self._hilo.start()
        if not self._listo.wait(10):
            raise TgError("No se pudo iniciar el bucle del motor.")

    def _enviar(self, coro, timeout):
        loop = self._loop
        if loop is None or loop.is_closed():
            raise TgError("El motor está detenido.")
        futuro = asyncio.run_coroutine_threadsafe(coro, loop)
        try:
            return futuro.result(timeout)
        except concurrent.futures.TimeoutError:
            futuro.cancel()
            raise TgTimeout("La operación excedió el tiempo máximo.")
        except concurrent.futures.CancelledError:
            raise TgTimeout("La operación se canceló por tiempo.")

    # ---------------------------------------------------------------- sesión
    def start(self, timeout=120, on_log=None):
        with self._cerrojo:
            if self._client and self._client.is_connected():
                return
            self._asegurar_bucle()
            self._enviar(self._astart(on_log), timeout)

    async def _astart(self, on_log):
        if self._client and self._client.is_connected():
            return
        claves = load_keys()
        _log(on_log, "Conectando a Telegram...")
        client = TelegramClient(
            session_path(claves.session_name), claves.api_id, claves.api_hash,
            connection_retries=3, request_retries=3, retry_delay=2, timeout=20,
        )
        try:
            await client.connect()
        except Exception as e:
            raise TgAuthError(f"No se pudo conectar: {e}")

        if not await client.is_user_authorized():
            _log(on_log, "Sesión sin autorizar: teléfono y código se piden en la consola.")
            try:
                await client.start(
                    phone=lambda: input("Teléfono (+000...): ").strip(),
                    code_callback=lambda: input("Código de Telegram: ").strip(),
                    password=lambda: input("Contraseña 2FA (si aplica): ").strip(),
                    max_attempts=3,
                )
            except errors.rpcerrorlist.ApiIdInvalidError:
                raise TgAuthError("api_id / api_hash rechazados por Telegram.")
            except Exception as e:
                raise TgAuthError(f"Login fallido: {e}")

        self._client = client
        _log(on_log, "Conexión lista.")

    # -------------------------------------------------------------- búsqueda
    ##def search(self, query, limit, on_result=None, on_log=None, budget=None):
    def search(self, query, limit, on_result=None, on_log=None, budget=None, solo_media=False):
        query = (query or "").strip()
        if not query:
            return []
        limite = max(1, int(limit))
        presupuesto = budget or self.PRESUPUESTO

        self.start(on_log=on_log)

        plazo = time.monotonic() + presupuesto
        hallados: List[TgMessage] = []

        try:
            self._enviar(
                ##self._abuscar(query, limite, hallados, plazo, on_result, on_log),
                self._abuscar(query, limite, hallados, plazo, on_result, on_log, solo_media),
                presupuesto + 20,
            )
        except TgTimeout:
            _log(on_log, f"Tiempo agotado; se devuelven {len(hallados)} resultado(s).")
        except TgError:
            raise
        except Exception as e:
            raise TgError(f"Búsqueda fallida: {e}")

        return hallados

    ##async def _abuscar(self, query, limite, hallados, plazo, on_result, on_log):
    async def _abuscar(self, query, limite, hallados, plazo, on_result, on_log, solo_media=False):
        vistos = set()

        async def emitir(msg):
            if solo_media and not msg.tiene_archivo:
                return
            clave = (msg.chat_id, msg.message_id)
            if clave in vistos or not msg.url:
                return
            vistos.add(clave)
            hallados.append(msg)
            if on_result:
                try:
                    on_result(msg)
                except Exception:
                    pass

        def lleno():
            return len(hallados) >= limite or time.monotonic() >= plazo

        try:
            await self._global(query, limite, emitir, lleno, on_log)
        except Exception as e:
            _log(on_log, f"Búsqueda global no disponible ({e}); recorriendo diálogos.")
            await self._por_dialogos(query, emitir, lleno, on_log)

    async def _global(self, query, limite, emitir, lleno, on_log):
        peticion = lambda: self._client(SearchGlobalRequest(
            q=query, filter=InputMessagesFilterEmpty(),
            min_date=None, max_date=None,
            offset_rate=0, offset_peer=InputPeerEmpty(), offset_id=0,
            limit=min(limite * 4, 100),
        ))
        respuesta = await self._con_flood(peticion, on_log)

        for m in respuesta.messages:
            if lleno():
                return
            if not isinstance(m, TlMessage) or not (m.message or "").strip():
                continue
            await self._emitir(m, query, emitir)

    async def _por_dialogos(self, query, emitir, lleno, on_log):
        recorridos = 0
        async for dialogo in self._client.iter_dialogs(limit=self.MAX_DIALOGOS):
            if lleno():
                return
            recorridos += 1
            if recorridos % 10 == 0:
                _log(on_log, f"Escaneados {recorridos} diálogos, {len(emitir.__closure__ or ())} ...")
            try:
                async for m in self._client.iter_messages(
                        dialogo.entity, search=query, limit=self.POR_DIALOGO):
                    if lleno():
                        return
                    if isinstance(m, TlMessage):
                        await self._emitir(m, query, emitir)
            except errors.FloodWaitError as e:
                await self._esperar(e, on_log)
            except Exception:
                continue

    async def _emitir(self, m, query, emitir):
        try:
            entidad = await self._client.get_entity(m.peer_id)
        except Exception:
            return
        if entidad is None:
            return

        if isinstance(m.peer_id, PeerChannel):
            clase = "channel"
        elif isinstance(m.peer_id, PeerChat):
            clase = "chat"
        elif isinstance(m.peer_id, PeerUser):
            clase = "user"
        else:
            clase = "otro"

        titulo = (getattr(entidad, "title", None)
                  or getattr(entidad, "first_name", None)
                  or "Chat")

        await emitir(TgMessage(
            chat_id=utils.get_peer_id(m.peer_id),
            message_id=m.id,
            chat_title=titulo,
            peer_kind=clase,
            query=query,
            date=getattr(m, "date", None) or datetime.now(timezone.utc),
            views=getattr(m, "views", None),
            snippet=(m.message or "")[:300],
            has_video=bool(getattr(m, "video", None)),
            has_doc=bool(getattr(m, "document", None)),
            username=getattr(entidad, "username", None),
        ))

    # ----------------------------------------------------------------- flood
    async def _con_flood(self, fabrica, on_log):
        for intento in range(2):
            try:
                return await fabrica()
            except errors.FloodWaitError as e:
                if intento:
                    raise
                await self._esperar(e, on_log)
        raise TgError("Telegram mantiene el bloqueo por exceso de peticiones.")

    async def _esperar(self, e, on_log):
        seg = min(int(getattr(e, "seconds", 5)) + 1, self.TOPE_FLOOD)
        _log(on_log, f"Telegram pide esperar {seg}s.")
        await asyncio.sleep(seg)

    # -------------------------------------------------------------- descarga
    def download(self, chat_id, message_id, destino, on_progress=None, timeout=900):
        self.start()
        return self._enviar(
            self._adescargar(chat_id, message_id, destino, on_progress), timeout)

    async def _adescargar(self, chat_id, message_id, destino, on_progress):
        mensaje = await self._client.get_messages(chat_id, ids=message_id)
        if not mensaje or not (getattr(mensaje, "video", None)
                               or getattr(mensaje, "document", None)):
            raise TgError("El mensaje no contiene archivo.")

        ultimo = [0.0]

        def cb(recibido, total):
            ahora = time.monotonic()
            if on_progress and (ahora - ultimo[0] > 0.25 or recibido == total):
                ultimo[0] = ahora
                try:
                    on_progress(recibido, total or 0)
                except Exception:
                    pass

        return await self._client.download_media(
            mensaje, file=destino, progress_callback=cb)

    # ----------------------------------------------------------------- cierre
    def stop(self):
        with self._cerrojo:
            client, self._client = self._client, None
            loop, self._loop = self._loop, None
            if client and loop and not loop.is_closed():
                try:
                    asyncio.run_coroutine_threadsafe(
                        client.disconnect(), loop).result(10)
                except Exception:
                    pass
            if loop and not loop.is_closed():
                loop.call_soon_threadsafe(loop.stop)
            if self._hilo:
                self._hilo.join(5)
                self._hilo = None


engine = TelegramEngine()