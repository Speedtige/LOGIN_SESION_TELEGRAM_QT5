
# -*- coding: utf-8 -*-
"""
Prueba de humo del motor.  python -m tg_core.prueba "consulta" [--texto]

Sin --texto aplica el filtro de medios (solo video o documento).
Con --texto lo desactiva, para comparar.
"""

import sys

from .engine import engine


def main():
    solo_media = "--texto" not in sys.argv
    partes = [a for a in sys.argv[1:] if not a.startswith("--")]
    consulta = " ".join(partes) or "Dragon Ball"

    total = 0
    try:
        for m in engine.search(consulta, 10,
                               on_log=lambda s: print("[log]", s),
                               solo_media=solo_media):
            clase = "VIDEO" if m.has_video else "DOC" if m.has_doc else "texto"
            total += 1
            print(f"[{clase}] {m.url}\n    {m.chat_title} | {m.snippet[:70]}\n")
    except TypeError as e:
        print("[error de firma] ¿aplicó los cambios 2, 3 y 4 en engine.py?", e)
    except Exception as e:
        print("[error]", e)
    finally:
        print(f"--- {total} resultado(s) · filtro "
              f"{'ACTIVO' if solo_media else 'desactivado'} ---")
        engine.stop()


if __name__ == "__main__":
    main()