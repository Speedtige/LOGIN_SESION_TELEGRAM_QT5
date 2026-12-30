
#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Desarrollador: Cristian M. Veliz Cano
Nombre del Software: "LOGIN_SESION · GENERADOR DE Telegram Sesión".session"
Archivo: Login_Sesion_v1.0.pyw
Versión: v1.0
Distribución: Gratuita / Open Source
Licencia: MIT + Cláusula de Uso Ético
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Único fin:
    Crear <session_name>.session en %LOCALAPPDATA%\\QAnimeSearch,
    sin consola, sin Python instalado, para que Anime_Search_v1.3
    arranque con la cuenta del usuario final.

    No busca, no descarga, no raspa. Solo autentica.

Empaquetado (PowerShell o cmd, en la carpeta del proyecto):

    pyinstaller --noconfirm --onedir --windowed --name Login_Sesion ^
        --icon=Ico\\1.ico ^
        --hidden-import telethon ^
        --hidden-import telethon.crypto ^
        --hidden-import pyaes ^
        --hidden-import rsa ^
        --collect-submodules telethon ^
        Login_Sesion_v1.0.pyw

    onedir arranca más rápido y los antivirus lo marcan menos que
    onefile. El resultado queda en dist\\Login_Sesion\\.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Preparación, una sola vez, en el navegador

Abra https://my.telegram.org/apps, entre con su número y llene el formulario.
Telegram le muestra api_id y api_hash. Anótelos.
Con el soft

