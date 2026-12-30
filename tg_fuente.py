
# -*- coding: utf-8 -*-
"""
Adaptador Telegram para Anime_Search.

No importa nada de Anime_Search al cargarse: recibe la clase base Fuente y
construye la subclase en caliente. Así se evita la importación circular.

SOLO_MEDIA prefiere mensajes con video o documento (lo que se puede ver o
bajar). Si con el filtro no hay nada, reintenta sin él.
MAX_POR_CHAT evita que un solo canal copie la tabla entera.
"""

import re

from tg_core import engine, TgAuthError

SOLO_MEDIA = True
MAX_POR_CHAT = 4
##============================================================================
pedir_ruta_key = None
_ya_pregunte = False


def _asegurar_key(forzar=False):
    """Garantiza un key.txt legible; si no hay, delega en la interfaz."""
    global _ya_pregunte
    from tg_core import config
    from tg_core.errors import TgAuthError

    try:
        config.load_keys()
        return True
    except TgAuthError:
        pass

    if pedir_ruta_key is None or (_ya_pregunte and not forzar):
        return False
    _ya_pregunte = True

    ruta = pedir_ruta_key()
    if not ruta:
        return False

    config.set_key_path(ruta)
    try:
        config.load_keys()
        return True
    except TgAuthError:
        return False
##============================================================================
_IDIOMAS = (
    ("VOSTFR", "FR/SUB"), ("VF", "FR"), ("LATINO", "LAT"), ("LAT", "LAT"),
    ("CASTELLANO", "ES"), ("CAST", "ES"), ("ESP", "ES"),
    ("SUBTITULADO", "SUB"), ("SUB", "SUB"), ("DUB", "DUB"),
)


def _titulo(msg, tope=150):
    for linea in (msg.snippet or "").splitlines():
        linea = re.sub(r"\s+", " ", linea).strip(" .-_|,")
        if len(linea) >= 3:
            return linea[:tope]
    return f"{msg.chat_title} #{msg.message_id}"[:tope]


def _idioma(msg):
    texto = (msg.snippet or "").upper()
    for clave, etiqueta in _IDIOMAS:
        if clave in texto:
            return etiqueta
    return "MSG"


def _detalle(msg):
    clase = "vídeo" if msg.has_video else "documento" if msg.has_doc else "texto"
    return (f"{msg.chat_title} · {msg.date:%Y-%m-%d %H:%M} · "
            f"{msg.views or 0} vistas · {clase}")


def _diversificar(registros, limite, tope_chat=MAX_POR_CHAT):
    """Recorta por canal; si sobra sitio, rellena con lo descartado."""
    por_chat, elegidos, sobrantes = {}, [], []

    for reg in registros:
        chat = reg.get("_chat", "")
        if por_chat.get(chat, 0) >= tope_chat:
            sobrantes.append(reg)
            continue
        por_chat[chat] = por_chat.get(chat, 0) + 1
        elegidos.append(reg)
        if len(elegidos) >= limite:
            return elegidos

    for reg in sobrantes:
        if len(elegidos) >= limite:
            break
        elegidos.append(reg)

    return elegidos


def construir(base):
    class Telegram(base):
        clave = "telegram"
        nombre = "Telegram"
        sitio = "https://t.me"
        tipo = "Telegram"
        idioma = "MSG"
        comprobar_http = False
        reintentos = 2
        espera = 0.0
        opcional = False

        def _recolectar(self, consulta, limite, solo_media):
            salida = []

            def recibir(m):
                reg = self._reg(_titulo(m), m.url, _detalle(m),
                                tipo="Telegram", estado="confirmado")
                if not reg["url"]:
                    return
                reg["idioma"] = _idioma(m)
                reg["_chat"] = m.chat_title
                if m.has_video or m.has_doc:
                    reg["_tg"] = {"chat_id": m.chat_id, "message_id": m.message_id}
                salida.append(reg)

            engine.search(consulta, limite, on_result=recibir, solo_media=solo_media)
            return salida

        def buscar(self, ses, consulta, limite):
            _asegurar_key(forzar=True)
            try:
                bruto = self._recolectar(consulta, min(limite * 4, 80), SOLO_MEDIA)
                if not bruto and SOLO_MEDIA:
                    bruto = self._recolectar(consulta, min(limite * 4, 80), False)
                return _diversificar(bruto, limite)
            except TgAuthError as e:
                raise Exception(f"credenciales: {e}")
            except Exception as e:
                raise Exception(str(e))

        def comprobar(self, ses, item):
            return bool(item.get("url"))

    return Telegram()


def disponible():
    try:
        if not _asegurar_key():
            return False
        engine.start(timeout=60)
        return True
    except Exception:
        return False

def descargar(chat_id, message_id, destino, on_progress=None):
    return engine.download(chat_id, message_id, destino, on_progress=on_progress)