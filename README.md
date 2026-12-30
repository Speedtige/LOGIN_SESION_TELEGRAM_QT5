# 🚀 Mi Proyecto Libre

Herramienta Open Source publicada con GitGraper.

━━━━━━━━━━━━━━━━━━━━
Desarrollador: Cristian M. Veliz Cano
Nombre del Software: "LOGIN_SESION · GENERADOR DE Telegram Sesión".session"
Archivo: Login_Sesion_v1.0.pyw
Versión: v1.0
Distribución: Gratuita / Open Source
Licencia: MIT + Cláusula de Uso Ético
━━━━━━━━━━━━━━━━━━━━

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

━━━━━━━━━━━━━━━━━━━━
━━━━━━━━━━━━━━━━━━━━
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
━━━━━━━━━━━━━━━━━━━━

## Uso

```
python main.py
```

## Licencia

MIT