Abra Login_Sesion.exe.
Como no hay key.txt, sale el formulario. Ahí van el api_id, el api_hash y el session_name 
(ya viene Telegram Sesión"). Guardar.
Clic en «Inaugurar sesión».
Aparece un cuadro que dice Teléfono. Escriba su número con el + y el código de país, sin espacios: +502XXXXXXXX. Enter.
Le llega el código. Casi siempre entra como mensaje del servicio Telegram (el chat de id 777000), 
no por SMS. Lo lee ahí.
Aparece un cuadro que dice Código. Escriba los dígitos tal cual. Enter.
Si su cuenta tiene verificación en dos pasos, sale un tercer cuadro pidiendo la contraseña. Escríbala. 
Enter. Si no tiene 2FA, ese cuadro no aparece.
El soft responde: «Sesión creada para: Su Nombre (@usuario)».
Cierre. Telegram Sesión".session ya está en %LOCALAPPDATA%\\QAnimeSearch.
Abra Anime_Search y busque. Ya no le vuelve a pedir nada.
Eso es todo. No hay un paso posterior, ni le va a pedir la API otra vez, ni tiene que tocar CMD en ningún momento.

Tres cosas sobre el código

El cuadro espera hasta cinco minutos. El código de Telegram caduca antes, así que no se entretenga.
Si se equivoca tres veces, el soft corta y hay que empezar de nuevo.
Mientras el cuadro está abierto, no cierre la ventana. Si la cierra, el cuadro se cancela y el login se aborta.
Y una advertencia que aplica a los tres pasos

El api_id y el api_hash no se pueden obtener desde el soft: hay que sacarlos del navegador, con la sesión 
de my.telegram.org ya abierta. El soft solo los guarda y los usa. Si alguien más va a usar el programa, ese 
alguien repite los pasos 1 y 2 con su propio número y su propio par, y luego los pasos 3
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Almacenamiento, del Registro:
C:\\Users\\Tige\\AppData\\Local\\QAnimeSearch\\cmvcscraper.session
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Alojado en Mega:  -->  LOGIN_SESION_TELEGRAM_QT5_v1.0
https://mega.nz/file/3hkiALAC#e4H88eD1LPssCajhHnHuauLu5rSVPVKSlkJoOGmTazU
"""

import os
import re
import sys
import shutil
import asyncio
import threading

from PyQt5.QtCore import Qt, QThread, pyqtSignal, QObject, QSettings, QTimer
from PyQt5.QtGui import QIcon, QKeySequence
from PyQt5.QtWidgets import (
    QApplication, QWidget, QLabel, QLineEdit, QPushButton, QVBoxLayout, QTextEdit, 
    QHBoxLayout, QMessageBox, QInputDialog, QFileDialog, QCheckBox,
    QDialog, QDialogButtonBox, QFormLayout, QShortcut, QSpacerItem, QSizePolicy
)

try:
    import tg_core.config as cfg
    from tg_core.errors import TgAuthError
    TG_OK = True
    TG_ERROR = ""
except Exception as e:          # el .pyw no tiene consola: se muestra en pantalla
    TG_OK = False
    TG_ERROR = f"{type(e).__name__}: {e}"

NOMBRE_KEY = "key.txt"
SESION_POR_DEFECTO = "Telegram_Login"
ENLACE_API = "https://my.telegram.org/apps"

TEXTO_AYUDA = """\
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Desarrollador: Cristian M. Veliz Cano
Nombre del Software: "LOGIN_SESION CTK · GENERADOR - Telegram.session"
Archivo: Login_Sesion_CTk_v1.0.pyw
Versión: v1.0
Distribución: Gratuita / Open Source
Licencia: MIT + Cláusula de Uso Ético
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Único fin

    Crear el archivo de sesión de Telegram que Anime_Search_v1.3
    necesita para arrancar con la cuenta del usuario final.

    No busca, no descarga, no raspa. Solo autentica.

Empaquetado (PowerShell o cmd, en la carpeta del proyecto):

    pyinstaller --noconfirm --onedir --windowed --name Login_Sesion ^
        --icon=Ico\\1.ico ^
        --hidden-import telethon ^
        --hidden-import telethon.crypto ^
        --hidden-import pyaes ^
        --hidden-import rsa ^
        --collect-submodules telethon ^
        Login_Sesion_v1.0.pyw

    onedir arranca más rápido y los antivirus lo marcan menos que
    onefile. El resultado queda en dist\\Login_Sesion\\.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

LEA ESTO ANTES DE TOCAR NADA

Este programa hace una sola cosa: abrir su cuenta de Telegram
en este equipo y dejar la llave guardada para que Anime_Search
la use. Se ejecuta UNA vez. Después ya no se vuelve a abrir.

No hace falta saber programar. No hay que escribir comandos.
Todo se hace con el ratón y con el teclado, en cuadros de texto
como los de cualquier instalador.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

LAS CUATRO PALABRAS QUE VA A VER

  key.txt
      Una nota de texto con dos datos suyos de Telegram.
      Sin ella el programa no arranca. Es como la llave del
      coche: no se conduce sin ella.

  Sesión (.session)
      El archivo que demuestra ante Telegram que este equipo
      ya entró con su cuenta. Se crea al final y es lo que
      Anime_Search usa después. No se toca ni se abre.

  api_id / api_hash
      Dos códigos que Telegram le da a usted y a nadie más.
      Van dentro del key.txt.

  Carpeta de datos
      Donde el programa guarda la sesión y sus ajustes.
      En Windows:  %LOCALAPPDATA%\\QAnimeSearch
      Es una carpeta suya, de su cuenta de Windows. Cada
      persona que use el programa tiene la suya.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

LO QUE NECESITA TENER A MANO

  - Su teléfono, con la sesión de Telegram abierta.
  - El número completo, con el signo + y el código de país,
    sin espacios ni guiones. Ejemplo: +50255555555
  - Si su cuenta tiene contraseña de verificación en dos
    pasos, tenerla a mano.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

PASO 1 · CONSEGUIR SU API (una sola vez en la vida)

  1. En el navegador abra:  https://my.telegram.org/apps
  2. Entre con su número. Telegram le manda un código a su
     propia aplicación; escríbalo ahí.
  3. Pulse «API development tools» y llene el formulario.
     El nombre y la plataforma dan igual; ponga lo que quiera.
  4. Telegram le muestra dos códigos: uno corto de números
     (api_id) y otro largo (api_hash).
  5. Déjelos donde los vea. Los necesita en el paso 2.

  Esto NO se puede hacer desde este programa. Telegram solo
  los entrega por la web.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

PASO 2 · ABRIR EL PROGRAMA Y CONSEGUIR SU key.txt

  Abra Login_Sesion.exe. Hay dos caminos y solo uno es el suyo:

  A) Ya le dieron un key.txt
     Pulse «Elegir key.txt…», busque el archivo y ábralo.
     Tiene que llamarse exactamente key.txt. Si se llama
     key(1).txt o key copia.txt, no lo acepta: rebautícelo.
     Marque la casilla de recordar la ubicación si quiere
     que el programa la recuerde la próxima vez.

  B) No tiene key.txt
     Pulse «Crear key.txt…». Rellene los tres campos con lo
     del paso 1:
        api_id        solo números
        api_hash      los 32 caracteres, sin comillas
        session_name  déjelo en Telegram Sesión" y no lo cambie
     Pulse Guardar. El archivo queda hecho.

  Cuando termina, arriba debe leerse la ruta en verde y debajo
  «Todavía no existe. Se creará en: …». Eso es lo correcto.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

