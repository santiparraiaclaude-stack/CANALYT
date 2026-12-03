"""Dónde guarda cada video sus archivos.

salida/miedo/<nombre>/  historias interactivas («¿Qué haces? A o B», TEMA = "terror")
salida/3d/<nombre>/     obras y «cómo se hace» (todo lo demás)
"""
import os
import re

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SALIDA = os.path.join(RAIZ, "salida")


def categoria(nombre):
    """«miedo» si la estructura tiene TEMA = "terror"; si no, «3d»."""
    ruta = os.path.join(RAIZ, "creador", "estructuras", f"{nombre}.py")
    try:
        with open(ruta, encoding="utf-8") as f:
            texto = f.read()
    except OSError:
        texto = ""
    if re.search(r'^TEMA\s*=\s*["\']terror["\']', texto, re.M):
        return "miedo"
    return "3d"


def carpeta_salida(nombre):
    """Carpeta del video: la que ya exista (miedo o 3d) o la que le toca por su tema."""
    for cat in ("miedo", "3d"):
        c = os.path.join(SALIDA, cat, nombre)
        if os.path.isdir(c):
            return c
    return os.path.join(SALIDA, categoria(nombre), nombre)


if __name__ == "__main__":
    import sys
    print(os.path.relpath(carpeta_salida(sys.argv[1]), RAIZ))
