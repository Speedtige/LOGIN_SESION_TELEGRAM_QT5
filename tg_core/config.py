# -*- coding: utf-8 -*-
"""Rutas absolutas y lectura de key.txt. Sin red, sin UI."""

import os
import re
import shutil
import sys
import configparser
from dataclasses import dataclass

from .errors import TgAuthError

NOMBRE_KEY = "key.txt"
NOMBRE_APP = "QAnimeSearch"


@dataclass
class Keys:
    api_id: int
    api_hash: str
    session_name: str


def base_dir():
    """Carpeta de trabajo real: junto al .exe, al script o a key.txt."""
    env = os.environ.get("TG_HOME")
    if env:
        return os.path.abspath(env)

    candidatos = []
    if getattr(sys, "frozen", False):
        candidatos.append(os.path.dirname(os.path.abspath(sys.executable)))
    candidatos.append(os.getcwd())
    candidatos.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

    for c in candidatos:
        if os.path.exists(os.path.join(c, NOMBRE_KEY)):
            return c
    return candidatos[-1]


def data_dir():
    """Carpeta de escritura por usuario. Nunca la del ejecutable."""
    env = os.environ.get("TG_DATA")
    if env:
        destino = os.path.abspath(env)
    else:
        base = (os.environ.get("LOCALAPPDATA")
                or os.environ.get("APPDATA")
                or os.environ.get("XDG_DATA_HOME"))
        if not base:
            base = os.path.join(os.path.expanduser("~"), ".local", "share")
        destino = os.path.join(base, NOMBRE_APP)

    try:
        os.makedirs(destino, exist_ok=True)
        return destino
    except OSError:
        return base_dir()


##==================================================
NOMBRE_AJUSTES = "ajustes.ini"
SECCION = "rutas"
CLAVE_KEY = "key_txt"

_override = ""


def ruta_ajustes():
    return os.path.join(data_dir(), NOMBRE_AJUSTES)


def key_path_guardado():
    """Ruta recordada, si sigue siendo válida."""
    cfg = configparser.ConfigParser()
    try:
        cfg.read(ruta_ajustes(), encoding="utf-8")
    except Exception:
        return ""
    valor = cfg.get(SECCION, CLAVE_KEY, fallback="").strip()
    if not valor:
        return ""
    valor = valor.replace("\\\\", "\\").replace("/", os.sep)
    if os.path.isdir(valor):
        valor = os.path.join(valor, NOMBRE_KEY)
    return valor if os.path.isfile(valor) else ""


def set_key_path(ruta):
    """Fija la ruta solo para esta ejecución."""
    global _override
    _override = os.path.abspath(ruta) if ruta else ""


def olvidar_key_path():
    cfg = configparser.ConfigParser()
    try:
        cfg.read(ruta_ajustes(), encoding="utf-8")
        if cfg.has_section(SECCION):
            cfg.remove_option(SECCION, CLAVE_KEY)
            with open(ruta_ajustes(), "w", encoding="utf-8") as f:
                cfg.write(f)
    except Exception:
        pass

def key_path():
    if _override:
        return _override
    guardada = key_path_guardado()
    if guardada:
        return guardada
    return os.path.join(base_dir(), NOMBRE_KEY)
##==================================================


def session_path(nombre):
    """Ruta de la sesión en zona escribible, migrando la vieja si existe."""
    limpio = re.sub(r"[^A-Za-z0-9_.-]", "_", nombre or "sesion") or "sesion"
    archivo = limpio + ".session"

    destino = os.path.join(data_dir(), archivo)
    if os.path.isfile(destino):
        return destino

    legado = os.path.join(base_dir(), archivo)
    if os.path.isfile(legado) and os.path.abspath(legado) != os.path.abspath(destino):
        try:
            shutil.copy2(legado, destino)
        except OSError:
            return legado

    return destino


def load_keys(ruta=None):
    """Lee key.txt. Lanza TgAuthError con un mensaje que se puede leer en pantalla."""
    ruta = ruta or key_path()
    if not os.path.isfile(ruta):
        raise TgAuthError(
            f"No se encontró {NOMBRE_KEY} en {os.path.dirname(ruta)}.\n"
            "Formato: api_id=1234567 / api_hash=abc... / session_name=mi_sesion"
        )

    datos = {}
    with open(ruta, "r", encoding="utf-8") as f:
        for linea in f:
            linea = linea.strip()
            if not linea or "=" not in linea:
                continue
            k, v = linea.split("=", 1)
            datos[k.strip()] = v.strip()

    try:
        api_id = int(datos["api_id"])
        api_hash = datos["api_hash"]
        sesion = datos["session_name"]
    except (KeyError, ValueError):
        raise TgAuthError(f"{NOMBRE_KEY} está incompleto o mal formado.")

    if not api_hash or not sesion:
        raise TgAuthError(f"{NOMBRE_KEY} está incompleto.")

    return Keys(api_id, api_hash, sesion)


def save_keys(api_id, api_hash, session_name, ruta=None):
    ruta = ruta or key_path()
    with open(ruta, "w", encoding="utf-8") as f:
        f.write(f"api_id={int(api_id)}\n")
        f.write(f"api_hash={api_hash.strip()}\n")
        f.write(f"session_name={session_name.strip()}\n")