PASO 3 · INAUGURAR LA SESIÓN (una sola vez por equipo)

  Pulse «Inaugurar sesión». Van a salir hasta tres cuadros
  seguidos. Contéstelos en orden:

  Cuadro 1 · Teléfono
      Su número completo, con + y código de país, sin espacios.
      Ejemplo: +50255555555   Enter.

  Cuadro 2 · Código
      Telegram le acaba de mandar un mensaje. Casi siempre
      llega al chat «Telegram» del propio Telegram (el de
      número 777000), no por SMS. Ábralo, copie los dígitos
      y péguelos. Enter.

  Cuadro 3 · Verificación en dos pasos
      Solo sale si su cuenta tiene contraseña. Escríbala.
      Si no tiene, este cuadro no aparece y ya está.

  Al final el programa responde «Sesión creada para: Su
  Nombre (@usuario)». Eso significa que funcionó.

  SI YA HABÍA UNA SESIÓN, antes de empezar le avisa de que la
  va a respaldar como .bak y crear una nueva. Si Anime_Search
  está abierto, ciérrelo antes o la sesión estará ocupada.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

PASO 4 · COMPROBAR QUE QUEDÓ BIEN

  Pulse «Verificar sesión». Si contesta «Sesión válida: Su
  Nombre», está listo. Si dice que ya no vale o que fue
  revocada, repita el paso 3.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

PASO 5 · CERRAR Y USAR

  Pulse «Cerrar». Abra Anime_Search y busque. Ya no le vuelve
  a pedir nada, ni la API, ni el código, ni la contraseña.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

LOS BOTONES, UNO POR UNO

  Elegir key.txt…     Usar un key.txt que ya existe.
  Crear key.txt…      Hacer uno nuevo con su API.
  Olvidar             (solo en la versión CTK) Olvida la ruta
                      recordada. No borra ningún archivo.
  Cómo se usa…        Este texto.
  Inaugurar sesión    Entrar por primera vez. Pide teléfono,
                      código y, si toca, contraseña.
  Verificar sesión    Comprobar que la sesión guardada sigue
                      sirviendo. No crea nada.
  Abrir carpeta…      Abre la carpeta de datos en el Explorador.
  Cerrar              Sale del programa.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

SI ALGO SALE MAL

  «api_id / api_hash rechazados»
      El par no es el original de esa cuenta. Genere uno
      nuevo en el paso 1 y rehaga el key.txt.

  «El número no es válido»
      Le falta el + o el código de país, o lleva espacios.

  «El código no es correcto» / «El código caducó»
      Cópielo otra vez, sin espacios. Caduca rápido.

  «Telegram pidió esperar N segundos»
      Demasiados intentos seguidos. Espere ese tiempo.

  «La sesión parece ocupada por otro proceso»
      Anime_Search está abierto y sujeta el archivo.
      Ciérrelo e inténtelo de nuevo.

  «El módulo tg_core no cargó»
      Falta una pieza del programa. La carpeta tg_core
      tiene que estar junto al .exe.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

TRES COSAS SOBRE LOS CUADROS

  - Cada cuadro espera cinco minutos. El código de Telegram
    caduca antes: no se entretenga.
  - Tres fallos en el código y el programa corta. Hay que
    empezar el paso 3 desde el principio.
  - Mientras un cuadro esté abierto, la ventana de atrás no
    responde. Para salir de un cuadro, use su botón Cancelar,
    su X o la tecla Esc. Cerrar desde atrás cancela el login.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

LO QUE HAY QUE DEJAR CLARO A QUIEN VAYA A USARLO

  El key.txt y la sesión son la cuenta. Quien tenga esos dos
  archivos puede entrar como usted. No se comparten a la ligera.

  Cada persona hace su propio paso 1 y su propio key.txt con
  su propio número. Un key.txt no sirve para dos cuentas.

  El key.txt se puede llevar a otro equipo. La sesión, mejor
  rehacerla en el equipo donde se vaya a usar.

  Todo lo que este programa guarda vive en la carpeta de datos
  de la cuenta de Windows que lo ejecutó. Otra cuenta del mismo
  PC no lo ve.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""

class Path:
    @staticmethod
    def resource_path(rel):
        base = getattr(sys, "_MEIPASS", os.path.abspath("."))
        return os.path.join(base, rel)

