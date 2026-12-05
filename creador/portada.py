"""Portada (miniatura) de un video, siempre con la misma plantilla.

    python3 creador/portada.py puerta_por_puerta_p1          # crea salida/.../portada.jpg
    python3 creador/portada.py puerta_por_puerta_p1 --abrir  # y la abre para verla

Plantilla (1080x1920, todo dentro de la zona que se ve en la cuadrícula 3:4 del perfil):
  título en 2 líneas (blanca + color) · recuadro con etiqueta y dato · fotograma del video ·
  franja de abajo con la pregunta.

Los textos salen de "portada" en salida/<3d o miedo>/<nombre>/publicar.json:
  "portada": {
    "linea1": "PISO 14",              # blanca, arriba (corta: 1-3 palabras)
    "linea2": "NO ABRAS",             # en color, debajo (corta)
    "etiqueta": "PUERTA POR PUERTA · PARTE 2",
    "dato": "2:14 AM",                # grande dentro del recuadro (hora, número, cifra...)
    "pie": "¿TE ESCONDES O HUYES?",   # la pregunta de abajo
    "segundo": 12.5                   # momento del video para la imagen del centro
  }
Si falta algo se rellena solo con el título del video.
Se renderiza con Chrome sin ventana (no hace falta instalar nada).
"""
import argparse
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from rutas import carpeta_salida  # noqa: E402

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
FPS = 30

# Mismo diseño para todo; solo cambia el color de cada canal.
ACENTO = {"miedo": "#ff2b2b", "3d": "#ffb300"}
SERIE_DEFECTO = {"miedo": "¿A O B?", "3d": "CÓMO SE HACE"}


def leer(ruta, defecto):
    if os.path.exists(ruta):
        with open(ruta, encoding="utf-8") as f:
            return json.load(f)
    return defecto


def partir_titulo(titulo):
    """Título largo -> dos líneas cortas (se queda con la idea principal)."""
    t = re.sub(r"[#…]|\.\.\.", " ", titulo).strip()
    t = re.split(r"\s+(?:y|pero)\s+|[,:;—-]", t)[0].strip() or t
    palabras = t.upper().split()[:9]
    if len(palabras) <= 1:
        return " ".join(palabras), ""
    total = len(" ".join(palabras))
    corte = min(range(1, len(palabras)), key=lambda i: abs(len(" ".join(palabras[:i])) - total / 2))
    cortas = {"DE", "DEL", "A", "AL", "EN", "EL", "LA", "LOS", "LAS", "UN", "UNA", "Y", "O", "QUE", "TU", "SE"}
    while corte > 1 and palabras[corte - 1] in cortas:
        corte -= 1
    return " ".join(palabras[:corte]), " ".join(palabras[corte:])


def nombre_serie(nombre, cat):
    m = re.match(r"(.+)_p(\d+)$", nombre)
    if m:
        return f"{m.group(1).replace('_', ' ').upper()} · PARTE {m.group(2)}"
    return SERIE_DEFECTO.get(cat, "")


def textos(nombre, carpeta, cat):
    pub = leer(os.path.join(carpeta, "publicar.json"), {}) or {}
    p = dict(pub.get("portada") or {})
    if not (p.get("linea1") or p.get("linea2")):
        p["linea1"], p["linea2"] = partir_titulo(pub.get("titulo") or nombre.replace("_", " "))
    p.setdefault("etiqueta", nombre_serie(nombre, cat))
    p.setdefault("dato", "")
    p.setdefault("pie", "¿QUÉ HACES? ¿A O B?" if cat == "miedo" else "")
    return p


def fotograma(carpeta, segundo, destino):
    """Copia el fotograma de ese segundo (de las imágenes ya renderizadas o del mp4)."""
    lt = leer(os.path.join(carpeta, "linea_tiempo_es.json"), None)
    if segundo is None:
        # por defecto: un poco después del gancho, cuando ya se ve la situación
        segundo = (lt["escenas"][0]["duracion"] + 1.5) if lt else 3.0
    for sub in ("frames_alta_es", "frames_baja_es", "frames_boceto_es"):
        d = os.path.join(carpeta, sub)
        if os.path.isdir(d):
            fotos = sorted(f for f in os.listdir(d) if f.endswith(".png"))
            if fotos:
                i = min(len(fotos) - 1, max(0, int(segundo * FPS)))
                shutil.copy(os.path.join(d, fotos[i]), destino)
                return
    for v in ("video_es_alta.mp4", "video_es_boceto.mp4"):
        mp4 = os.path.join(carpeta, v)
        if os.path.exists(mp4):
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(segundo), "-i", mp4,
                            "-frames:v", "1", destino], check=True)
            return
    sys.exit("No hay imágenes ni video de este clip todavía (haz antes el boceto o /final).")


def pagina(p, acento, foto):
    e = lambda s: html.escape(str(s or ""))  # noqa: E731
    recuadro = ""
    if p.get("etiqueta") or p.get("dato"):
        recuadro = f'''<div class="caja"><div class="eti">{e(p.get("etiqueta"))}</div>
        {f'<div class="dato ajusta">{e(p["dato"])}</div>' if p.get("dato") else ""}</div>'''
    pie = f'<div class="pie"><div class="preg ajusta">{e(p["pie"])}</div></div>' if p.get("pie") else ""
    return f'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1920px;overflow:hidden;background:#0b0b0d}}