##================================================================================
class Puente(QObject):
    """Pide datos al hilo de la interfaz desde el hilo de trabajo."""

    pedir = pyqtSignal(str, str, bool)

    def __init__(self):
        super().__init__()
        self._listo = threading.Event()
        self._valor = ""

    def responder(self, valor):
        self._valor = valor or ""
        self._listo.set()

    def preguntar(self, titulo, etiqueta, oculto=False, espera=300):
        self._listo.clear()
        self._valor = ""
        self.pedir.emit(titulo, etiqueta, oculto)
        if not self._listo.wait(espera):
            return ""
        return self._valor.strip()


##================================================================================
class Worker(QThread):
    fin = pyqtSignal(bool, str)
    estado = pyqtSignal(str)

    def __init__(self, puente, claves, ruta, modo):
        super().__init__()
        self.puente = puente
        self.claves = claves
        self.ruta = ruta
        self.modo = modo

    def _nombre(self, yo):
        partes = [yo.first_name or "", yo.last_name or ""]
        nombre = " ".join(p for p in partes if p).strip()
        usuario = f"@{yo.username}" if getattr(yo, "username", None) else ""
        if nombre and usuario:
            return f"{nombre} ({usuario})"
        return usuario or nombre or f"id {yo.id}"

    async def _flujo(self):
        from telethon import TelegramClient

        cliente = TelegramClient(self.ruta, self.claves.api_id,
                                 self.claves.api_hash)
        await cliente.connect()
        try:
            if self.modo == "verificar":
                if not await cliente.is_user_authorized():
                    return False, "La sesión existe pero ya no es válida."
                yo = await cliente.get_me()
                if not yo:
                    return False, "La sesión no devolvió ninguna cuenta."
                return True, f"Sesión válida: {self._nombre(yo)}"

            self.estado.emit("Conectando con Telegram…")
            await cliente.start(
                phone=lambda: self.puente.preguntar(
                    "Teléfono",
                    "Número con prefijo de su país:\n(ej. +502XXXXXXXX, +7XXXXXXXXXX)"),
                code_callback=lambda: self.puente.preguntar(
                    "Código", "Código que llegó a su Telegram:", True),
                password=lambda: self.puente.preguntar(
                    "Verificación en dos pasos",
                    "Contraseña de su 2FA (deje vacío si no tiene):", True),
                max_attempts=3,
            )

            if not await cliente.is_user_authorized():
                return False, "Telegram no confirmó la autorización."
            yo = await cliente.get_me()
            if not yo:
                return False, "Autorizado, pero sin datos de la cuenta."
            return True, f"Sesión creada para: {self._nombre(yo)}"
        finally:
            await cliente.disconnect()

    def run(self):
        import traceback
        from telethon import errors as tg_errors

        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            ok, texto = loop.run_until_complete(self._flujo())
            self.fin.emit(ok, texto)
        except tg_errors.rpcerrorlist.ApiIdInvalidError:
            self.fin.emit(False, "api_id / api_hash rechazados por Telegram.\n"
                                 "El par del key.txt no es el original: genere uno\n"
                                 f"nuevo en {ENLACE_API} y vuelva a intentarlo.")
        except tg_errors.rpcerrorlist.PhoneNumberInvalidError:
            self.fin.emit(False, "El número no es válido.\n"
                                 "Escríbalo con prefijo internacional: +502XXXXXXXX")
        except tg_errors.rpcerrorlist.PhoneNumberBannedError:
            self.fin.emit(False, "Ese número está bloqueado por Telegram.")
        except tg_errors.rpcerrorlist.PhoneCodeInvalidError:
            self.fin.emit(False, "El código no es correcto. Vuelva a intentarlo.")
        except tg_errors.rpcerrorlist.PhoneCodeExpiredError:
            self.fin.emit(False, "El código caducó. Vuelva a intentarlo.")
        except tg_errors.rpcerrorlist.SessionPasswordNeededError:
            self.fin.emit(False, "La cuenta tiene 2FA y no se recibió la contraseña.")
        except tg_errors.rpcerrorlist.PasswordHashInvalidError:
            self.fin.emit(False, "Contraseña de verificación en dos pasos incorrecta.")
        except tg_errors.rpcerrorlist.AuthKeyUnregisteredError:
            self.fin.emit(False, "La sesión fue revocada desde Telegram.")
        except tg_errors.rpcerrorlist.FloodWaitError as e:
            self.fin.emit(False, f"Telegram pidió esperar {e.seconds} segundo(s).\n"
                                 "Vuelva a intentarlo cuando pase ese tiempo.")
        except ConnectionError:
            self.fin.emit(False, "Sin conexión con los servidores de Telegram.")
        except Exception as e:
            traceback.print_exc()
            self.fin.emit(False, f"{type(e).__name__}: {e}")
        finally:
            try:
                loop.close()
            except Exception:
                pass


##================================================================================
API_ID_DEFECTO = ""      # opcional: api_id propio para prellenar el formulario
API_HASH_DEFECTO = ""    # opcional: api_hash propio, 32 caracteres


class DialogoKey(QDialog):
    """Captura api_id / api_hash / session_name y escribe key.txt."""

    def __init__(self, padre=None, destino=""):
        super().__init__(padre)
        self.setWindowTitle("Crear key.txt")
        self.setMinimumWidth(480)
        self.destino = destino

        lay = QVBoxLayout(self)
        intro = QLabel(
            "Telegram exige una API por usuario. Genérela en:\n"
            f"{ENLACE_API}\n\n"
            "Elija «API development tools», llene el formulario y copie\n"
            "el api_id y el api_hash que le muestre.")
        intro.setWordWrap(True)
        lay.addWidget(intro)

        form = QFormLayout()
        self.campo_id = QLineEdit(API_ID_DEFECTO)
        self.campo_id.setPlaceholderText("solo números, ej. 12345678")
        form.addRow("api_id:", self.campo_id)

        self.campo_hash = QLineEdit(API_HASH_DEFECTO)
        self.campo_hash.setPlaceholderText("32 caracteres, sin comillas")
        form.addRow("api_hash:", self.campo_hash)

        self.campo_sesion = QLineEdit("")
        self.campo_sesion.setPlaceholderText("Ej:, Telegram_Login  ·  Tel_Login  ·  Mi_Desck_Login  .  Login_Tel")
        form.addRow("session_name:", self.campo_sesion)
        lay.addLayout(form)

        nota = QLabel(f"Se guardará en:\n{destino}")
        nota.setWordWrap(True)
        nota.setStyleSheet("color:#888;")
        lay.addWidget(nota)

        caja = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        caja.accepted.connect(self._aceptar)
        caja.rejected.connect(self.reject)
        lay.addWidget(caja)

    def _aceptar(self):
        api_id = self.campo_id.text().strip()
        api_hash = self.campo_hash.text().strip()
        sesion = self.campo_sesion.text().strip() or SESION_POR_DEFECTO

        if not api_id.isdigit() or not (5 <= len(api_id) <= 12):
            QMessageBox.warning(self, "Atención",
                                "El api_id debe ser solo números, de 5 a 12 dígitos.")
            return
        if not re.fullmatch(r"[0-9a-fA-F]{28,40}", api_hash):
            QMessageBox.warning(self, "Atención",
                                "El api_hash debe ser hexadecimal de 28 a 40 caracteres.\n"
                                "Cópielo completo, sin comillas ni espacios.")
            return
        if not re.fullmatch(r"[A-Za-z0-9_.-]{1,64}", sesion):
            QMessageBox.warning(self, "Atención",
                                "El session_name solo admite letras, números, punto, "
                                "guion y guion bajo.")
            return

        try:
            cfg.save_keys(int(api_id), api_hash, sesion, self.destino)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudo escribir key.txt:\n{e}")
            return
        self.accept()