.fondo{{position:absolute;inset:-60px;background:url("{foto}") center/cover;filter:blur(38px) brightness(.32) saturate(.8)}}
.vineta{{position:absolute;inset:0;background:radial-gradient(ellipse at 50% 45%,rgba(0,0,0,0) 30%,rgba(0,0,0,.85) 100%),
  linear-gradient(180deg,rgba(0,0,0,.65) 0%,rgba(0,0,0,0) 30%,rgba(0,0,0,0) 70%,rgba(0,0,0,.8) 100%)}}
.zona{{position:absolute;left:0;right:0;top:250px;height:1420px;display:flex;flex-direction:column;align-items:center}}
.l{{font-family:Impact,"Arial Black",sans-serif;text-transform:uppercase;line-height:1;white-space:nowrap;
  text-align:center;width:1000px;letter-spacing:1px}}
.l1{{color:#fff;font-size:170px;text-shadow:0 0 18px rgba(255,255,255,.35),0 6px 0 rgba(0,0,0,.6)}}
.l2{{color:{acento};font-size:170px;margin-top:6px;text-shadow:0 0 22px {acento},0 0 50px {acento}aa,0 6px 0 rgba(0,0,0,.6)}}
.caja{{margin-top:34px;min-width:640px;max-width:900px;padding:16px 46px 18px;border:5px solid {acento};border-radius:18px;
  background:rgba(10,10,12,.88);box-shadow:0 0 26px {acento}66;text-align:center}}
.eti{{font-family:"Arial Black",sans-serif;color:#fff;font-size:30px;letter-spacing:2px;text-transform:uppercase;white-space:nowrap}}
.dato{{font-family:"DIN Condensed","Courier New",monospace;font-weight:bold;color:{acento};font-size:118px;line-height:.82;padding-top:14px;
  margin-top:0;margin-bottom:-14px;letter-spacing:6px;white-space:nowrap;text-shadow:0 0 18px {acento}aa}}
.foto{{margin-top:40px;width:900px;flex:1;min-height:0;border-radius:36px;border:6px solid {acento};
  background:url("{foto}") center/cover;filter:brightness(1.25) contrast(1.05);box-shadow:0 0 40px {acento}55,0 20px 60px rgba(0,0,0,.8)}}
.pie{{width:1080px;margin-top:36px;padding:22px 30px;background:rgba(8,8,10,.95);
  border-top:5px solid {acento};border-bottom:5px solid {acento};text-align:center}}
.preg{{font-family:Impact,"Arial Black",sans-serif;color:{acento};font-size:92px;line-height:1.05;text-transform:uppercase;
  white-space:nowrap;text-shadow:0 0 16px {acento}99}}
</style></head><body><div class="fondo"></div><div class="vineta"></div>
<div class="zona">
  {f'<div class="l l1 ajusta">{e(p.get("linea1"))}</div>' if p.get("linea1") else ""}
  {f'<div class="l l2 ajusta">{e(p.get("linea2"))}</div>' if p.get("linea2") else ""}
  {recuadro}
  <div class="foto"></div>
  {pie}
</div>
<script>
// encoge cada texto hasta que quepa en su ancho
document.querySelectorAll('.ajusta').forEach(el=>{{
  const max=(el.classList.contains('dato')?820:1000);
  let s=parseFloat(getComputedStyle(el).fontSize);
  el.style.display='inline-block';el.style.width='auto';
  while(el.scrollWidth>max&&s>30){{s-=4;el.style.fontSize=s+'px';}}
  el.style.display='';el.style.width='';
}});
</script></body></html>'''


def crear(nombre, abrir=False):
    carpeta = carpeta_salida(nombre)
    if not os.path.isdir(carpeta):
        sys.exit(f"No existe {carpeta}")
    cat = os.path.basename(os.path.dirname(carpeta))
    if not os.path.exists(CHROME):
        sys.exit("No encuentro Google Chrome en /Applications.")
    p = textos(nombre, carpeta, cat)
    tmp = tempfile.mkdtemp(prefix="portada_")
    try:
        foto = os.path.join(tmp, "foto.png")
        fotograma(carpeta, p.get("segundo"), foto)
        web = os.path.join(tmp, "portada.html")
        with open(web, "w", encoding="utf-8") as f:
            f.write(pagina(p, ACENTO.get(cat, ACENTO["miedo"]), "foto.png"))
        png = os.path.join(tmp, "portada.png")
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                        f"--user-data-dir={os.path.join(tmp, 'perfil')}", "--force-device-scale-factor=1",
                        "--window-size=1080,1920", "--virtual-time-budget=3000",
                        f"--screenshot={png}", "file://" + web],
                       check=True, capture_output=True, timeout=120)
        destino = os.path.join(carpeta, "portada.jpg")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", png, "-q:v", "2", destino], check=True)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(destino)
    if abrir:
        subprocess.run(["open", destino])
    return destino


def main():
    ap = argparse.ArgumentParser(description="Crea la portada del video con la plantilla del canal")
    ap.add_argument("nombre")
    ap.add_argument("--abrir", action="store_true", help="abre la portada al terminar")
    a = ap.parse_args()
    crear(a.nombre, a.abrir)


if __name__ == "__main__":
    main()