##================================================================================
class Ventana(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Login_Sesion · generador de sesión")
        ico = Path.resource_path(os.path.join("Ico", "1.ico"))
        if ico:
            self.setWindowIcon(QIcon(ico))
        self.worker = None
        self._dlg = None
        self._cerrando = False
        self.puente = Puente()
        self.puente.pedir.connect(self._preguntar)

        self.setStyleSheet("""
            QWidget { background-color:#141414; color:#fff; font-family:'Segoe UI',sans-serif; }
            QLabel { font-size:13px; color:#bbbbbb; }
            QLineEdit {
                background-color:#242424; color:#fff; border:1px solid #3a3a3a;
                border-radius:8px; padding:6px; font-size:13px;
            }
            QPushButton {
                background-color:#00baff; color:#04121a; border:none; border-radius:8px;
                padding:9px 14px; font-size:13px; font-weight:bold;
            }
            QPushButton:hover { background-color:#0090c8; }
            QPushButton:disabled { background-color:#333; color:#777; }
        """)

        lay = QVBoxLayout()
        lay.setContentsMargins(16, 14, 16, 14)

        titulo = QLabel("Generador de sesión de Telegram")
        titulo.setStyleSheet("font-size:18px; font-weight:bold; color:#00baff;")
        lay.addWidget(titulo)

        expl = QLabel(
            "Crea el archivo de sesión que Anime_Search necesita.\n"
            "Se ejecuta una sola vez por equipo.")
        expl.setWordWrap(True)
        lay.addWidget(expl)
        lay.addSpacing(8)

        lay.addWidget(QLabel("key.txt:"))
        self.lbl_key = QLabel("—")
        self.lbl_key.setWordWrap(True)
        self.lbl_key.setStyleSheet("color:#e0b050;")
        lay.addWidget(self.lbl_key)

        fila_key = QHBoxLayout()
        self.btn_elegir = QPushButton("Elegir key.txt…")
        self.btn_elegir.clicked.connect(self.elegir_key_txt)
        fila_key.addWidget(self.btn_elegir)

        self.btn_crear = QPushButton("Crear key.txt…")
        self.btn_crear.setStyleSheet(
            "QPushButton{background:#3a3a3a;color:#fff;}"
            "QPushButton:hover{background:#4a4a4a;}")
        self.btn_crear.clicked.connect(self.crear_key_txt)
        fila_key.addWidget(self.btn_crear)
        fila_key.addItem(QSpacerItem(10, 10, QSizePolicy.Expanding, QSizePolicy.Minimum))

        self.btn_ayuda = QPushButton("Cómo se usa…")
        self.btn_ayuda.setStyleSheet(
            "QPushButton{background:#3a3a3a;color:#fff;}"
            "QPushButton:hover{background:#4a4a4a;}")
        self.btn_ayuda.clicked.connect(self.ayuda)
        fila_key.addWidget(self.btn_ayuda)
        lay.addLayout(fila_key)
        lay.addSpacing(10)

        lay.addWidget(QLabel("Sesión:"))
        self.lbl_sesion = QLabel("—")
        self.lbl_sesion.setWordWrap(True)
        lay.addWidget(self.lbl_sesion)
        lay.addSpacing(10)

        self.lbl = QLabel("Listo.")
        self.lbl.setWordWrap(True)
        lay.addWidget(self.lbl)
        lay.addSpacing(6)

        fila = QHBoxLayout()
        self.btn_login = QPushButton("Inaugurar sesión")
        self.btn_login.clicked.connect(self.inaugurar)
        fila.addWidget(self.btn_login)

        self.btn_verificar = QPushButton("Verificar sesión")
        self.btn_verificar.setStyleSheet(
            "QPushButton{background:#2ecc71;color:#04121a;}"
            "QPushButton:hover{background:#27ae60;}")
        self.btn_verificar.clicked.connect(self.verificar)
        fila.addWidget(self.btn_verificar)
        lay.addLayout(fila)

        fila2 = QHBoxLayout()
        self.btn_carpeta = QPushButton("Abrir carpeta de datos")
        self.btn_carpeta.setStyleSheet(
            "QPushButton{background:#3a3a3a;color:#fff;}"
            "QPushButton:hover{background:#4a4a4a;}")
        self.btn_carpeta.clicked.connect(self.abrir_carpeta)
        fila2.addWidget(self.btn_carpeta)

        self.btn_cerrar = QPushButton("Cerrar")
        self.btn_cerrar.setStyleSheet(
            "QPushButton{background:#3a3a3a;color:#fff;}"
            "QPushButton:hover{background:#4a4a4a;}")
        self.btn_cerrar.clicked.connect(self.close)
        fila2.addWidget(self.btn_cerrar)
        lay.addLayout(fila2)

        self.setLayout(lay)
        self.setFixedWidth(520)

        QShortcut(QKeySequence("Escape"), self).activated.connect(self.close)

        if TG_OK:
            self.refrescar()
        else:
            self.lbl_key.setText("El módulo tg_core no cargó: " + TG_ERROR)
            self.btn_login.setEnabled(False)
            self.btn_verificar.setEnabled(False)
            self.btn_crear.setEnabled(False)
            self.btn_elegir.setEnabled(False)
            QTimer.singleShot(150, self._avisar_sin_core)

    # ------------------------------------------------------------ estado
    def _preguntar(self, titulo, etiqueta, oculto):
        if self._cerrando:
            self.puente.responder("")
            return
        dlg = QInputDialog(self)
        dlg.setWindowTitle(titulo)
        dlg.setLabelText(etiqueta)
        dlg.setTextEchoMode(QLineEdit.Password if oculto else QLineEdit.Normal)
        self._dlg = dlg
        try:
            ok = dlg.exec_()
        finally:
            self._dlg = None
        self.puente.responder(dlg.textValue() if ok else "")

    def _avisar_sin_core(self):
        QMessageBox.critical(
            self, "Falta tg_core",
            "No se pudo importar el paquete tg_core.\n\n"
            f"{TG_ERROR}\n\n"
            f"Carpeta del programa:\n{os.path.dirname(os.path.abspath(sys.argv[0]))}\n\n"
            "La carpeta tg_core debe estar junto a este archivo,\n"
            "y Telethon instalado en el mismo Python.")

    def ayuda(self):
        dlg = QDialog(self)
        dlg.setWindowTitle("Cómo se usa")
        dlg.resize(660, 560)
        lay = QVBoxLayout(dlg)

        texto = QTextEdit()
        texto.setReadOnly(True)
        texto.setPlainText(TEXTO_AYUDA)
        texto.setStyleSheet(
            "QTextEdit{background:#1b1b1b;color:#dddddd;border:1px solid #3a3a3a;"
            "border-radius:8px;padding:10px;font-family:Consolas,monospace;"
            "font-size:12px;}")
        lay.addWidget(texto)

        caja = QDialogButtonBox(QDialogButtonBox.Close)
        caja.rejected.connect(dlg.reject)
        lay.addWidget(caja)
        dlg.exec_()

    def _claves(self):
        return cfg.load_keys()

    def _ruta_sesion(self):
        return cfg.session_path(self._claves().session_name)

    def refrescar(self):
        try:
            claves = self._claves()
        except TgAuthError:
            self.lbl_key.setText(f"Sin key.txt válido.\nCréelo o elija uno existente.")
            self.lbl_sesion.setText("—")
            self.btn_verificar.setEnabled(False)
            return

        self.lbl_key.setText(cfg.key_path())
        self.lbl_key.setStyleSheet("color:#8fd6a8;")
        ruta = cfg.session_path(claves.session_name)
        if os.path.isfile(ruta) and os.path.getsize(ruta) > 0:
            kb = os.path.getsize(ruta) / 1024
            self.lbl_sesion.setText(f"Existe ({kb:.0f} KB)\n{ruta}")
            self.lbl_sesion.setStyleSheet("color:#8fd6a8;")
            self.btn_verificar.setEnabled(True)
        else:
            self.lbl_sesion.setText(f"Todavía no existe. Se creará en:\n{ruta}")
            self.lbl_sesion.setStyleSheet("color:#e0b050;")
            self.btn_verificar.setEnabled(False)

    def abrir_carpeta(self):
        try:
            os.startfile(cfg.data_dir())
        except Exception:
            pass

    # ------------------------------------------------------------ key.txt
    def elegir_key_txt(self):
        if not TG_OK:
            QMessageBox.critical(self, "Falta tg_core", TG_ERROR)
            return False
        ruta, _ = QFileDialog.getOpenFileName(
            self, "Seleccione su key.txt", "",
            "key.txt (key.txt);;Texto (*.txt);;Todos (*.*)")
        if not ruta:
            return False

        if os.path.basename(ruta).lower() != NOMBRE_KEY:
            QMessageBox.warning(self, "Atención",
                                "El archivo debe llamarse exactamente key.txt.")
            return False

        caja = QMessageBox(self)
        caja.setWindowTitle("key.txt")
        caja.setIcon(QMessageBox.Question)
        caja.setText("Archivo elegido:")
        caja.setInformativeText(ruta)
        casilla = QCheckBox("Recordar esta ubicación para las próximas veces")
        casilla.setChecked(True)
        caja.setCheckBox(casilla)
        caja.setStandardButtons(QMessageBox.Ok | QMessageBox.Cancel)
        if caja.exec_() != QMessageBox.Ok:
            return False

        ajustes = QSettings(cfg.ruta_ajustes(), QSettings.IniFormat)
        if casilla.isChecked():
            ajustes.setValue("rutas/key_txt", ruta.replace("\\", "/"))
        else:
            ajustes.remove("rutas/key_txt")
        ajustes.sync()

        cfg.set_key_path(ruta)
        try:
            cfg.load_keys()
        except TgAuthError as e:
            QMessageBox.warning(self, "key.txt inválido", str(e))
            return False

        self.refrescar()
        self.lbl.setText("key.txt cargado.")
        return True

    def crear_key_txt(self):
        if not TG_OK:
            QMessageBox.critical(self, "Falta tg_core", TG_ERROR)
            return False
        destino = os.path.join(cfg.data_dir(), NOMBRE_KEY)
        if os.path.isfile(destino) and QMessageBox.question(
                self, "Ya existe",
                "Ya hay un key.txt en la carpeta de datos.\n¿Sobrescribirlo?") != QMessageBox.Yes:
            return False

        dlg = DialogoKey(self, destino)
        if dlg.exec_() != QDialog.Accepted:
            return False

        ajustes = QSettings(cfg.ruta_ajustes(), QSettings.IniFormat)
        ajustes.setValue("rutas/key_txt", destino.replace("\\", "/"))
        ajustes.sync()
        cfg.set_key_path(destino)

        self.refrescar()
        self.lbl.setText("key.txt creado. Ya puede inaugurar la sesión.")
        return True

    def _key_lista(self):
        try:
            cfg.load_keys()
            return True
        except TgAuthError:
            pass

        caja = QMessageBox(self)
        caja.setWindowTitle("Sin key.txt")
        caja.setIcon(QMessageBox.Question)
        caja.setText("No hay ningún key.txt válido.")
        caja.setInformativeText(
            "Elija uno que ya tenga, o cree uno nuevo con su propia\n"
            f"API de Telegram ({ENLACE_API}).")
        b_elegir = caja.addButton("Elegir archivo…", QMessageBox.AcceptRole)
        b_crear = caja.addButton("Crear nuevo…", QMessageBox.AcceptRole)
        caja.addButton("Cancelar", QMessageBox.RejectRole)
        caja.exec_()

        if caja.clickedButton() is b_elegir:
            return self.elegir_key_txt()
        if caja.clickedButton() is b_crear:
            return self.crear_key_txt()
        return False

    # ------------------------------------------------------------ acciones
    def _ocupado(self):
        return self.worker is not None and self.worker.isRunning()

    def _arrancar(self, modo):
        if self._ocupado():
            return
        if not self._key_lista():
            return

        try:
            claves = cfg.load_keys()
        except TgAuthError as e:
            QMessageBox.warning(self, "key.txt inválido", str(e))
            return

        ruta = cfg.session_path(claves.session_name)

        if modo == "login" and os.path.isfile(ruta) and os.path.getsize(ruta) > 0:
            if QMessageBox.question(
                    self, "Sesión existente",
                    "Ya hay una sesión guardada.\n"
                    "Se respaldará como .bak y se creará una nueva.\n\n"
                    "Si Anime_Search está abierto, ciérrelo antes de continuar.\n\n"
                    "¿Continuar?") != QMessageBox.Yes:
                return
            try:
                shutil.copy2(ruta, ruta + ".bak")
                os.remove(ruta)
            except Exception as e:
                QMessageBox.critical(
                    self, "No se pudo preparar",
                    f"La sesión parece ocupada por otro proceso:\n{e}\n\n"
                    "Cierre Anime_Search e inténtelo de nuevo.")
                return

        self.btn_login.setEnabled(False)
        self.btn_verificar.setEnabled(False)
        self.btn_elegir.setEnabled(False)
        self.btn_crear.setEnabled(False)
        self.lbl.setText("Inaugurando sesión…" if modo == "login" else "Verificando…")

        self.worker = Worker(self.puente, claves, ruta, modo)
        self.worker.estado.connect(self.lbl.setText)
        self.worker.fin.connect(self._fin)
        self.worker.start()

    def inaugurar(self):
        self._arrancar("login")

    def verificar(self):
        self._arrancar("verificar")

    def _fin(self, ok, texto):
        if self._cerrando:
            return
        self.btn_login.setEnabled(True)
        self.btn_elegir.setEnabled(True)
        self.btn_crear.setEnabled(True)
        self.lbl.setText(texto)
        self.refrescar()
        if ok:
            QMessageBox.information(
                self, "Listo",
                f"{texto}\n\nLa sesión quedó guardada. Anime_Search ya puede usarla.")
        else:
            QMessageBox.critical(self, "No se pudo", texto)

    def closeEvent(self, e):
        if self._cerrando:
            e.accept()
            return

        if self._ocupado():
            if QMessageBox.question(
                    self, "En curso",
                    "Hay un inicio de sesión en marcha. ¿Cerrar de todos modos?") != QMessageBox.Yes:
                e.ignore()
                return

        self._cerrando = True

        if self._dlg is not None:
            try:
                self._dlg.reject()
            except Exception:
                pass
            self._dlg = None

        if self._ocupado():
            self.puente.responder("")
            self.worker.wait(4000)
            if self.worker.isRunning():
                self.worker.terminate()
                self.worker.wait(1500)

        e.accept()


##================================================================================
if __name__ == "__main__":
    app = QApplication(sys.argv)
    w = Ventana()
    w.show()
    sys.exit(app.exec_())
##================================================================================