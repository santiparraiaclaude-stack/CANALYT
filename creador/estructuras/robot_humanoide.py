"""¿Cómo se hace un robot humanoide?  (canal «Cómo Se Hace», tema: tecnología)

Cadena de pruebas: lo armas y se desploma (le faltan motores), le das un toquecito y se cae
(giroscopio), pisa mal un escalón (sensores de fuerza), se estampa contra una puerta (LiDAR y
cámaras), corre y sale rodando (IA entrenada en simulación). Prueba final: lo supera todo.
Cierre: tu cuarto a oscuras, el robot en la esquina y alguien mirando por sus cámaras.

CÓMO ESTÁ MONTADO
  - LOOK: laboratorio oscuro con neón cian y magenta. El estilo base es «terror» (subtítulos
    karaoke, textos arriba), y los ajustes propios (suelo que refleja, resplandor de los neones,
    niebla violeta, sin sol) se ponen desde aquí en _look(), sin tocar canal/estilos.json.
  - ESCALA 3 (S): los textos de pantalla flotan a 1 unidad de la cámara, y aquí hay muchos
    primerísimos planos (un pie, la cara del robot cayendo hacia ti). Todo el archivo va en METROS
    REALES; E() lo pasa a la escena al final.
  - EL ROBOT es un «rig» (clase Rig): cada parte del cuerpo es un grupo con su pivote en la
    articulación. Una pose son ángulos (muslo, rodilla, tronco...); el rig calcula dónde cae cada
    parte y escribe las acciones mover/girar para pasar de una pose a otra. Así un solo robot
    camina, se desploma, cae de cara, se tuerce el tobillo, da volteretas y se teletransporta de
    un escenario a otro en cada corte. Hay tres: «rob» (blanco, el tuyo), «esq» (el esqueleto con
    los motores) y «cam» (el campeón de la media maratón).
  - CORTES DENTRO DE UNA ESCENA: el campo "tomas" de cada escena ([(t, pose_ini, pose_fin, tramo)])
    sustituye a "camara"/"camara_fin" y permite varios planos mientras la voz dice una frase.
    Los cambios de golpe (traer, llevar, Rig.pon, g_en) son «saltos»: ocurren justo en la imagen
    del corte. Un salto no debe caer en mitad de un movimiento del mismo grupo.
  - SOLO ESPAÑOL: las escenas no llevan texto "en".
  - ESCENAS EN SILENCIO: una escena cuyo texto es "…" no pide voz y dura lo que diga SILENCIOS
    (la caída a cámara lenta, la mirada final).
  - ZONAS: laboratorio (origen), pista de noche (y=+120), simulador (x=+120), nube de puntos del
    LiDAR (x=-120) y dormitorio (y=-120).

Los sonidos propios (golpe metálico, servo, clic, chispazo, barrido láser, bonk, encendido) se
sintetizan y se registran desde aquí, sin tocar creador/sonido.py.
"""
import math
import random
import sys

from piezas import COLORES, cilindro, cubo, esfera, grupo, luz, modelo, segmento, texto3d

TITULO = {"es": "¿CÓMO SE HACE UN\nROBOT HUMANOIDE?", "en": "HOW DO YOU BUILD A\nHUMANOID ROBOT?"}
TEMA = "tecnologia"
ESTILO = "terror"              # base oscura con subtítulos karaoke; el look de neón lo pone _look()
AMBIENTE = "zumbido_lab"
DURACION_MAXIMA = 110
CAMARA = {"lente": 24}

rnd = random.Random(2026)

S = 3.0                        # unidades de escena por metro real
PARK = 70.0                    # metros reales bajo el suelo donde espera lo que no se ve

COLORES.update({
    # robot
    "r_casco": (0.80, 0.83, 0.88), "r_panel": (0.55, 0.58, 0.64), "r_gris": (0.16, 0.17, 0.2),
    "r_oscuro": (0.03, 0.032, 0.04), "r_visor": (0.003, 0.003, 0.005), "r_hueso": (0.5, 0.55, 0.66),
    "r_oro": (0.9, 0.55, 0.12),
    # neones
    "n_cian": (0.0, 0.72, 1.0), "n_magenta": (1.0, 0.02, 0.5), "n_verde": (0.03, 1.0, 0.22),
    "n_ambar": (1.0, 0.42, 0.0), "n_rojo": (1.0, 0.02, 0.01), "n_azul": (0.02, 0.12, 1.0),
    "n_blanco": (0.75, 0.88, 1.0), "n_amarillo": (1.0, 0.8, 0.0), "n_calido": (1.0, 0.6, 0.25),
    "n_violeta": (0.45, 0.1, 1.0), "n_motor": (1.0, 0.2, 0.0),
    # laboratorio
    "suelo_lab": (0.02, 0.022, 0.03), "pared_lab": (0.035, 0.04, 0.055), "panel_lab": (0.06, 0.066, 0.085),
    "techo_lab": (0.015, 0.016, 0.022), "metal_lab": (0.09, 0.1, 0.12), "rack": (0.02, 0.022, 0.028),
    "pantalla_lab": (0.0, 0.03, 0.08), "caja_lab": (0.12, 0.1, 0.07), "raya": (0.9, 0.6, 0.0),
    # casa de pruebas y dormitorio
    "pared_casa": (0.42, 0.4, 0.37), "puerta": (0.5, 0.3, 0.14), "marco": (0.8, 0.78, 0.72),
    "pomo": (0.75, 0.6, 0.25), "pared_cuarto": (0.1, 0.11, 0.16), "suelo_cuarto": (0.12, 0.08, 0.055),
    "manta": (0.1, 0.16, 0.38), "sabana": (0.6, 0.62, 0.68), "pelo": (0.05, 0.035, 0.025),
    "pijama": (0.3, 0.12, 0.12), "manga": (0.05, 0.07, 0.2), "uña": (0.95, 0.72, 0.62),
    # pista
    "pista": (0.16, 0.035, 0.03), "grada": (0.02, 0.022, 0.03),
})


# =============================================================================
# Escala, cámaras y aparcar / traer / llevar
# =============================================================================
def E(piezas):
    """Pasa piezas escritas en metros reales a unidades de escena (una sola vez)."""
    for p in piezas:
        if p.get("_e"):
            continue
        p["_e"] = True
        p["pos"] = [c * S for c in p["pos"]]
        if "pivote" in p:
            p["pivote"] = [c * S for c in p["pivote"]]
        if p["tipo"] == "luz":
            p["potencia"] *= S * S
            p["radio"] *= S
        elif p["tipo"] == "texto":
            p["tam"] *= S
            p["grosor"] *= S
            if "ancho" in p:
                p["ancho"] *= S
        elif p["tipo"] == "modelo":
            p["escala"] *= S
            for k in ("largo", "alto"):
                if k in p:
                    p[k] *= S
        else:
            p["dim"] = [d * S for d in p["dim"]]
    return piezas


def mira(cam, objetivo):
    """Pose de cámara: la cámara en `cam` mirando a `objetivo` (metros reales)."""
    dx, dy, dz = (cam[i] - objetivo[i] for i in range(3))
    return {"centro": tuple(c * S for c in objetivo), "distancia": round(math.hypot(dx, dy) * S, 3),
            "altura": round(dz * S, 3), "angulo": round(math.degrees(math.atan2(dy, dx)) % 360, 2)}


def aparcar(piezas):
    for p in piezas:
        p["pos"] = [p["pos"][0], p["pos"][1], p["pos"][2] - PARK]
        if "pivote" in p:
            p["pivote"] = [p["pivote"][0], p["pivote"][1], p["pivote"][2] - PARK]
    return piezas


def traer(*ids, t=0.0):
    return [{"id": i, "t": t, "dur": 0.03, "mover": (0, 0, PARK * S), "suave": "lineal", "salto": True} for i in ids]


def llevar(*ids, t=0.0):
    return [{"id": i, "t": t, "dur": 0.03, "mover": (0, 0, -PARK * S), "suave": "lineal", "salto": True} for i in ids]


def salto(id, t, mover=None, girar=None):
    """Cambio de golpe (en un corte): la imagen de t ya tiene el estado nuevo y la anterior, el viejo.
    Los saltos los coloca _con_tomas() al planificar; no deben caer en mitad de un movimiento del mismo grupo."""
    return acc(id, t, mover, girar, dur=0.03, suave="lineal", salto=True)


def acc(id, t, mover=None, girar=None, dur=None, durf=None, suave="suave", **k):
    """Una acción con el movimiento en metros reales."""
    a = {"id": id, "t": t, "suave": suave, **k}
    if mover:
        a["mover"] = tuple(c * S for c in mover)
    if girar:
        a["girar"] = tuple(girar)
    if durf is not None:
        a["durf"] = durf
    else:
        a["dur"] = 0.5 if dur is None else dur
    return a


def son(tipo, *ts):
    return [{"tipo": tipo, "t": t} for t in ts]


def et(texto, pos, t, tam=0.075, alto=None):
    """Etiqueta con flecha (posición y tamaño en metros reales)."""
    e = {"es": texto, "en": texto, "pos": tuple(c * S for c in pos), "t": t, "tam": tam * S}
    if alto is not None:
        e["alto"] = alto * S
    return e


def foco(pos, objetivo, rgb, potencia, apertura=50, radio=0.15, **k):
    """Un foco (SPOT) en pos que apunta a objetivo."""
    d = [pos[i] - objetivo[i] for i in range(3)]             # el eje +Z local mira hacia atrás
    n = math.sqrt(sum(c * c for c in d)) or 1.0
    ux, uy, uz = (c / n for c in d)
    rot = (-math.degrees(math.asin(max(-1.0, min(1.0, uy)))), math.degrees(math.atan2(ux, uz)), 0)
    return luz(pos, rgb, potencia, radio, "ninguna", clase="SPOT", rot=rot, apertura=apertura, **k)


def N(pos, dim, color="n_cian", b=3.0, rot=(0, 0, 0), **k):
    """Tira o placa de neón (un cubo que brilla)."""
    return cubo(pos, dim, color, "ninguna", rot, brillo=b, **k)


# =============================================================================
# EL ROBOT: piezas de cada parte, en coordenadas de la parte (origen = su articulación).
# El robot mira hacia -Y; +X es su izquierda («i»), -X su derecha («d»). Mide 1,77 m.
# =============================================================================
L_MUSLO, L_PIERNA, ALT = 0.42, 0.42, 0.96      # fémur, tibia y altura de la pelvis de pie
CADERA = (0.095, 0.0, -0.03)                   # de la pelvis a cada cadera
HOMBRO = (0.235, 0.0, 0.50)
CODO = (0.03, 0.0, -0.28)
CUELLO = (0.0, 0.0, 0.62)
GIRO = (0.0, -0.118, 0.385)                    # el giroscopio, en el hueco del pecho
PALETAS = {
    "blanco": dict(casco="r_casco", panel="r_panel", acento="n_cian", acento2="n_magenta", ojos="n_cian"),
    "campeon": dict(casco="r_oscuro", panel="r_gris", acento="n_ambar", acento2="n_amarillo", ojos="n_ambar"),
}
OJOS = {"ojos": None, "ojos_rojo": "n_rojo", "ojos_verde": "n_verde"}       # capas de ojos (None: la de la paleta)
LUZ_OJOS = {"n_cian": (0.2, 0.8, 1.0), "n_rojo": (1.0, 0.1, 0.05), "n_verde": (0.2, 1.0, 0.35),
            "n_ambar": (1.0, 0.55, 0.1)}


def _c(pos, dim, color, rot=(0, 0, 0), b=None):
    return cubo(pos, dim, color, "ninguna", rot, brillo=b)


def _cil(pos, radio, largo, color, eje="x", b=None):
    rot = {"x": (0, 90, 0), "y": (90, 0, 0), "z": (0, 0, 0)}[eje]
    return cilindro(pos, radio, largo, color, "ninguna", rot, brillo=b)


def _e(pos, dim, color, b=None):
    return esfera(pos, dim, color, "ninguna", brillo=b)


def _cabeza(pal, casco):
    """Cabeza con visor negro; los ojos van en capas aparte (se encienden y cambian de color)."""
    G = {}
    G[("cb", None)] = [
        _cil((0, 0, -0.02), 0.04, 0.08, "r_oscuro", "z"),                          # cuello
        _e((0, 0.005, 0.12), (0.2, 0.225, 0.24), casco),                           # cráneo
        _e((0, -0.048, 0.112), (0.172, 0.185, 0.165), "r_visor"),                  # visor
        _c((0, 0.01, 0.236), (0.05, 0.13, 0.014), "r_gris"),                       # cresta
        _c((0, -0.062, 0.212), (0.1, 0.05, 0.012), "r_gris"),                      # frente
        _c((0, 0.108, 0.1), (0.09, 0.02, 0.1), "r_gris"),                          # nuca
        _c((0, 0.121, 0.1), (0.02, 0.008, 0.07), pal["acento2"], b=3.0),
    ]
    for s in (1, -1):
        G[("cb", None)] += [_cil((s * 0.1, 0.01, 0.115), 0.042, 0.03, "r_gris"),          # orejeras
                            _cil((s * 0.117, 0.01, 0.115), 0.02, 0.008, pal["acento"], b=3.0)]
    for capa, color in OJOS.items():
        color = color or pal["ojos"]
        ojos = [_cil((s * 0.043, -0.136, 0.122), 0.021, 0.012, color, "y", b=7.0) for s in (1, -1)]
        ojos.append(luz((0, -0.3, 0.12), LUZ_OJOS[color], 0.5, 0.03, "ninguna"))
        G[("cb", capa)] = ojos
    # ojos «KO»: dos equis ámbar
    ko = []
    for s in (1, -1):
        for g in (45, -45):
            ko.append(_c((s * 0.043, -0.136, 0.122), (0.05, 0.012, 0.011), "n_ambar", (0, g, 0), b=3.0))
    G[("cb", "ojos_ko")] = ko
    # LiDAR: disco giratorio sobre la cabeza y banda verde en la frente
    G[("cb", "lidar")] = [_cil((0, 0.01, 0.262), 0.05, 0.045, "r_oscuro", "z"),
                          _cil((0, 0.01, 0.262), 0.053, 0.012, "n_verde", "z", b=5.0),
                          _c((0, -0.118, 0.178), (0.11, 0.014, 0.012), "n_verde", b=5.0),
                          _cil((0.0, -0.132, 0.068), 0.012, 0.01, "n_verde", "y", b=5.0)]
    return G


def _robot_blanco(pal):
    c, pn, ac, ac2 = pal["casco"], pal["panel"], pal["acento"], pal["acento2"]
    G = _cabeza(pal, c)
    G[("tr", None)] = [
        _c((0, 0, -0.01), (0.27, 0.16, 0.13), "r_oscuro"),                          # pelvis
        _c((0, -0.07, 0.0), (0.13, 0.04, 0.11), c),                                 # placa delantera
        _cil((0, 0, 0.115), 0.085, 0.12, "r_gris", "z"),                            # cintura
        _cil((0, 0, 0.1), 0.09, 0.012, ac, "z", b=2.5),
        _c((0, 0.0, 0.36), (0.39, 0.215, 0.36), c),                                 # pecho
        _c((0, 0.0, 0.5), (0.45, 0.19, 0.1), c),                                    # hombros
        _c((0, -0.0, 0.2), (0.3, 0.19, 0.06), pn),                                  # abdomen
        _c((0, -0.104, 0.385), (0.25, 0.012, 0.225), "r_visor"),                    # hueco del pecho
        _c((0, -0.111, 0.535), (0.17, 0.012, 0.016), ac, b=4.0),                    # barra de estado
        _c((0, 0.13, 0.37), (0.27, 0.07, 0.3), "r_gris"),                           # batería (espalda)
        _c((0, 0.167, 0.37), (0.035, 0.008, 0.22), ac2, b=3.5),
        _c((0.09, 0.167, 0.37), (0.02, 0.008, 0.12), ac2, b=3.5),
        _c((-0.09, 0.167, 0.37), (0.02, 0.008, 0.12), ac2, b=3.5),
    ]
    for s in (1, -1):
        G[("tr", None)] += [_c((s * 0.15, 0, -0.005), (0.05, 0.18, 0.12), c),              # guardas de cadera
                            _e((s * HOMBRO[0], 0, HOMBRO[2]), 0.135, "r_oscuro"),
                            _c((s * 0.155, -0.109, 0.4), (0.03, 0.008, 0.16), ac, b=3.0)]
    G[("tr", "tapa")] = [_c((0, -0.114, 0.385), (0.24, 0.014, 0.215), pn),
                         _c((0, -0.122, 0.385), (0.08, 0.006, 0.08), "r_gris")]
    # giroscopio: un cubo que brilla dentro de dos aros (se ve cuando se quita la tapa)
    gi = [_c((0, -0.012, 0), (0.085, 0.085, 0.085), "n_amarillo", (0, 0, 20), b=5.0)]
    for r, col, incl in ((0.078, "n_cian", 0), (0.064, "n_magenta", 90)):
        for k in range(4):
            a = math.radians(90 * k)
            dx, dz = r * math.cos(a), r * math.sin(a)
            dim = (0.012, 0.012, 2 * r) if k % 2 == 0 else (2 * r, 0.012, 0.012)
            pos = (dx, -0.012, dz) if incl == 0 else (0, -0.012 + dx, dz)
            if incl:
                dim = (0.012, 0.012, 2 * r) if k % 2 == 0 else (0.012, 2 * r, 0.012)
            gi.append(_c(pos, dim, col, b=4.0))
    gi.append(luz((0, -0.2, 0), (1.0, 0.8, 0.2), 0.6, 0.03, "ninguna"))
    G[("tr", "giro")] = gi
    for l, s in (("i", 1), ("d", -1)):
        G[("b" + l, None)] = [
            _c((s * 0.035, 0, -0.02), (0.105, 0.135, 0.125), c),                    # hombrera
            _c((s * 0.03, 0, -0.15), (0.078, 0.088, 0.19), c),
            _c((s * 0.071, 0, -0.14), (0.006, 0.03, 0.13), ac, b=3.0),
            _cil((s * 0.03, 0, -0.28), 0.043, 0.09, "r_oscuro"),                    # codo
            _cil((s * 0.078, 0, -0.28), 0.024, 0.008, ac, b=3.0),
        ]
        G[("a" + l, None)] = [
            _c((0, 0, -0.135), (0.072, 0.082, 0.19), c),
            _c((0, -0.043, -0.13), (0.03, 0.006, 0.12), pn),
            _c((0, 0, -0.24), (0.06, 0.066, 0.022), "r_oscuro"),                    # muñeca
            _c((0, -0.004, -0.3), (0.036, 0.085, 0.1), "r_oscuro"),                 # mano
            _c((s * -0.022, -0.035, -0.285), (0.02, 0.03, 0.055), "r_gris"),        # pulgar
        ]
        G[("m" + l, None)] = [
            _e((0, 0, 0), 0.125, "r_oscuro"),                                       # cadera
            _c((0, 0, -0.2), (0.118, 0.128, 0.29), c),
            _c((0, -0.066, -0.19), (0.065, 0.008, 0.2), pn),
            _c((s * 0.061, 0, -0.2), (0.006, 0.035, 0.2), ac, b=3.0),
            _cil((0, 0, -0.42), 0.056, 0.128, "r_oscuro"),                          # rodilla
            _cil((s * 0.066, 0, -0.42), 0.03, 0.008, ac, b=3.0),
            _c((0, -0.052, -0.42), (0.085, 0.03, 0.095), c),                        # rodillera
        ]
        G[("p" + l, None)] = [
            _c((0, 0.004, -0.2), (0.098, 0.108, 0.27), c),
            _c((0, 0.058, -0.19), (0.07, 0.012, 0.2), "r_gris"),
            _c((0, -0.055, -0.2), (0.02, 0.006, 0.16), ac2, b=3.0),
            _e((0, 0, -0.42), 0.088, "r_oscuro"),                                   # tobillo
        ]
        G[("f" + l, None)] = [
            _c((0, -0.045, -0.077), (0.108, 0.265, 0.026), "r_oscuro"),             # suela
            _c((0, -0.035, -0.04), (0.098, 0.225, 0.055), c),
            _c((0, -0.15, -0.045), (0.1, 0.012, 0.03), ac, b=3.0),                  # puntera
        ]
        # sensores de fuerza: mapa de calor en la planta (talón y punta calientes, arco frío)
        calor = ["n_rojo", "n_ambar", "n_amarillo", "n_verde", "n_cian", "n_azul", "n_cian", "n_amarillo", "n_rojo"]
        G[("f" + l, "suela")] = [
            _c((dx * 0.034, 0.068 - k * 0.0285, -0.0925), (0.029, 0.024, 0.006),
               calor[k] if dx == 0 else calor[min(8, k + 1)] if k < 4 else calor[max(0, k - 1)], b=3.0)
            for k in range(9) for dx in (-1, 0, 1)]
    return G


def _robot_esqueleto(pal):
    """El esqueleto de metal del principio. Los motores son capas (mot1..mot4) que se encienden."""
    h, ac = "r_hueso", "n_cian"
    G = _cabeza(pal, h)
    G[("tr", None)] = [
        _c((0, 0, -0.03), (0.27, 0.1, 0.1), h),
        _cil((0, 0.01, 0.27), 0.042, 0.56, h, "z"),                                 # columna
        _c((0, 0.01, 0.5), (0.47, 0.08, 0.08), h),                                  # clavículas
        _c((0, -0.034, 0.27), (0.014, 0.012, 0.5), ac, b=3.0),
    ]
    for k in range(4):                                                              # costillas
        w = 0.3 - 0.035 * abs(k - 2)
        G[("tr", None)] += [_c((0, -0.05, 0.16 + 0.085 * k), (w, 0.03, 0.035), h),
                            _c((w / 2, -0.01, 0.16 + 0.085 * k), (0.03, 0.1, 0.035), h),
                            _c((-w / 2, -0.01, 0.16 + 0.085 * k), (0.03, 0.1, 0.035), h)]
    G[("tr", "mot3")] = [_cil((0, 0, 0.07), 0.07, 0.07, "n_motor", "z", b=2.8)]
    for l, s in (("i", 1), ("d", -1)):
        G[("tr", None)] += [_e((s * HOMBRO[0], 0, HOMBRO[2]), 0.09, "r_oscuro")]
        G[("b" + l, None)] = [_cil((s * 0.03, 0, -0.14), 0.034, 0.26, h, "z"),
                              _c((s * 0.03, -0.03, -0.14), (0.012, 0.012, 0.2), ac, b=3.0),
                              _e((s * 0.03, 0, -0.28), 0.07, "r_oscuro")]
        G[("b" + l, "mot3")] = [_cil((s * 0.03, 0, 0), 0.058, 0.09, "n_motor", b=2.8),
                                _cil((s * 0.03, 0, -0.28), 0.045, 0.08, "n_motor", b=2.8)]
        G[("a" + l, None)] = [_cil((0, 0, -0.13), 0.03, 0.24, h, "z"),
                              _c((0, -0.004, -0.3), (0.04, 0.085, 0.1), h)]
        G[("m" + l, None)] = [_e((0, 0, 0), 0.085, "r_oscuro"),
                              _cil((0, 0, -0.21), 0.045, 0.4, h, "z"),
                              _c((0, -0.042, -0.21), (0.014, 0.012, 0.3), ac, b=3.0),
                              _e((0, 0, -0.42), 0.085, "r_oscuro")]
        G[("m" + l, "mot2")] = [_cil((0, 0, 0), 0.064, 0.1, "n_motor", b=2.8),
                                _cil((0, 0, -0.42), 0.058, 0.11, "n_motor", b=2.8)]
        G[("p" + l, None)] = [_cil((0, 0, -0.21), 0.038, 0.4, h, "z"),
                              _c((0, -0.036, -0.21), (0.014, 0.012, 0.3), ac, b=3.0),
                              _e((0, 0, -0.42), 0.07, "r_oscuro")]
        G[("p" + l, "mot1")] = [_cil((0, 0, -0.42), 0.048, 0.095, "n_motor", b=2.8)]
        G[("f" + l, None)] = [_c((0, -0.045, -0.074), (0.095, 0.25, 0.032), h),
                              _c((0, -0.02, -0.045), (0.05, 0.1, 0.03), h)]
    G[("cb", "mot4")] = [_cil((0, 0, -0.02), 0.052, 0.06, "n_motor", "z", b=2.8)]
    return G


# --- Poses -------------------------------------------------------------------
LADOS = (("i", 1), ("d", -1))
POSE0 = dict(x=0.0, y=0.0, lx=0.0, ly=0.0, alt=ALT, tronco=0.0, cabeza=0.0, cab_yaw=0.0,
             muslo_i=0.0, muslo_d=0.0, rod_i=0.0, rod_d=0.0, pie_i=0.0, pie_d=0.0, rollpie_i=0.0, rollpie_d=0.0,
             brazo_i=0.0, brazo_d=0.0, codo_i=8.0, codo_d=8.0, roll=0.0, roll_x=0.0, yaw=0.0, giro=0.0,
             sep_c=0.0, sep_b=0.0, sep_p=0.0, capas=frozenset(), visible=True)
DOBLES = ("muslo", "rod", "pie", "brazo", "codo")
FAMILIA = {"c": "sep_c", "t": "sep_c", "b": "sep_b", "a": "sep_b", "m": "sep_p", "p": "sep_p", "f": "sep_p"}
SEP = {"cb": (0, 0, 0.75), "tr": (0, 0.0, 0.25), "bi": (0.8, 0, 0.3), "bd": (-0.8, 0, 0.3),
       "ai": (1.1, 0, 0.1), "ad": (-1.1, 0, 0.1), "mi": (0.55, 0, 0.0), "md": (-0.55, 0, 0.0),
       "pi": (0.75, 0, -0.1), "pd": (-0.75, 0, -0.1), "fi": (0.95, -0.3, 0.1), "fd": (-0.95, -0.3, 0.1)}


def P(base=None, **kw):
    """Una pose: la base (o de pie) con cambios. muslo=, rod=, pie=, brazo=, codo= valen para los dos lados."""
    p = dict(base or POSE0)
    for k, v in kw.items():
        if k in DOBLES:
            p[k + "_i"] = p[k + "_d"] = v
        elif k == "sep":
            p["sep_c"] = p["sep_b"] = p["sep_p"] = v
        elif k == "capas":
            p[k] = frozenset(v)
        else:
            if k not in POSE0:
                raise KeyError(k)
            p[k] = v
    return p


def _rx(v, a):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return (v[0], v[1] * c - v[2] * s, v[1] * s + v[2] * c)


def _mas(a, b):
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def _esqueleto(p):
    """Dónde queda la articulación de cada parte y cuánto está girada (plano de perfil)."""
    pel = (p["lx"], p["ly"], p["alt"])
    at = p["tronco"]
    out = {"tr": (pel, at), "cb": (_mas(pel, _rx(CUELLO, at)), at + p["cabeza"])}
    for l, s in LADOS:
        cad = _mas(pel, _rx((s * CADERA[0], CADERA[1], CADERA[2]), at))
        am = -p["muslo_" + l]
        rod = _mas(cad, _rx((0, 0, -L_MUSLO), am))
        ap = am + p["rod_" + l]
        tob = _mas(rod, _rx((0, 0, -L_PIERNA), ap))
        hom = _mas(pel, _rx((s * HOMBRO[0], 0, HOMBRO[2]), at))
        ab = -p["brazo_" + l]
        cod = _mas(hom, _rx((s * CODO[0], 0, CODO[2]), ab))
        out.update({"m" + l: (cad, am), "p" + l: (rod, ap), "f" + l: (tob, p["pie_" + l]),
                    "b" + l: (hom, ab), "a" + l: (cod, ab - p["codo_" + l])})
    return out


def pierna_a(dy, dz):
    """Ángulos (muslo, rodilla) para que el tobillo quede dy por delante y dz por debajo de la cadera."""
    largo = min(L_MUSLO + L_PIERNA - 0.001, math.hypot(dy, dz))
    rod = 2 * math.degrees(math.acos(largo / (L_MUSLO + L_PIERNA)))
    return math.degrees(math.atan2(dy, dz)) + rod / 2, rod


def tumbar(p, ang, piv_y, piv_z=0.0):
    """La misma pose girada `ang` grados hacia delante alrededor de un punto del plano (ly, z)."""
    q = dict(p)
    y, z = p["ly"] - piv_y, p["alt"] - piv_z
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    q["ly"], q["alt"] = piv_y + y * c - z * s, piv_z + y * s + z * c
    q["tronco"] = p["tronco"] + ang
    for l, _ in LADOS:
        q["muslo_" + l] = p["muslo_" + l] - ang
        q["brazo_" + l] = p["brazo_" + l] - ang
        q["pie_" + l] = p["pie_" + l] + ang
    return q


def mezcla(a, b, u):
    q = dict(b)
    for k, v in a.items():
        if isinstance(v, float) or isinstance(v, int) and not isinstance(v, bool):
            q[k] = v + (b[k] - v) * u
    q["capas"], q["visible"] = a["capas"], a["visible"]
    return q


def acelera(u):
    return u * u


def frena(u):
    return 1 - (1 - u) ** 2


def suaviza(u):
    return u * u * (3 - 2 * u)


class Rig:
    """Un robot articulado. Sus métodos devuelven acciones (para "acciones" de una escena) y
    recuerdan la pose en la que queda, así que hay que llamarlos en el orden del video."""

    def __init__(self, nombre, estilo="blanco", paleta="blanco"):
        self.n = nombre
        pal = PALETAS[paleta]
        self.partes = _robot_esqueleto(pal) if estilo == "esqueleto" else _robot_blanco(pal)
        self.capas = sorted({c for _, c in self.partes if c})
        self.pose = P(visible=False)
        neutra = self._estado(P(capas=self.capas))
        inicio = self._estado(self.pose)
        self.piezas = []
        for (parte, capa), piezas in self.partes.items():
            gid = self._gid(parte, capa)
            piv, d = neutra[gid][0], [inicio[gid][0][i] - neutra[gid][0][i] for i in range(3)]
            for q in piezas:
                q["pos"] = [piv[i] + q["pos"][i] + d[i] for i in range(3)]
            self.piezas += grupo(gid, piezas, inicio[gid][0])

    def _gid(self, parte, capa):
        return f"{self.n}_{parte}" + (f"_{capa}" if capa else "")

    def _estado(self, p):
        esq = _esqueleto(p)
        out = {}
        cr, sr = math.cos(math.radians(p["roll"])), math.sin(math.radians(p["roll"]))
        cy, sy = math.cos(math.radians(p["yaw"])), math.sin(math.radians(p["yaw"]))
        for parte, capa in self.partes:
            piv, ang = esq[parte]
            rot = [ang, p["roll"], p["yaw"]]
            if capa == "giro":
                piv = _mas(piv, _rx(GIRO, ang))
                rot[2] += p["giro"]
            if parte[0] == "f":
                rot[1] += p["rollpie_" + parte[1]]
            if parte == "cb":
                rot[2] += p["cab_yaw"]
            piv = _mas(piv, tuple(c * p[FAMILIA[parte[0]]] for c in SEP[parte]))
            x, y, z = piv
            dx = x - p["roll_x"]
            x, z = p["roll_x"] + dx * cr + z * sr, -dx * sr + z * cr
            x, y = x * cy - y * sy, x * sy + y * cy
            z -= (0 if p["visible"] else PARK) + (PARK if capa and capa not in p["capas"] else 0)
            out[self._gid(parte, capa)] = ((x + p["x"], y + p["y"], z), tuple(rot))
        return out

    def _paso(self, a, b, t, suave, dur=None, durf=None):
        ea, eb = self._estado(a), self._estado(b)
        out = []
        for gid, (pa, ra) in ea.items():
            pb, rb = eb[gid]
            mv = tuple(pb[i] - pa[i] for i in range(3))
            gr = tuple(rb[i] - ra[i] for i in range(3))
            if max(abs(c) for c in mv) < 1e-5 and max(abs(c) for c in gr) < 1e-4:
                continue
            out.append(salto(gid, t, mv, gr) if dur else acc(gid, t, mv, gr, durf=durf, suave=suave))
        return out

    def pon(self, pose, t=0.0):
        """Salta de golpe a una pose (en un corte). Aquí sí cambian las capas y si se ve."""
        out = self._paso(self.pose, pose, t, "lineal", dur=0.03)
        self.pose = dict(pose)
        return out

    def capa(self, t, pon=(), quita=()):
        """Enciende o apaga capas (ojos, tapa del pecho, giroscopio, LiDAR...)."""
        return self.pon(P(self.pose, capas=(set(self.pose["capas"]) | set(pon)) - set(quita)), t)

    def va(self, t0, t1, pose, suave="suave", pasos=1, curva=None):
        """Se mueve hasta `pose` entre t0 y t1 (fracciones de la escena). Con pasos > 1 el
        movimiento se parte en tramos (arcos de verdad) y `curva` reparte la velocidad."""
        fin = mezcla(self.pose, pose, 1.0)
        out, ini, previa = [], self.pose, self.pose
        for k in range(1, pasos + 1):
            u = k / pasos
            sig = fin if k == pasos else mezcla(ini, pose, curva(u) if curva else u)
            out += self._paso(previa, sig, t0 + (t1 - t0) * (k - 1) / pasos, suave if pasos == 1 else "lineal",
                              durf=(t1 - t0) / pasos)
            previa = sig
        self.pose = fin
        return out

    def sigue(self, t0, t1, poses, suave="lineal"):
        """Pasa por varias poses repartidas por igual entre t0 y t1."""
        out, n = [], len(poses)
        for k, pose in enumerate(poses):
            out += self.va(t0 + (t1 - t0) * k / n, t0 + (t1 - t0) * (k + 1) / n, pose, suave)
        return out

    def cae(self, t0, t1, rigida, ang, piv_y, n=8, curva=acelera, piv_z=0.0, **extra):
        """Gira la pose `rigida` hasta `ang` grados alrededor de un punto (caer como un árbol, rodar)."""
        poses = [P(tumbar(rigida, ang * curva(k / n), piv_y, piv_z), **{c: v * k / n for c, v in extra.items()})
                 for k in range(1, n + 1)]
        return self.sigue(t0, t1, poses)

    def esconde(self, t=0.0):
        return self.pon(P(self.pose, visible=False), t)

    def punto(self, parte, mas=(0, 0, 0)):
        """Dónde está ahora la articulación de una parte (para etiquetas y cámaras)."""
        p = self._estado(self.pose)[self._gid(parte, None)][0]
        return (p[0] + mas[0], p[1] + mas[1], p[2] + mas[2])

    def camina(self, t0, t1, pasos, zancada=17.0, correr=False, parar=True, primero="i", tronco=None):
        """Camina (o corre) `pasos` pasos hacia donde mira. Devuelve las acciones."""
        b = self.pose
        th = zancada
        d = (L_MUSLO + L_PIERNA) * math.sin(math.radians(th))
        baja = (L_MUSLO + L_PIERNA) * (1 - math.cos(math.radians(th)))
        fx, fy = math.sin(math.radians(b["yaw"])), -math.cos(math.radians(b["yaw"]))
        tr = (14 if correr else 3) if tronco is None else tronco
        codo, kb, sube = (85, 1.1, 95) if correr else (22, 0.8, 55)
        poses, av, lado = [], 0.0, primero
        if abs(b["muslo_i"] - b["muslo_d"]) > 5:          # viene de una zancada: sigue con la pierna de atrás
            av, lado = d, ("i" if b["muslo_i"] < b["muslo_d"] else "d")
        for k in range(pasos):
            otro = "d" if lado == "i" else "i"
            # a mitad del paso: la pierna de apoyo recta y la otra en el aire
            m = P(b, x=b["x"] + fx * av, y=b["y"] + fy * av, alt=ALT - (0.02 if correr else 0), tronco=tr, codo=codo,
                  **{"muslo_" + lado: th * 1.3, "rod_" + lado: sube, "pie_" + lado: 18,
                     "muslo_" + otro: 0, "rod_" + otro: 4, "pie_" + otro: 0,
                     "brazo_" + lado: -kb * th * 0.4, "brazo_" + otro: kb * th * 0.4})
            poses.append(m)
            av += d
            # contacto: la pierna que iba en el aire queda delante
            c = P(b, x=b["x"] + fx * av, y=b["y"] + fy * av, alt=ALT - baja, tronco=tr, codo=codo,
                  **{"muslo_" + lado: th, "rod_" + lado: 0, "pie_" + lado: 0,
                     "muslo_" + otro: -th + 8, "rod_" + otro: 16, "pie_" + otro: 10,
                     "brazo_" + lado: -kb * th, "brazo_" + otro: kb * th})
            poses.append(c)
            av += d
            lado = otro
        if parar:
            poses.append(P(b, x=b["x"] + fx * av, y=b["y"] + fy * av))
        else:
            av -= d
        return self.sigue(t0, t1, poses)


def robot_quieto(pos, estilo="blanco", paleta="blanco", capas=("tapa",)):
    """Un robot de adorno, de pie y apagado (los que esperan en las bases de carga)."""
    pal = PALETAS[paleta]
    partes = _robot_esqueleto(pal) if estilo == "esqueleto" else _robot_blanco(pal)
    esq = _esqueleto(P())
    out = []
    for (parte, capa), piezas in partes.items():
        if capa and capa not in capas:
            continue
        piv = esq[parte][0]
        for q in piezas:
            q["pos"] = [pos[0] + piv[0] + q["pos"][0], pos[1] + piv[1] + q["pos"][1], pos[2] + piv[2] + q["pos"][2]]
        out += piezas
    return out


# =============================================================================
# LABORATORIO (origen). El robot se prueba en la tarima del centro, mirando a -Y.
# =============================================================================
X_ESC = 3.2                               # carril del escalón
ESC_Y0, ESC_H = -0.06, 0.18               # borde de la tarima (hacia el robot) y su altura
ESC_X1 = X_ESC + CADERA[0]                # el canto lateral queda justo bajo el centro del pie izquierdo
X_PUERTA, Y_PUERTA = -3.2, -1.0           # la casa de pruebas: la puerta de la cocina
BISAGRA = (X_PUERTA - 0.45, Y_PUERTA + 0.03, 0.0)


def _anillo(centro, radio, n, color, b, ancho=0.03, hueco=0.25):
    out = []
    for k in range(n):
        a = 2 * math.pi * k / n
        largo = 2 * math.pi * radio / n * (1 - hueco)
        out.append(N((centro[0] + radio * math.cos(a), centro[1] + radio * math.sin(a), centro[2]),
                     (ancho, largo, 0.006), color, b, rot=(0, 0, math.degrees(a))))
    return out


def _base_carga(x, y, color):
    L = [cubo((x, y, 0.05), (1.0, 0.9, 0.1), "metal_lab", "ninguna"),
         cubo((x, y + 0.42, 1.3), (0.3, 0.14, 2.5), "metal_lab", "ninguna"),
         cubo((x, y + 0.1, 2.55), (1.0, 0.8, 0.1), "metal_lab", "ninguna"),
         N((x, y + 0.34, 1.3), (0.05, 0.02, 2.2), color, 3.0),
         N((x, y - 0.3, 2.49), (0.8, 0.03, 0.02), color, 3.0)]
    L += _anillo((x, y, 0.104), 0.36, 12, color, 2.5, 0.025)
    L.append(luz((x, y - 0.25, 2.3), COLORES[color], 14, 0.1, "ninguna"))
    L += robot_quieto((x, y + 0.02, 0.1))
    return L


def _rack(x, y, lado):
    L = [cubo((x, y, 1.05), (0.6, 0.85, 2.1), "rack", "ninguna")]
    for k in range(26):
        L.append(N((x + lado * 0.305, y + rnd.uniform(-0.34, 0.34), rnd.uniform(0.25, 1.95)), (0.01, 0.035, 0.018),
                   rnd.choice(["n_verde", "n_cian", "n_cian", "n_ambar", "n_magenta"]), 4.0))
    for z in (0.55, 1.05, 1.55):
        L.append(cubo((x + lado * 0.302, y, z), (0.008, 0.8, 0.012), "metal_lab", "ninguna"))
    return L


def _lab():
    L = []
    c = lambda pos, dim, color, **k: L.append(cubo(pos, dim, color, "ninguna", **k))    # noqa: E731
    c((0, -1.6, -0.1), (12.8, 15.4, 0.2), "suelo_lab")
    c((0, -1.6, 3.75), (12.8, 15.4, 0.2), "techo_lab")
    c((0, 5.7, 1.85), (12.8, 0.3, 3.9), "pared_lab")                 # fondo (detrás del robot)
    c((0, -9.2, 1.85), (12.8, 0.3, 3.9), "pared_lab")
    c((-6.3, -1.6, 1.85), (0.3, 15.4, 3.9), "pared_lab")
    c((6.3, -1.6, 1.85), (0.3, 15.4, 3.9), "pared_lab")
    # --- pared del fondo: paneles en relieve con neón en las juntas ---
    for i in range(-4, 5):
        for j, z in enumerate((0.58, 1.72, 2.86)):
            if i == 0 and j > 0:
                continue                                              # ahí va la pantalla grande
            c((i * 1.4, 5.5, z), (1.3, 0.1, 1.04), "panel_lab")
    for z in (1.15, 2.29):
        L.append(N((0, 5.52, z), (12.4, 0.02, 0.03), "n_cian", 3.0))
    for x, col in ((-4.9, "n_magenta"), (-2.1, "n_cian"), (2.1, "n_magenta"), (4.9, "n_cian")):
        L.append(N((x, 5.52, 1.75), (0.04, 0.02, 3.4), col, 3.5))
    # pantalla grande con el nombre del laboratorio y un «latido»
    c((0, 5.46, 2.3), (2.7, 0.08, 1.75), "metal_lab")
    L.append(N((0, 5.41, 2.3), (2.5, 0.02, 1.55), "pantalla_lab", 1.2))
    L.append(texto3d("LAB 07", (-0.7, 5.39, 2.88), 0.2, "n_cian", (90, 0, 0), 3.0, anim="ninguna"))
    L.append(texto3d("PRUEBAS DE ROBOT", (0.0, 5.39, 1.7), 0.14, "n_blanco", (90, 0, 0), 2.0, anim="ninguna"))
    for k in range(22):
        h = 0.08 + 0.5 * abs(math.sin(k * 1.7) * math.cos(k * 0.6))
        L.append(N((-1.05 + k * 0.1, 5.39, 2.3), (0.05, 0.01, h), "n_magenta" if k % 5 == 2 else "n_cian", 3.0))
    # bases de carga con robots apagados
    L += _base_carga(-3.5, 4.75, "n_magenta") + _base_carga(3.5, 4.75, "n_cian")
    # --- paredes laterales: tubos de neón y armarios de servidores ---
    for y in (-7.5, -5.5, -3.5, -1.5, 0.5, 2.5, 4.5):
        L.append(N((-6.13, y, 1.7), (0.03, 0.05, 2.6), "n_cian", 3.5))
        L.append(N((6.13, y, 1.7), (0.03, 0.05, 2.6), "n_magenta", 3.5))
    for y in (1.3, 2.3, 3.3):
        L += _rack(-5.8, y, 1)
    for y in (-5.2, -4.2):
        L += _rack(5.8, y, -1)
    # --- techo: vigas y barras de luz ---
    for y in (-7, -4, -1, 2, 5):
        c((0, y, 3.52), (12.6, 0.16, 0.26), "metal_lab")
    for x in (-3.3, 0.0, 3.3):
        for y in (-5.5, -2.5, 0.5, 3.5):
            L.append(N((x, y, 3.62), (0.16, 2.0, 0.04), "n_blanco", 1.3))
    # --- suelo: cuadrícula tenue, carril y tarima del centro ---
    for k in range(-6, 7):
        L.append(N((k * 1.0, -1.6, 0.003), (0.012, 15.0, 0.004), "n_azul", 0.55))
    for k in range(-9, 6):
        L.append(N((0, k * 1.0, 0.003), (12.4, 0.012, 0.004), "n_azul", 0.55))
    for x in (-0.95, 0.95):
        L.append(N((x, -3.4, 0.005), (0.035, 9.0, 0.006), "n_cian", 2.0))
    L += _anillo((0, 0, 0.006), 1.05, 30, "n_cian", 3.0, 0.04)
    L += _anillo((0, 0, 0.006), 0.78, 12, "n_magenta", 2.5, 0.02, 0.6)
    # --- pórtico de montaje detrás de la tarima ---
    for s in (-1, 1):
        c((s * 1.55, 1.7, 1.5), (0.16, 0.16, 3.0), "metal_lab")
        L.append(N((s * 1.55, 1.615, 1.5), (0.035, 0.012, 2.7), "n_cian" if s < 0 else "n_magenta", 3.5))
        c((s * 1.55, 1.7, 0.04), (0.5, 0.5, 0.08), "rack")
    c((0, 1.7, 3.05), (3.4, 0.2, 0.2), "metal_lab")
    L.append(N((0, 1.595, 3.05), (3.0, 0.012, 0.035), "n_cian", 2.0))
    for x in (-0.5, 0.5):
        L.append(segmento((x, 1.7, 2.95), (x * 0.6, 1.6, 2.25), 0.012, "r_oscuro", "ninguna"))
        L.append(cubo((x * 0.6, 1.6, 2.2), (0.07, 0.07, 0.1), "raya", "ninguna"))
    # --- banco de trabajo con monitores (derecha, al fondo) ---
    c((5.2, 2.6, 0.82), (1.2, 2.4, 0.07), "metal_lab")
    for y in (1.5, 3.7):
        c((5.2, y, 0.4), (1.1, 0.08, 0.8), "rack")
    for k, y in enumerate((1.9, 2.6, 3.3)):
        c((5.55, y, 1.2), (0.05, 0.62, 0.42), "rack")
        L.append(N((5.52, y, 1.2), (0.01, 0.56, 0.36), ("n_cian", "n_verde", "n_magenta")[k], 1.6))
        c((5.55, y, 0.92), (0.06, 0.08, 0.15), "rack")
    L.append(luz((4.9, 2.6, 1.3), (0.3, 0.8, 1.0), 10, 0.2, "ninguna"))
    c((4.85, 2.0, 0.92), (0.3, 0.2, 0.12), "caja_lab")
    L.append(segmento((4.8, 3.1, 0.87), (4.95, 3.4, 1.15), 0.03, "r_casco", "ninguna"))      # un brazo de repuesto
    L.append(segmento((4.95, 3.4, 1.15), (4.7, 3.55, 1.3), 0.026, "r_casco", "ninguna"))
    L.append(esfera((4.95, 3.4, 1.15), 0.09, "r_oscuro", "ninguna"))
    # --- cajas, carrito y cables por el suelo ---
    for (x, y, w, h) in ((-5.2, -0.2, 0.9, 0.7), (-5.3, -0.25, 0.6, 0.5), (5.5, -7.2, 0.8, 0.6), (4.6, 5.0, 0.7, 0.9),
                         (-1.6, 4.9, 0.7, 0.55), (1.5, 5.0, 0.6, 0.8)):
        z = 0.7 + h / 2 if (x, y) == (-5.3, -0.25) else h / 2
        c((x, y, z), (w, w, h), "caja_lab")
        L.append(cubo((x, y, z), (w + 0.01, w + 0.01, 0.06), "raya", "ninguna"))
    for pts in (((-1.55, 1.5, 0.02), (-2.6, 2.6, 0.02), (-4.4, 3.0, 0.02), (-5.5, 3.3, 0.02)),
                ((1.55, 1.5, 0.02), (2.4, 3.2, 0.02), (4.6, 3.4, 0.02))):
        for a, b in zip(pts, pts[1:]):
            L.append(segmento(a, b, 0.018, "r_oscuro", "ninguna"))
    # --- luces: principal fría desde delante, contras cian y magenta que recortan la silueta ---
    L.append(foco((-2.4, -3.4, 3.3), (0, 0, 1.0), (0.75, 0.88, 1.0), 760, 55, 0.3))
    L.append(foco((2.6, 3.6, 3.2), (0, 0, 1.2), (1.0, 0.1, 0.6), 900, 50, 0.2))
    L.append(foco((-2.6, 3.6, 3.2), (0, 0, 1.2), (0.05, 0.6, 1.0), 900, 50, 0.2))
    L.append(luz((0.5, -4.5, 2.6), (0.35, 0.45, 1.0), 110, 0.6, "ninguna"))
    L.append(luz((0, 4.6, 2.4), (0.3, 0.5, 1.0), 60, 0.5, "ninguna"))
    for x, rgb in ((-5.2, (0.1, 0.7, 1.0)), (5.2, (1.0, 0.1, 0.6))):
        for y in (-5.5, -1.5, 2.5):
            L.append(luz((x, y, 1.8), rgb, 45, 0.4, "ninguna"))
    return L


def _escalon():
    """Tarima de pruebas: un escalón de 18 cm con el canto marcado."""
    x0, x1, y0, y1, h = X_ESC - 1.3, ESC_X1, ESC_Y0 - 1.9, ESC_Y0, ESC_H
    cx, cy, w, d = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
    L = [cubo((cx, cy, h / 2), (w, d, h), "metal_lab", "ninguna"),
         cubo((cx, y1 + 0.004, h / 2), (w, 0.01, h * 0.55), "raya", "ninguna"),
         N((cx, y1 - 0.015, h + 0.003), (w, 0.03, 0.006), "n_cian", 3.5),
         N((x1 - 0.012, cy, h + 0.003), (0.024, d, 0.006), "n_magenta", 3.5),
         N((x0 + 0.012, cy, h + 0.003), (0.024, d, 0.006), "n_cian", 3.5),
         cubo((x1 + 0.004, cy, h / 2), (0.01, d, h * 0.55), "raya", "ninguna")]
    L.append(foco((X_ESC + 1.8, 2.4, 3.2), (X_ESC, -0.2, 0.8), (1.0, 0.1, 0.6), 700, 45, 0.2))
    L.append(foco((X_ESC - 2.2, 2.8, 3.2), (X_ESC, -0.2, 0.8), (0.05, 0.6, 1.0), 500, 45, 0.2))
    L.append(foco((X_ESC - 0.8, -3.2, 2.8), (X_ESC, -0.2, 0.7), (0.8, 0.9, 1.0), 520, 45, 0.3))
    return L


def _casa():
    """Casa de pruebas dentro del laboratorio: una pared con la puerta de la cocina."""
    L = []
    c = lambda pos, dim, color, **k: L.append(cubo(pos, dim, color, "ninguna", **k))    # noqa: E731
    x, y = X_PUERTA, Y_PUERTA
    c((x - 0.975, y, 1.3), (1.05, 0.12, 2.6), "pared_casa")
    c((x + 0.975, y, 1.3), (1.05, 0.12, 2.6), "pared_casa")
    c((x, y, 2.33), (0.9, 0.12, 0.54), "pared_casa")
    c((x - 1.5, y - 1.45, 1.3), (0.12, 2.9, 2.6), "panel_lab")
    c((x + 1.5, y - 1.45, 1.3), (0.12, 2.9, 2.6), "panel_lab")
    c((x, y - 2.9, 1.3), (3.0, 0.12, 2.6), "panel_lab")
    c((x, y - 1.45, 2.65), (3.12, 3.02, 0.1), "panel_lab")
    c((x, y - 1.45, 0.01), (2.9, 2.8, 0.02), "marco")                                    # suelo claro de la cocina
    c((x - 1.43, y - 1.45, 1.3), (0.02, 2.8, 2.6), "pared_casa")                         # paredes claras por dentro
    c((x + 1.43, y - 1.45, 1.3), (0.02, 2.8, 2.6), "pared_casa")
    c((x, y - 2.83, 1.3), (2.9, 0.02, 2.6), "pared_casa")
    for s in (-1, 1):
        c((x + s * 0.49, y + 0.065, 1.05), (0.08, 0.03, 2.1), "marco")
    c((x, y + 0.065, 2.1), (1.06, 0.03, 0.08), "marco")
    c((x, y + 0.062, 0.05), (3.0, 0.02, 0.1), "marco")                                   # rodapié
    L.append(texto3d("COCINA", (x, y + 0.075, 2.36), 0.2, "n_calido", (90, 0, 180), 4.0, anim="ninguna"))
    L.append(N((x, y + 0.07, 2.2), (0.75, 0.01, 0.015), "n_calido", 3.0))
    L.append(texto3d("CASA DE PRUEBAS", (x + 1.565, y - 1.45, 1.75), 0.2, "n_cian", (90, 0, 90), 3.0, anim="ninguna"))
    for dy in (-0.15, -2.75):
        L.append(N((x + 1.565, y + dy, 1.3), (0.012, 0.04, 2.4), "n_magenta", 3.0))
    L.append(N((x + 1.565, y - 1.45, 1.45), (0.012, 2.3, 0.025), "n_cian", 3.0))
    # la puerta: gira sobre su bisagra (grupo «puerta»)
    p = [cubo((x, y + 0.03, 1.025), (0.88, 0.05, 2.03), "puerta", "ninguna"),
         cubo((x, y + 0.058, 1.5), (0.6, 0.012, 0.75), "madera", "ninguna"),
         cubo((x, y + 0.058, 0.55), (0.6, 0.012, 0.75), "madera", "ninguna"),
         cubo((x + 0.36, y + 0.066, 1.02), (0.05, 0.02, 0.16), "pomo", "ninguna"),
         cilindro((x + 0.36, y + 0.1, 1.02), 0.022, 0.07, "pomo", "ninguna", (90, 0, 0)),
         esfera((x + 0.36, y + 0.14, 1.02), 0.06, "pomo", "ninguna")]
    L += grupo("puerta", p, BISAGRA)
    # dentro: la cocina, con luz cálida
    for mod, dx, alto in (("kitchenfridge", -1.05, 1.85), ("kitchencabinet", -0.4, 0.9), ("kitchenstove", 0.25, 0.9),
                          ("kitchensink", 0.9, 0.9)):
        L.append(modelo("furniture-kit/" + mod, (x + dx, y - 2.55, 0.02), alto=alto, rumbo=0, anim="ninguna"))
    L.append(modelo("furniture-kit/kitchencabinetupperdouble", (x + 0.4, y - 2.65, 1.5), alto=0.6, anim="ninguna"))
    L.append(luz((x, y - 1.3, 2.3), (1.0, 0.68, 0.38), 190, 0.3, "ninguna"))
    # flecha en el suelo hacia la puerta
    for k in range(4):
        yk = y + 0.6 + k * 0.5
        L.append(N((x - 0.11, yk + 0.08, 0.005), (0.3, 0.035, 0.006), "n_calido", 2.5, rot=(0, 0, 40)))
        L.append(N((x + 0.11, yk + 0.08, 0.005), (0.3, 0.035, 0.006), "n_calido", 2.5, rot=(0, 0, -40)))
    L.append(foco((x + 2.2, y + 3.2, 3.2), (x, y, 1.2), (0.8, 0.9, 1.0), 420, 50, 0.3))
    L.append(foco((x - 0.3, y + 3.4, 3.3), (x, y + 0.8, 1.0), (1.0, 0.1, 0.6), 350, 45, 0.2))
    return L


def _dedo():
    """La mano que da el toquecito: un puño gigante con el índice estirado. Origen en la yema;
    apunta hacia -Y. Espera aparcada."""
    piel = "piel"
    cy = lambda y, r, largo, col, x=0.0, z=0.0: cilindro((x, y, z), r, largo, col, "ninguna", (90, 0, 0))    # noqa: E731
    p = [cy(0.3, 0.055, 0.52, piel), esfera((0, 0.035, 0), (0.112, 0.13, 0.112), piel, "ninguna"),
         cubo((0, 0.06, 0.047), (0.075, 0.1, 0.014), "uña", "ninguna", (6, 0, 0)),
         cy(0.27, 0.057, 0.01, "ladrillo"), cy(0.3, 0.057, 0.01, "ladrillo"),
         esfera((0, 0.56, 0.0), 0.15, piel, "ninguna"),                                   # nudillo
         cubo((0, 0.8, -0.13), (0.4, 0.44, 0.42), piel, "ninguna"),                       # puño
         cubo((0, 0.585, -0.2), (0.38, 0.1, 0.27), piel, "ninguna")]                      # dedos doblados
    for k in range(2):
        p.append(cubo((0, 0.532, -0.13 - 0.1 * k), (0.39, 0.012, 0.012), "ladrillo", "ninguna"))
    p += [cy(0.72, 0.062, 0.3, piel, x=0.215, z=-0.02), esfera((0.215, 0.56, -0.02), 0.125, piel, "ninguna"),   # pulgar
          cy(1.13, 0.15, 0.3, piel, z=-0.13), cy(1.6, 0.21, 0.7, "manga", z=-0.13), cy(1.27, 0.225, 0.09, "n_cian", z=-0.13),
          luz((0.9, 0.2, 0.4), (1.0, 0.85, 0.75), 16, 0.2, "ninguna")]
    return aparcar(grupo("dedo", p, (0, 0, 0)))


POS = {"dedo": [0.0, 0.0, -PARK], "mareo": [0.0, 0.0, -PARK], "abanico": [0.0, 0.0, -PARK],
       "flash": [0.0, 0.0, -PARK]}                 # dónde está cada grupo móvil (su origen)


def g_en(id, pos, t=0.0):
    """Lleva de golpe un grupo móvil (dedo, estrellas del mareo...) a pos; None lo aparca."""
    pos = pos or (POS[id][0], POS[id][1], POS[id][2] - PARK)
    d = [pos[i] - POS[id][i] for i in range(3)]
    POS[id][:] = pos
    return [salto(id, t, d)]


def g_va(id, pos, t, durf, suave="suave"):
    d = [pos[i] - POS[id][i] for i in range(3)]
    POS[id][:] = pos
    return [acc(id, t, d, durf=durf, suave=suave)]


def _moviles():
    L = []
    # estrellas del mareo: giran sobre la cabeza
    p = []
    for k in range(3):
        a = 2 * math.pi * k / 3
        x, y = 0.2 * math.cos(a), 0.2 * math.sin(a)
        p += [N((x, y, 0), (0.09, 0.022, 0.022), "n_amarillo", 5.0, rot=(0, 0, 0)),
              N((x, y, 0), (0.022, 0.022, 0.09), "n_amarillo", 5.0),
              N((x, y, 0), (0.022, 0.09, 0.022), "n_amarillo", 5.0)]
    L += aparcar(grupo("mareo", p, (0, 0, 0)))
    # el rayo del LiDAR girando desde la cabeza
    p = [N((0, -1.3, 0), (0.012, 2.6, 0.012), "n_verde", 5.0), N((0, -2.6, 0), (0.05, 0.05, 0.05), "n_verde", 6.0),
         luz((0, -0.6, 0.1), (0.2, 1.0, 0.3), 3, 0.05, "ninguna")]
    L += aparcar(grupo("abanico", p, (0, 0, 0)))
    L += aparcar(grupo("flash", [luz((0, 0, 0), (0.7, 0.9, 1.0), 260, 0.3, "ninguna")], (0, 0, 0)))
    return L


# =============================================================================
# PISTA DE NOCHE (y = +120): el campeón cruza la meta de la media maratón
# =============================================================================
TY = 120.0
Y_META = TY + 4.0


def _pista():
    L = []
    c = lambda pos, dim, color, **k: L.append(cubo(pos, dim, color, "ninguna", **k))    # noqa: E731
    c((0, TY + 14, -0.1), (60, 90, 0.2), "suelo_lab")
    c((0, TY + 14, 0.01), (5.0, 80, 0.02), "pista")
    for k in range(5):
        L.append(N((-2.5 + 1.25 * k, TY + 14, 0.024), (0.05, 80, 0.006), "n_blanco", 0.9))
    for s in (-1, 1):                                                 # vallas de LED a los lados
        c((s * 3.3, TY + 14, 0.45), (0.12, 80, 0.9), "rack")
        L.append(N((s * 3.23, TY + 14, 0.72), (0.02, 80, 0.07), "n_cian" if s < 0 else "n_magenta", 3.5))
        L.append(N((s * 3.23, TY + 14, 0.3), (0.02, 80, 0.035), "n_magenta" if s < 0 else "n_cian", 3.0))
        for k in range(14):                                           # gradas con móviles encendidos
            c((s * (5.2 + 0.9 * (k % 5)), TY + 14, 0.5 + 0.55 * (k % 5)), (0.9, 80, 1.0 + 1.1 * (k % 5)), "grada")
        for k in range(70):
            fila = rnd.randrange(5)
            L.append(N((s * (4.78 + 0.9 * fila), TY - 4 + rnd.uniform(0, 44), 1.25 + 1.1 * fila + rnd.uniform(0, 0.3)),
                       (0.02, 0.05, 0.05), rnd.choice(["n_blanco", "n_blanco", "n_cian", "n_calido"]), 4.0))
        # torres de focos
        for y in (TY + 9, TY + 30):
            c((s * 10.5, y, 7), (0.3, 0.3, 14), "metal_lab")
            c((s * 10.3, y, 14.2), (0.3, 2.6, 1.6), "rack")
            for i in range(4):
                for j in range(2):
                    L.append(N((s * 10.12, y - 0.9 + 0.6 * i, 13.8 + 0.7 * j), (0.03, 0.42, 0.5), "n_blanco", 7.0))
    # arco de meta con el marcador
    for s in (-1, 1):
        c((s * 2.95, Y_META, 1.9), (0.3, 0.3, 3.8), "metal_lab")
        L.append(N((s * 2.95, Y_META - 0.16, 1.9), (0.06, 0.012, 3.4), "n_cian", 3.5))
    c((0, Y_META, 3.55), (6.2, 0.34, 1.5), "rack")
    L.append(N((0, Y_META - 0.176, 3.55), (5.9, 0.01, 1.3), "pantalla_lab", 1.0))
    L.append(texto3d("MEDIA MARATÓN  21 KM", (0, Y_META - 0.19, 4.02), 0.2, "n_blanco", (90, 0, 0), 2.5, anim="ninguna"))
    L.append(texto3d("ROBOT   50 MIN", (0, Y_META - 0.19, 3.58), 0.44, "n_ambar", (90, 0, 0), 4.0, anim="ninguna"))
    L.append(texto3d("RÉCORD HUMANO   57 MIN", (0, Y_META - 0.19, 3.12), 0.23, "n_cian", (90, 0, 0), 3.0, anim="ninguna"))
    L.append(N((0, Y_META, 0.03), (5.0, 0.12, 0.008), "n_blanco", 3.0))                   # línea de meta
    # luces: contra fuerte desde el fondo y relleno frío desde delante
    L.append(foco((0, TY + 34, 9), (0, TY + 6, 1), (0.7, 0.85, 1.0), 6000, 40, 0.5))
    L.append(foco((-5, TY - 4, 6), (0, TY + 3, 1), (0.6, 0.75, 1.0), 4500, 50, 0.5))
    L.append(foco((5, TY + 2, 5), (0, TY + 5, 1), (1.0, 0.3, 0.7), 900, 60, 0.5))
    L.append(luz((0, Y_META - 1.2, 3.2), (1.0, 0.6, 0.2), 60, 0.4, "ninguna"))
    return L


# =============================================================================
# SIMULADOR (x = +120): una cuadrícula de robots virtuales que se caen y se levantan
# =============================================================================
SX = 120.0
SIM_COLS, SIM_FILAS, SIM_DX, SIM_DY = 7, 10, 1.5, 1.7
SIM_Y0 = -2.5


def _sim_pos(i, j):
    return (SX + (i - (SIM_COLS - 1) / 2) * SIM_DX, SIM_Y0 + j * SIM_DY)


def _robot_sim(x, y, partes=("cuerpo", "pi", "pd")):
    """Robot virtual sencillo (holograma azul). Devuelve {parte: piezas}."""
    az, b = "sim_cuerpo", 0.7
    out = {"cuerpo": [cubo((x, y, 1.14), (0.36, 0.2, 0.5), az, "ninguna", brillo=b),
                      cubo((x, y, 1.56), (0.22, 0.22, 0.22), az, "ninguna", brillo=b),
                      N((x, y - 0.112, 1.57), (0.17, 0.012, 0.05), "n_cian", 5.0),
                      N((x, y - 0.102, 1.2), (0.1, 0.012, 0.1), "n_magenta", 3.5),
                      cubo((x - 0.235, y, 1.08), (0.09, 0.11, 0.56), az, "ninguna", brillo=b),
                      cubo((x + 0.235, y, 1.08), (0.09, 0.11, 0.56), az, "ninguna", brillo=b)],
           "pi": [cubo((x + 0.095, y, 0.43), (0.12, 0.13, 0.86), az, "ninguna", brillo=b),
                  cubo((x + 0.095, y - 0.05, 0.035), (0.13, 0.25, 0.07), "n_cian", "ninguna", brillo=1.5)],
           "pd": [cubo((x - 0.095, y, 0.43), (0.12, 0.13, 0.86), az, "ninguna", brillo=b),
                  cubo((x - 0.095, y - 0.05, 0.035), (0.13, 0.25, 0.07), "n_cian", "ninguna", brillo=1.5)]}
    return out


COLORES["sim_cuerpo"] = (0.02, 0.14, 0.42)
Y_BARRA = SIM_Y0 + SIM_FILAS * SIM_DY + 1.0


def _simulador():
    L = []
    w, d = SIM_COLS * SIM_DX + 9, SIM_FILAS * SIM_DY + 26
    yc = SIM_Y0 + (SIM_FILAS - 1) * SIM_DY / 2 + 6
    L.append(cubo((SX, yc, -0.1), (w + 30, d + 30, 0.2), "suelo_lab", "ninguna"))
    for i in range(-8, SIM_COLS + 8):                                  # rayas a lo largo
        L.append(N((SX + (i - SIM_COLS / 2) * SIM_DX, yc, 0.004), (0.03, d, 0.006), "n_cian", 1.6))
    rayas = [N((SX, SIM_Y0 + (j - 6.5) * SIM_DY, 0.004), (w + 14, 0.03, 0.006), "n_cian", 1.6)
             for j in range(SIM_FILAS + 22)]
    L += grupo("sim_rayas", rayas, (SX, 0, 0))
    # A: cada robot es su propio grupo (se caen y se levantan por su cuenta)
    for j in range(SIM_FILAS):
        for i in range(SIM_COLS):
            x, y = _sim_pos(i, j)
            r = _robot_sim(x, y)
            L += grupo(f"simA_{i}_{j}", r["cuerpo"] + r["pi"] + r["pd"], (x, y, 0))
    # B: los mismos robots listos para correr a la vez (piernas agrupadas por fila). Aparcados.
    B = []
    for j in range(SIM_FILAS):
        for i in range(SIM_COLS):
            x, y = _sim_pos(i, j)
            r = _robot_sim(x, y)
            B += grupo("simB_c", r["cuerpo"], (SX, 0, 0))
            B += grupo(f"simB_i{j}", r["pi"], (SX, y, 0.86))
            B += grupo(f"simB_d{j}", r["pd"], (SX, y, 0.86))
    L += aparcar(B)
    # barra de progreso al fondo
    L.append(cubo((SX, Y_BARRA, 3.9), (11.4, 0.1, 2.5), "rack", "ninguna"))
    L.append(N((SX, Y_BARRA - 0.06, 3.35), (10.7, 0.01, 0.66), "pantalla_lab", 1.0))
    L += grupo("txt_a", [texto3d("ENTRENANDO IA...", (SX, Y_BARRA - 0.08, 4.42), 0.62, "n_cian", (90, 0, 0), 3.0, anim="ninguna")],
               (SX, Y_BARRA, 4.42))
    L += aparcar(grupo("txt_b", [texto3d("¡APRENDIDO!", (SX, Y_BARRA - 0.08, 4.42), 0.7, "n_verde", (90, 0, 0), 4.0,
                                         anim="ninguna")], (SX, Y_BARRA, 4.42)))
    yf = Y_BARRA + 3.0                                                 # horizonte: rejilla vertical y sol retro
    for k in range(-12, 13):
        L.append(N((SX + k * 1.5, yf, 6.0), (0.05, 0.05, 12.0), "n_cian", 2.2))
    for k in range(1, 9):
        L.append(N((SX, yf, k * 1.5), (36.0, 0.05, 0.05), "n_cian", 2.2))
    L.append(cilindro((SX, yf + 2.0, 3.6), 4.2, 0.1, "n_magenta", "ninguna", (90, 0, 0), brillo=1.5))
    for k in range(5):
        L.append(cubo((SX, yf + 1.9, 0.5 + 0.95 * k), (9.0, 0.14, 0.42 - 0.07 * k), "suelo_lab", "ninguna"))
    L.append(foco((SX, SIM_Y0 - 5, 10), (SX, SIM_Y0 + 6, 0), (0.5, 0.8, 1.0), 5000, 70, 0.6))
    L.append(foco((SX + 3, Y_BARRA + 6, 7), (SX, SIM_Y0 + 6, 0.5), (1.0, 0.15, 0.6), 6000, 60, 0.5))
    L.append(foco((SX - 6, Y_BARRA + 2, 7), (SX, SIM_Y0 + 6, 0.5), (0.1, 0.5, 1.0), 4000, 60, 0.5))
    return L


# =============================================================================
# Lo que ve el robot: orientar textos y marcos hacia una cámara (HUD) y nube de puntos del LiDAR
# =============================================================================
def _un(v):
    n = math.sqrt(sum(c * c for c in v)) or 1.0
    return tuple(c / n for c in v)


def _cruz(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


class Hud:
    """Coloca cosas planas delante de una cámara (en cam, mirando a objetivo), de cara a ella."""

    def __init__(self, cam, objetivo, dist=1.0):
        self.c, self.d = cam, dist
        self.f = _un(tuple(objetivo[i] - cam[i] for i in range(3)))
        self.r = _un(_cruz(self.f, (0, 0, 1)))
        self.u = _cruz(self.r, self.f)
        r, u, f = self.r, self.u, self.f
        self.rot = (math.degrees(math.atan2(u[2], -f[2])), -math.degrees(math.asin(r[2])),
                    math.degrees(math.atan2(r[1], r[0])))

    def en(self, a, b, mas=0.0):
        """Punto a `a` metros a la derecha y `b` arriba del centro de la imagen."""
        d = self.d + mas
        return tuple(self.c[i] + self.f[i] * d + self.r[i] * a + self.u[i] * b for i in range(3))

    def texto(self, s, a, b, tam, color, brillo=3.0, **k):
        return texto3d(s, self.en(a, b), tam, color, self.rot, brillo, anim=k.pop("anim", "ninguna"), **k)

    def barra(self, a, b, ancho, alto, color, brillo=3.0, mas=0.0, **k):
        return cubo(self.en(a, b, mas), (ancho, alto, 0.002), color, k.pop("anim", "ninguna"), self.rot, brillo=brillo, **k)

    def marco(self, a, b, w, h, color, g=0.006, brillo=3.0, esquinas=None, **k):
        """Rectángulo hueco (o solo sus esquinas) centrado en (a, b)."""
        out = []
        if esquinas:
            for sx in (-1, 1):
                for sy in (-1, 1):
                    out.append(self.barra(a + sx * (w / 2 - esquinas / 2), b + sy * h / 2, esquinas, g, color, brillo, **dict(k)))
                    out.append(self.barra(a + sx * w / 2, b + sy * (h / 2 - esquinas / 2), g, esquinas, color, brillo, **dict(k)))
            return out
        for sy in (-1, 1):
            out.append(self.barra(a, b + sy * h / 2, w + g, g, color, brillo, **dict(k)))
        for sx in (-1, 1):
            out.append(self.barra(a + sx * w / 2, b, g, h, color, brillo, **dict(k)))
        return out


LX = -120.0
CAM_NUBE = (LX, 2.3, 1.6)
MIRA_NUBE = (LX, -1.0, 1.8)
T_NUBE = 0.4                               # cuándo se corta a lo que ve el robot
NUBE_T = (0.405, 0.76)                     # tramo de la escena en que barre el láser
ANCHO_NUBE = 1.3                           # medio ancho del pasillo


def _nube():
    """El pasillo hasta la puerta de la cocina, dibujado en puntos por el láser (de izquierda a derecha)."""
    r = random.Random(11)
    pts = []                                             # (x, y, z, color)
    w, alto, y0, y1 = ANCHO_NUBE, 2.6, -1.0, 1.9

    def rejilla(n, m):
        return [(i, j) for i in range(n + 1) for j in range(m + 1)]

    for i, j in rejilla(26, 26):                         # pared del fondo, con la puerta en ámbar
        x, z = -w + 2 * w * i / 26, alto * j / 26
        puerta = abs(x) < 0.46 and z < 2.06
        marco = abs(x) < 0.56 and z < 2.16 and not puerta
        if marco:
            continue
        pts.append((x, y0 + (0.05 if puerta else 0), z, "n_ambar" if puerta else "n_verde"))
    for s in (-1, 1):                                    # paredes del pasillo
        for i, j in rejilla(18, 17):
            y, z = y0 + (y1 - y0) * i / 18, alto * j / 17
            cuadro = s == 1 and 0.0 < y < 0.9 and 1.2 < z < 1.9
            pts.append((s * (w - (0.04 if cuadro else 0)), y, z, "n_cian" if cuadro else "n_verde"))
    for i, j in rejilla(12, 16):                         # suelo y techo
        x, y = -w + 2 * w * i / 12, y0 + (y1 - y0) * j / 16
        pts.append((x, y, 0.0, "suelo"))
        if j % 2 == 0:
            pts.append((x, y, alto, "suelo"))
    for i, j in rejilla(5, 8):                           # una cómoda a la izquierda
        pts.append((w - 0.45, -0.75 + 1.1 * j / 8, 0.85 * i / 5, "n_cian"))
        pts.append((w - 0.45 * i / 5, -0.75 + 1.1 * j / 8, 0.85, "n_cian"))
    for k in range(70):                                  # una planta a la derecha
        a, h = r.uniform(0, 6.28), r.uniform(0, 1)
        rad = 0.14 if h < 0.3 else 0.3 * math.sin(math.pi * min(1, (h - 0.25) / 0.75)) + 0.03
        pts.append((-w + 0.4 + rad * math.cos(a), -0.35 + rad * math.sin(a), 1.35 * h, "n_cian"))
    az = [math.atan2(x, CAM_NUBE[1] - y) for x, y, z, _ in pts]
    a0, a1 = min(max(az), math.radians(23.5)), max(min(az), -math.radians(23.5))
    out = []
    for (x, y, z, col), a in zip(pts, az):
        if abs(a) > math.radians(27):
            continue
        u = (a0 - a) / (a0 - a1)
        dist = math.hypot(x, CAM_NUBE[1] - y)
        tam = 0.016 + 0.004 * dist
        t = NUBE_T[0] + (NUBE_T[1] - NUBE_T[0]) * u + r.uniform(0, 0.02)
        if col == "suelo":                               # el suelo ya está medido al cortar: nunca queda la pantalla vacía
            col, t = "n_verde", T_NUBE - 0.004
        out.append(cubo((LX + x + r.uniform(-0.012, 0.012), y + r.uniform(-0.012, 0.012), z + r.uniform(-0.012, 0.012)),
                        (tam, tam, tam), col, "aparecer", brillo=5.0, mudo=True, t=t))
    return out, math.degrees(a0), math.degrees(a1)


def _laser_nube():
    """El plano del láser: gira sobre la cámara, así que se ve como una raya vertical que barre."""
    p = [N((LX, CAM_NUBE[1] - 3.4, 1.3), (0.012, 3.6, 3.4), "n_verde", 4.0),
         luz((LX, CAM_NUBE[1] - 1.5, 1.5), (0.2, 1.0, 0.3), 4, 0.1, "ninguna")]
    return aparcar(grupo("barrido", p, (LX, CAM_NUBE[1], 0)))


# =============================================================================
# TU CUARTO (y = -120), a oscuras. La cama tiene la cabecera en la pared +Y; el robot, en la
# esquina del fondo. CAM_CAMA es tu mirada desde la almohada; CAM_ROBOT, lo que ve él.
# =============================================================================
BY = -120.0
CAMA = (0.55, BY + 1.15)                              # centro de la cama
ESQUINA = (-1.3, BY - 1.6)                            # donde espera el robot
PIE_CAMA = (0.3, BY - 0.2)                          # donde aparece al final
CAM_CAMA = (0.62, BY + 1.95, 0.98)
TU_CABEZA = (0.55, BY + 1.72, 0.68)
FK = "furniture-kit/"


def _yaw_hacia(desde, hacia):
    """Giro para que un robot en `desde` mire a `hacia` (de pie mira a -Y)."""
    return math.degrees(math.atan2(hacia[0] - desde[0], -(hacia[1] - desde[1])))


def _cuarto():
    L = []
    c = lambda pos, dim, color, **k: L.append(cubo(pos, dim, color, "ninguna", **k))    # noqa: E731
    w, d, h = 1.95, 2.25, 2.5
    c((0, BY, -0.05), (2 * w, 2 * d, 0.1), "suelo_cuarto")
    c((0, BY, h + 0.05), (2 * w + 0.2, 2 * d + 0.2, 0.1), "pared_cuarto")
    c((0, BY + d + 0.05, h / 2), (2 * w + 0.2, 0.1, h), "pared_cuarto")
    c((w + 0.05, BY, h / 2), (0.1, 2 * d, h), "pared_cuarto")
    # pared de la izquierda (-X) con ventana: persiana y luz de luna
    c((-w - 0.05, BY + 1.35, h / 2), (0.1, 1.8, h), "pared_cuarto")
    c((-w - 0.05, BY - 1.6, h / 2), (0.1, 1.3, h), "pared_cuarto")
    c((-w - 0.05, BY - 0.25, 0.45), (0.1, 1.4, 0.9), "pared_cuarto")
    c((-w - 0.05, BY - 0.25, 2.3), (0.1, 1.4, 0.4), "pared_cuarto")
    L.append(N((-w - 0.09, BY - 0.25, 1.5), (0.02, 1.4, 1.2), "n_azul", 0.9))
    for k in range(9):
        c((-w - 0.02, BY - 0.25, 0.97 + 0.135 * k), (0.03, 1.42, 0.075), "pared_cuarto")
    c((-w + 0.01, BY - 0.25, 0.88), (0.12, 1.5, 0.04), "marco")
    L.append(foco((-w + 0.12, BY - 0.25, 1.75), (0.7, BY + 0.6, 0.3), (0.4, 0.55, 1.0), 130, 95, 0.1))
    L.append(luz((-w + 0.5, BY - 0.3, 1.5), (0.35, 0.5, 1.0), 9, 0.3, "ninguna"))
    # pared del fondo (-Y): la puerta, con luz por debajo
    c((-0.95, BY - d - 0.05, h / 2), (2.0, 0.1, h), "pared_cuarto")
    c((1.5, BY - d - 0.05, h / 2), (0.9, 0.1, h), "pared_cuarto")
    c((0.55, BY - d - 0.05, 2.28), (1.0, 0.1, 0.44), "pared_cuarto")
    c((0.55, BY - d - 0.02, 1.04), (0.92, 0.05, 2.04), "puerta")
    c((0.55, BY - d + 0.012, 1.5), (0.62, 0.012, 0.8), "madera")
    c((0.55, BY - d + 0.012, 0.52), (0.62, 0.012, 0.75), "madera")
    L.append(esfera((0.9, BY - d + 0.06, 1.0), 0.06, "pomo", "ninguna"))
    L.append(N((0.55, BY - d + 0.01, 0.012), (0.9, 0.02, 0.02), "n_calido", 2.5))
    L.append(luz((0.55, BY - d + 0.25, 0.08), (1.0, 0.65, 0.3), 1.2, 0.1, "ninguna"))
    # la cama (hecha con piezas: la cámara va sobre la almohada)
    x, y = CAMA
    c((x, y, 0.17), (1.04, 2.05, 0.3), "madera")
    c((x, y, 0.4), (0.98, 1.98, 0.18), "sabana")
    c((x, y + 1.0, 0.62), (1.08, 0.08, 0.95), "madera")                                  # cabecero
    c((x, y - 1.02, 0.4), (1.06, 0.06, 0.62), "madera")                                  # piecero
    c((x, y + 0.72, 0.53), (0.72, 0.42, 0.1), "sabana")                                  # almohada
    c((x, y - 0.28, 0.53), (1.03, 1.44, 0.1), "manta")
    c((x, y + 0.4, 0.545), (1.03, 0.14, 0.09), "sabana")                                 # embozo
    L.append(esfera((x, y - 0.05, 0.57), (0.5, 1.2, 0.2), "manta", "ninguna"))             # tu cuerpo bajo la manta
    for dx in (-0.1, 0.1):
        L.append(esfera((x + dx, y - 0.72, 0.6), (0.15, 0.2, 0.24), "manta", "ninguna"))   # los pies
    # mesita con despertador
    L.append(modelo(FK + "sidetabledrawers", (x + 0.95, y + 0.75, 0), alto=0.55, anim="ninguna"))
    c((x + 0.95, y + 0.72, 0.6), (0.2, 0.08, 0.09), "negro")
    L.append(texto3d("3:07", (x + 0.95, y + 0.677, 0.6), 0.055, "n_rojo", (90, 0, 0), 4.0, anim="ninguna"))
    L.append(luz((x + 0.95, y + 0.55, 0.62), (1.0, 0.1, 0.05), 0.25, 0.05, "ninguna"))
    # escritorio con pantalla, silla, estantería, alfombra, planta y pósteres
    L.append(modelo(FK + "desk", (-1.5, BY + 1.3, 0), alto=0.75, rumbo=90, anim="ninguna"))
    L.append(modelo(FK + "computerscreen", (-1.6, BY + 1.3, 0.75), alto=0.42, rumbo=90, anim="ninguna"))
    L.append(N((-1.42, BY + 1.02, 0.77), (0.02, 0.02, 0.012), "n_verde", 4.0))
    L.append(modelo(FK + "chairdesk", (-0.95, BY + 1.2, 0), alto=0.95, rumbo=-70, anim="ninguna"))
    L.append(modelo(FK + "bookcaseopen", (1.62, BY - 1.5, 0), alto=1.9, rumbo=-90, anim="ninguna"))
    L.append(modelo(FK + "rugrectangle", (-0.5, BY - 0.4, 0.005), largo=2.0, rumbo=90, anim="ninguna"))
    L.append(modelo(FK + "pottedplant", (1.6, BY - 0.5, 0), alto=1.0, anim="ninguna"))
    for (yy, zz, ww, hh, col) in ((-0.9, 1.65, 0.5, 0.7, "n_magenta"), (0.2, 1.55, 0.6, 0.45, "n_cian")):
        c((w - 0.005, BY + yy, zz), (0.02, ww, hh), "negro")
        L.append(N((w - 0.018, BY + yy, zz), (0.006, ww * 0.6, hh * 0.08), col, 0.5))
    return L


def _tu():
    """Tú, visto desde el robot: en la cama, con la manta hasta la nariz y los ojos como platos."""
    x, y, z = TU_CABEZA
    p = [esfera((x, y, z), (0.2, 0.22, 0.23), "piel", "ninguna"),
         esfera((x, y + 0.03, z + 0.035), (0.215, 0.22, 0.21), "pelo", "ninguna"),
         cubo((x, y - 0.13, z - 0.04), (0.5, 0.12, 0.12), "manta", "ninguna", (-25, 0, 0))]
    for s in (-1, 1):
        p += [esfera((x + s * 0.045, y - 0.092, z + 0.035), 0.05, "blanco", "ninguna", brillo=0.25),
              esfera((x + s * 0.045, y - 0.114, z + 0.035), 0.022, "negro", "ninguna"),
              esfera((x + s * 0.17, y - 0.17, z - 0.0), (0.085, 0.07, 0.07), "piel", "ninguna")]   # manos agarrando la manta
    return aparcar(grupo("tu", p, TU_CABEZA))


def _ojo_robot(base, yaw):
    """Dónde quedan los ojos de un robot de pie en `base` girado `yaw`."""
    a = math.radians(yaw)
    return (base[0] + 0.16 * math.sin(a), base[1] - 0.16 * math.cos(a), 1.7)


YAW_ESQUINA = _yaw_hacia(ESQUINA, CAM_CAMA)
YAW_PIE = _yaw_hacia(PIE_CAMA, CAM_CAMA)
_ojo = _ojo_robot(ESQUINA, YAW_ESQUINA)
_d = _un(tuple(_ojo[i] - TU_CABEZA[i] for i in range(3)))
CAM_ROBOT = tuple(TU_CABEZA[i] + _d[i] * 1.9 for i in range(3))        # su cámara, con el zoom puesto


def _hud_cuarto():
    """Lo que ve quien maneja el robot a distancia: tu cara en la cama, con marco de puntería."""
    h = Hud(CAM_ROBOT, TU_CABEZA, 0.8)
    rojo, bl = "n_rojo", "n_blanco"
    p = h.marco(0, 0.0, 0.56, 1.0, bl, 0.005, 2.0, esquinas=0.07)
    p += h.marco(0, 0, 0.14, 0.14, rojo, 0.004, 4.0)
    p += [h.texto("REC", -0.17, 0.44, 0.035, rojo, 4.0), h.texto("CAM 01", 0.19, 0.44, 0.028, bl, 2.0),
          cilindro(h.en(-0.235, 0.442), 0.013, 0.002, rojo, "ninguna", h.rot, brillo=5.0),
          luz(h.en(0.15, 0.25, 0.75), (0.75, 0.8, 1.0), 2.2, 0.2, "ninguna"),
          h.texto("HUMANO", 0.0, 0.105, 0.024, rojo, 4.0),
          h.texto("CONTROL REMOTO", 0, -0.2, 0.05, rojo, 4.0),
          h.texto("OPERADOR CONECTADO", 0, -0.262, 0.026, bl, 2.0),
          h.barra(0, -0.232, 0.48, 0.003, rojo, 3.0)]
    return aparcar(grupo("hud", p, CAM_ROBOT))


# =============================================================================
# SONIDOS propios (sintetizados). Se registran en sonido.py al cargar la estructura.
# =============================================================================
FREC = 44100


def _norma(m, pico=1.0):
    mx = max((abs(v) for v in m), default=0.0) or 1.0
    return [v * pico / mx for v in m]


def _s_metal(r):
    """Golpe metálico: chapa contra el suelo (parciales desafinados + golpe grave)."""
    n = int(0.7 * FREC)
    parc = [(r.uniform(280, 340), 9), (r.uniform(500, 560), 11), (847, 14), (1290, 18), (2120, 24), (3350, 30)]
    out, fase = [], 0.0
    for i in range(n):
        t = i / FREC
        fase += 2 * math.pi * (60 + 90 * math.exp(-t * 30)) / FREC
        v = sum(math.sin(2 * math.pi * f * t) * math.exp(-t * d) for f, d in parc) * 0.22
        out.append(v + 0.9 * math.sin(fase) * math.exp(-t * 16) + r.uniform(-1, 1) * math.exp(-t * 90) * 0.6)
    return _norma(out)


def _s_servo(r):
    """Motor eléctrico: zumbido que sube y baja."""
    n = int(0.42 * FREC)
    out, fase = [], 0.0
    for i in range(n):
        x = i / n
        f = 170 + 420 * math.sin(math.pi * x) ** 0.7
        fase += 2 * math.pi * f / FREC
        v = (2 * ((fase / (2 * math.pi)) % 1) - 1) * 0.5 + 0.4 * math.sin(fase * 3.01)
        out.append(v * math.sin(math.pi * x) ** 0.5 * (0.8 + 0.2 * math.sin(2 * math.pi * 38 * x)))
    y, sal = 0.0, []
    for v in out:
        y += 0.25 * (v - y)
        sal.append(y)
    return _norma(sal)


def _s_clic(r):
    n = int(0.07 * FREC)
    return _norma([r.uniform(-1, 1) * math.exp(-i / FREC * 700) + 0.7 * math.sin(2 * math.pi * 2300 * i / FREC)
                   * math.exp(-i / FREC * 120) for i in range(n)])


def _s_chispa(r):
    n = int(0.3 * FREC)
    out, prev = [], 0.0
    for i in range(n):
        x = i / n
        ruido = r.uniform(-1, 1)
        alto = ruido - prev
        prev = ruido
        puerta = 1.0 if math.sin(2 * math.pi * (60 + 500 * x) * x) > 0.2 else 0.15
        out.append(alto * puerta * math.exp(-x * 5))
    return _norma(out)


def _s_laser(r):
    """Barrido del láser: tono que baja con un aire de escáner."""
    n = int(1.1 * FREC)
    out, fase, y = [], 0.0, 0.0
    for i in range(n):
        x = i / n
        fase += 2 * math.pi * (1900 - 1300 * x + 60 * math.sin(2 * math.pi * 14 * x)) / FREC
        y += 0.3 * (r.uniform(-1, 1) - y)
        out.append((0.6 * math.sin(fase) + 0.25 * math.sin(fase * 0.5) + 0.5 * y) * math.sin(math.pi * x) ** 0.6)
    return _norma(out)


def _s_bonk(r):
    """Cabezazo contra una puerta hueca, con un «boing» de dibujos."""
    n = int(0.6 * FREC)
    out, f1, f2 = [], 0.0, 0.0
    for i in range(n):
        t = i / FREC
        f1 += 2 * math.pi * (120 + 70 * math.exp(-t * 25)) / FREC
        f2 += 2 * math.pi * (390 + 60 * math.sin(2 * math.pi * 9 * t) * math.exp(-t * 4)) / FREC
        out.append(math.sin(f1) * math.exp(-t * 11) + 0.45 * math.sin(f2) * math.exp(-t * 7)
                   + r.uniform(-1, 1) * math.exp(-t * 200) * 0.5)
    return _norma(out)


def _s_encendido(r):
    n = int(0.75 * FREC)
    out, fase = [], 0.0
    for i in range(n):
        x = i / n
        fase += 2 * math.pi * (110 * 2 ** (3 * min(1.0, x / 0.7))) / FREC
        campana = math.sin(2 * math.pi * 1320 * (x - 0.7) * 0.75) * math.exp(-(x - 0.7) * 14) if x > 0.7 else 0.0
        out.append((math.sin(fase) + 0.3 * math.sin(2 * fase)) * min(1, x * 8) * (1 - x) ** 0.3 * 0.7 + campana)
    return _norma(out)


def _s_apagado(r):
    n = int(0.6 * FREC)
    out, fase = [], 0.0
    for i in range(n):
        x = i / n
        fase += 2 * math.pi * (620 * 2 ** (-3 * x)) / FREC
        out.append((math.sin(fase) + 0.4 * math.sin(2 * fase)) * (1 - x))
    return _norma(out)


def _s_pisada(r):
    n = int(0.16 * FREC)
    out, fase = [], 0.0
    for i in range(n):
        t = i / FREC
        fase += 2 * math.pi * (70 + 60 * math.exp(-t * 40)) / FREC
        out.append(math.sin(fase) * math.exp(-t * 30) + 0.25 * math.sin(2 * math.pi * 1700 * t) * math.exp(-t * 90)
                   + r.uniform(-1, 1) * math.exp(-t * 300) * 0.3)
    return _norma(out)


def _s_blip(r):
    n = int(0.12 * FREC)
    return _norma([math.sin(2 * math.pi * (1250 if i < n // 2 else 1660) * i / FREC) * math.sin(math.pi * i / n) ** 0.5
                   for i in range(n)])


def _s_zumbido_lab(r):
    """Fondo: zumbido eléctrico del laboratorio (en bucle, muy bajo)."""
    n = int(8.0 * FREC)
    out, y = [], 0.0
    for i in range(n):
        t = i / FREC
        y += 0.015 * (r.uniform(-1, 1) - y)
        v = 0.5 * math.sin(2 * math.pi * 60 * t) + 0.22 * math.sin(2 * math.pi * 120 * t + 0.5 * math.sin(t * 0.8))
        out.append((v * (0.7 + 0.3 * math.sin(2 * math.pi * t / 8.0)) + 2.2 * y + 0.03 * math.sin(2 * math.pi * 3520 * t)) * 0.6)
    return out


# tipo: (generador, volumen, largo máximo de una grabación real, tipo y ganancia para Real SFX)
SONIDOS_PROPIOS = {
    "metal": (_s_metal, 0.6, 1.5, ("hit", 1.1)),
    "servo": (_s_servo, 0.26, 1.0, ("whoosh", 0.5)),
    "clic": (_s_clic, 0.4, 0.3, ("ui", 0.8)),
    "chispa": (_s_chispa, 0.4, 0.8, ("glitch", 0.8)),
    "laser": (_s_laser, 0.34, 1.6, ("whoosh", 0.8)),
    "bonk": (_s_bonk, 0.8, 1.0, ("thump", 1.2)),
    "encendido": (_s_encendido, 0.36, 1.2, ("success", 0.8)),
    "apagado": (_s_apagado, 0.36, 1.0, ("error", 0.8)),
    "pisada": (_s_pisada, 0.42, 0.4, ("thump", 0.6)),
    "blip": (_s_blip, 0.26, 0.3, ("ui", 0.7)),
    "zumbido_lab": (_s_zumbido_lab, 0.1, 30.0, ("ambience", 0.5)),
}


def _registrar_sonidos():
    son_ = sys.modules.get("sonido")
    if son_ is None or not hasattr(son_, "GENERADORES"):
        return                                   # dentro de Blender no se genera audio
    for tipo, (gen, vol, largo, _) in SONIDOS_PROPIOS.items():
        son_.GENERADORES.setdefault(tipo, gen)
        son_.VOLUMEN.setdefault(tipo, vol)
        son_.REAL_GANANCIA.setdefault(tipo, 0.6)
        son_.LARGO_MAX.setdefault(tipo, largo)
    real = getattr(sys.modules.get("__main__"), "TIPOS_REAL_SFX", None)
    if isinstance(real, dict):
        for tipo, (_, _, _, cue) in SONIDOS_PROPIOS.items():
            real.setdefault(tipo, cue)


_registrar_sonidos()


# =============================================================================
# Tres ajustes que el sistema no trae; se hacen desde aquí y solo afectan a este video:
#   1) "tomas": varios planos (cortes) dentro de una misma escena.
#   2) escenas en silencio: su texto es solo puntos suspensivos y duran lo que diga SILENCIOS.
#   3) el look de neón (resplandor, suelo que refleja, niebla violeta, sin sol).
# =============================================================================
def _con_tomas():
    g = sys.modules.get("guion")
    if g is None or getattr(g.planificar, "_con_tomas", False):
        return
    original = g.planificar

    def planificar(est, lt, idioma):
        plan = original(est, lt, idioma)
        if not all("tomas" in e for e in est.ESCENAS):
            return plan
        fps = getattr(sys.modules.get("__main__"), "FPS", 30)
        fps = fps if isinstance(fps, (int, float)) else 30
        claves = []
        for esc, seg in zip(est.ESCENAS, lt["escenas"]):
            T, D, tomas = seg["inicio"], seg["duracion"], esc["tomas"]
            for k, toma in enumerate(tomas):
                t0, a = toma[0], toma[1]
                b = toma[2] if len(toma) > 2 and toma[2] else a
                tramo = toma[3] if len(toma) > 3 else "suave"
                t1 = tomas[k + 1][0] if k + 1 < len(tomas) else 1.0
                claves.append({"t": T + D * t0, "pose": a, "tramo": tramo})
                claves.append({"t": T + D * t1 - 1.0 / fps, "pose": b, "tramo": "lineal"})
                if k and esc.get("zas"):                 # un «zas» en cada corte interno (montajes rápidos)
                    plan["sonidos"].append({"tipo": "paso", "t": T + D * t0})
        plan["camara"] = claves
        # saltos: un solo cambio por grupo e imagen, justo entre la imagen anterior y la de t
        juntos, resto = {}, []
        for a in plan["acciones"]:
            if not a.get("salto"):
                resto.append(a)
                continue
            f = round(a["t0"] * fps)
            b = juntos.get((a["id"], f))
            if b is None:
                juntos[(a["id"], f)] = dict(a, t0=(f - 1) / fps, t1=f / fps, mover=list(a.get("mover", (0, 0, 0))),
                                            girar=list(a.get("girar", (0, 0, 0))))
            else:
                for c in ("mover", "girar"):
                    for i, v in enumerate(a.get(c, (0, 0, 0))):
                        b[c][i] += v
        plan["acciones"] = resto + list(juntos.values())
        plan["sonidos"].sort(key=lambda s: s["t"])
        return plan

    planificar._con_tomas = True
    g.planificar = planificar


SILENCIOS = {"…": 2.2, "……": 1.5}          # segundos (el sistema añade ~0,5 s de respiro)


def _escenas_en_silencio():
    v = sys.modules.get("voz")
    if v is None or getattr(v.generar, "_con_silencios", False):
        return
    original = v.generar

    def generar(texto, idioma, carpeta):
        if texto.strip() in SILENCIOS:
            return None, SILENCIOS[texto.strip()], []
        return original(texto, idioma, carpeta)

    generar._con_silencios = True
    v.generar = generar


ACABADOS = {      # color: (rugosidad, metal)
    "suelo_lab": (0.17, 0.0), "r_casco": (0.3, 0.0), "r_panel": (0.35, 0.0), "r_visor": (0.05, 0.0),
    "r_oscuro": (0.4, 0.6), "r_gris": (0.4, 0.5), "r_hueso": (0.35, 0.25), "metal_lab": (0.45, 0.6),
    "rack": (0.4, 0.3), "panel_lab": (0.5, 0.3), "pista": (0.5, 0.0), "pomo": (0.25, 1.0),
    "suelo_cuarto": (0.4, 0.0),
}
NIEBLA = {"inicio": 3.0, "distancia": 34.0, "color": (0.02, 0.015, 0.05), "fuerza": 0.62}   # en metros reales


def _look():
    try:
        import bpy
        from bpy.app.handlers import persistent
    except ImportError:
        return                                   # fuera de Blender (pipeline.py): nada que hacer
    hecho = []

    @persistent
    def look_neon(escena, *_):
        if hecho or not escena.view_layers[0].use_pass_mist:
            return                               # el estilo base aún no se ha aplicado
        hecho.append(1)
        fondo = escena.world.node_tree.nodes["Background"]
        fondo.inputs["Color"].default_value = (0.004, 0.005, 0.012, 1)
        fondo.inputs["Strength"].default_value = 1.0
        sol = bpy.data.objects.get("sol")
        if sol:
            sol.data.energy = 0.0                # interior: solo las luces de la escena
        escena.world.mist_settings.start = NIEBLA["inicio"] * S
        escena.world.mist_settings.depth = NIEBLA["distancia"] * S
        arbol = getattr(escena, "compositing_node_group", None)
        if arbol:
            try:
                for n in arbol.nodes:
                    if n.bl_idname == "ShaderNodeMix":
                        for e in n.inputs:
                            if e.name == "B" and e.type == "RGBA" and not e.is_linked:
                                e.default_value = (*NIEBLA["color"], 1)
                    if n.bl_idname == "ShaderNodeMath" and n.operation == "MULTIPLY" and n.inputs[0].is_linked \
                            and n.inputs[0].links[0].from_socket.name == "Mist":
                        n.inputs[1].default_value = NIEBLA["fuerza"]
                salida = next(n for n in arbol.nodes if n.bl_idname == "NodeGroupOutput")
                origen = salida.inputs[0].links[0].from_socket
                res = arbol.nodes.new("CompositorNodeGlare")            # resplandor de los neones
                res.inputs["Type"].default_value = "Bloom"
                res.inputs["Threshold"].default_value = 1.25
                res.inputs["Strength"].default_value = 0.55
                res.inputs["Size"].default_value = 0.45
                arbol.links.new(origen, res.inputs["Image"])
                arbol.links.new(res.outputs["Image"], salida.inputs[0])
            except Exception as e:               # si cambia la API, se queda sin resplandor
                print("[creador] look de neón sin resplandor:", e)
        for m in bpy.data.materials:
            if not m.node_tree or m.name.startswith("luz_"):
                continue
            b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if not b:
                continue
            rug, metal = ACABADOS.get(m.name.split("@")[0].split(".")[0], (0.65, 0.0))
            b.inputs["Roughness"].default_value = rug
            b.inputs["Metallic"].default_value = metal
            for nombre in ("Specular IOR Level", "Specular"):
                if nombre in b.inputs:
                    b.inputs[nombre].default_value = 0.5
        for o in escena.objects:                 # los neones se ven y se reflejan, pero no «salpican» ruido
            if o.type == "MESH" and o.name.startswith("pieza_") and any(m and "@" in m.name for m in o.data.materials):
                o.visible_diffuse = False
        try:
            escena.cycles.sample_clamp_indirect = 4.0
            escena.cycles.glossy_bounces = 3
        except (AttributeError, TypeError):
            pass
        print("[creador] Look de neón aplicado")

    lista = bpy.app.handlers.frame_change_pre
    for h in [h for h in lista if getattr(h, "__name__", "") == "look_neon"]:
        lista.remove(h)
    lista.append(look_neon)


_con_tomas()
_escenas_en_silencio()
_look()


# =============================================================================
# ESCENAS
# =============================================================================
rob = Rig("rob")                                   # tu robot
esq = Rig("esq", "esqueleto")                      # el esqueleto del principio
cam = Rig("cam", paleta="campeon")                 # el campeón de la media maratón

C1 = ("ojos", "tapa")
C2 = ("ojos", "giro")
C3 = ("ojos", "giro", "suela")
C4 = ("ojos", "giro", "suela", "lidar")
PUNTA = -0.17                                      # la punta del pie, por delante del tobillo
HOMBRO_Z = 1.42                                    # altura a la que empuja el dedo


def rigido(base, **kw):
    """De pie y tieso, en el sitio de `base`."""
    return P(x=base["x"], y=base["y"], yaw=base["yaw"], capas=base["capas"], giro=base["giro"], **kw)


def _ojos_ko(rig, t):
    return rig.capa(t, pon=["ojos_ko"], quita=["ojos", "ojos_rojo", "ojos_verde"])


def _ojos_ok(rig, t):
    return rig.capa(t, pon=["ojos"], quita=["ojos_ko", "ojos_rojo", "ojos_verde"])


ESCENAS = []


def escena(texto, tomas, acciones=(), **k):
    e = {"es": texto, "tomas": tomas, "camara": tomas[0][1], "corte": True, "acciones": list(acciones), **k}
    if "piezas" in e:
        E(e["piezas"])
    ESCENAS.append(e)
    return e


# 0 ─ Gancho: el campeón cruza la meta de la media maratón ───────────────────────────────
_a = cam.pon(P(x=0.3, y=TY + 10.2, capas=C1)) + cam.camina(0.0, 1.0, 14, zancada=30, correr=True, parar=False)
escena("Ya hay un robot que corre media maratón más rápido que cualquier persona.",
       [(0.0, mira((1.15, TY - 3.4, 0.4), (0.2, TY + 4, 2.0)), mira((0.95, TY - 3.1, 0.45), (0.25, TY + 3, 1.7)), "lineal")],
       _a, sonidos=son("pisada", *[0.035 + k / 14 for k in range(14)]) + son("subida", 0.0))

# 1 ─ Pero el tuyo... ───────────────────────────────────────────────────────────────────
_a = cam.esconde() + rob.pon(P(capas=C1))
_a += rob.va(0.12, 0.3, P(rob.pose, cab_yaw=22, cabeza=4)) + rob.va(0.36, 0.55, P(rob.pose, cab_yaw=-18))
_a += rob.va(0.6, 0.74, P(rob.pose, cab_yaw=0, cabeza=0)) + rob.va(0.8, 0.96, P(rob.pose, brazo=-8, codo=30, tronco=-3))
escena("Pero el primero que construyas tú va a hacer esto.",
       [(0.0, mira((0.9, -3.0, 1.0), (0, 0, 1.35)), mira((0.55, -2.3, 0.9), (0, 0, 1.35)))],
       _a, sonidos=son("servo", 0.12, 0.36, 0.8))

# 2 ─ (silencio) Da un paso y cae de cara contra la cámara, a cámara lenta ───────────────
_a = rob.va(0.0, 0.05, P(rob.pose, brazo=0, codo=10, tronco=0)) + rob.camina(0.05, 0.27, 1, parar=False)
_r = rigido(rob.pose, brazo=-25, codo=15)
_a += rob.cae(0.27, 0.74, _r, 90, PUNTA, n=9, cabeza=-32, brazo=60)
_a += rob.va(0.74, 0.8, P(tumbar(_r, 85, PUNTA), cabeza=-32, brazo_i=35, brazo_d=35), "frena")
_a += rob.va(0.8, 0.86, P(tumbar(_r, 90, PUNTA), cabeza=-32, brazo_i=35, brazo_d=35), "acelera")
_a += _ojos_ko(rob, 0.8)
escena("…",
       [(0.0, mira((0.3, -2.95, 0.16), (0, -0.9, 0.9)), mira((0.22, -2.95, 0.14), (0, -2.0, 0.3)), "suave")],
       _a, avisos=[{"es": "¡PLAF!", "en": "SPLAT!", "t": (0.74, 1.0), "sonido": "metal"}],
       sonidos=son("pisada", 0.14, 0.26) + son("servo", 0.3) + son("crash", 0.74) + son("metal", 0.82) + son("apagado", 0.8))

# 3 ─ Sin músculos: el esqueleto se arma, se enciende... y se desploma ───────────────────
_a = rob.esconde() + esq.pon(P(sep=1.0))
_a += esq.va(0.03, 0.12, P(esq.pose, sep_c=0), "frena") + esq.va(0.16, 0.25, P(esq.pose, sep_b=0), "frena")
_a += esq.va(0.28, 0.37, P(esq.pose, sep_p=0), "frena") + esq.capa(0.44, pon=["ojos"])
_a += esq.va(0.52, 0.57, P(esq.pose, cabeza=-10, brazo=-8)) + esq.va(0.57, 0.63, P(esq.pose, cabeza=0, brazo=0))
SENTADO = dict(ly=0.42, alt=0.115, muslo=120, rod=59, tronco=18, cabeza=25, brazo=30, codo=20)
TRAPO = dict(ly=0.5, alt=0.115, muslo=92, rod=4, pie=-55, tronco=62, cabeza=38, brazo=55, codo=6)
_a += esq.sigue(0.66, 0.9, [P(esq.pose, alt=0.81, muslo=35, rod=70, tronco=14, cabeza=20, brazo=6),
                            P(esq.pose, alt=0.34, ly=0.06, muslo=75, rod=150, tronco=32, cabeza=30, brazo=14),
                            P(esq.pose, **SENTADO), P(esq.pose, **TRAPO)])
_a += esq.va(0.9, 0.95, P(esq.pose, tronco=56, cabeza=30), "frena") + esq.va(0.95, 1.0, P(esq.pose, tronco=62, cabeza=38))
_a += _ojos_ko(esq, 0.9)
escena("Le montas un esqueleto de metal, con brazos y piernas, y lo enciendes. Pero en vez de levantarse, se desploma como un muñeco de trapo.",
       [(0.0, mira((1.1, -2.75, 1.2), (0, 0, 1.3)), mira((0.9, -2.45, 1.1), (0, 0, 1.3))),
        (0.64, mira((2.3, -1.5, 0.55), (0, 0.05, 0.85)), mira((2.0, -1.3, 0.45), (0, 0.05, 0.6)))],
       _a, avisos=[{"es": "¡SE DESPLOMA!", "en": "IT COLLAPSES!", "t": (0.72, 0.99), "sonido": "apagado"}],
       sonidos=son("clic", 0.03, 0.16, 0.28) + son("metal", 0.12, 0.25, 0.37) + son("encendido", 0.44)
       + son("servo", 0.52) + son("metal", 0.8, 0.9) + son("crash", 0.86))

# 4 ─ Arreglo: un motor en cada articulación. Ahora sí, de pie ───────────────────────────
_a = esq.capa(0.1, pon=["mot1"]) + esq.capa(0.17, pon=["mot2"]) + esq.capa(0.24, pon=["mot3"]) + esq.capa(0.31, pon=["mot4"])
_rodilla = esq.punto("pi", (0, -0.03, 0.05))
_a += _ojos_ok(esq, 0.36) + esq.va(0.36, 0.48, P(esq.pose, tronco=30, cabeza=5, brazo=35))
_a += esq.sigue(0.5, 0.74, [P(esq.pose, **SENTADO), P(esq.pose, alt=0.34, ly=0.2, muslo=75, rod=150, tronco=32, cabeza=0, brazo=14, pie=0),
                            P(esq.pose, alt=0.75, ly=0.2, muslo=40, rod=80, tronco=14, cabeza=-5, brazo=5),
                            P(esq.pose, alt=ALT, ly=0.2, muslo=0, rod=0, tronco=0, cabeza=-4, brazo=0, codo=10)], "lineal")
_a += esq.esconde(0.75) + rob.pon(P(ly=0.2, capas=C1, cabeza=-4), 0.75) + g_en("flash", (0, -0.8, 1.6), 0.75) + g_en("flash", None, 0.8)
_a += rob.va(0.79, 0.92, P(rob.pose, brazo=-14, codo=38, tronco=-4, cabeza=-10))
escena("Es que le faltan músculos. Le pones un motor en cada articulación, y ahora sí se pone de pie.",
       [(0.0, mira((1.9, -1.25, 0.7), (0, 0.05, 0.62)), mira((1.7, -1.1, 0.62), (0, 0.05, 0.62))),
        (0.5, mira((0.55, -1.95, 0.25), (0, 0.15, 1.3)), mira((0.4, -1.7, 0.22), (0, 0.15, 1.35)))],
       _a, etiquetas=[et("ACTUADORES", _rodilla, (0.14, 0.5), 0.07, 0.8)],
       sonidos=son("clic", 0.1, 0.17, 0.24, 0.31) + son("servo", 0.36, 0.52, 0.64) + son("chispa", 0.75) + son("encendido", 0.77))

# 5 ─ Un toquecito... y de cara al suelo ─────────────────────────────────────────────────
_a = rob.pon(P(capas=C1)) + g_en("dedo", (0, 2.3, HOMBRO_Z)) + g_va("dedo", (0, 0.2, HOMBRO_Z), 0.12, 0.13, "frena")
_r = rigido(rob.pose)
_a += rob.va(0.25, 0.3, tumbar(_r, 3, PUNTA), "frena") + g_va("dedo", (0, 0.95, HOMBRO_Z), 0.3, 0.12)
_a += rob.va(0.44, 0.62, P(tumbar(_r, 11, PUNTA), brazo_i=30, brazo_d=-20), "acelera")
_a += rob.cae(0.62, 0.85, P(_r, brazo_i=30, brazo_d=-20), 90, PUNTA, n=8, curva=lambda u: 0.12 + 0.88 * u * u, cabeza=-30)
_a += rob.va(0.85, 0.9, P(tumbar(_r, 86, PUNTA), cabeza=-30, brazo=30), "frena")
_a += rob.va(0.9, 0.95, P(tumbar(_r, 90, PUNTA), cabeza=-30, brazo=30), "acelera")
_a += _ojos_ko(rob, 0.85) + g_en("dedo", None, 0.6)
escena("Le das un toquecito en el hombro, y se va de cara al suelo.",
       [(0.0, mira((2.7, -0.1, 1.2), (0, 0.3, 1.25)), mira((2.5, -0.2, 1.15), (0, 0.2, 1.25))),
        (0.6, mira((0.8, -2.8, 0.13), (0, -1.0, 0.65)), mira((0.72, -2.75, 0.12), (0, -1.7, 0.3)))],
       _a, avisos=[{"es": "¡AL SUELO!", "en": "FACE-PLANT!", "t": (0.84, 1.0), "sonido": "metal"}],
       sonidos=son("clic", 0.25) + son("servo", 0.46) + son("crash", 0.85) + son("metal", 0.93))

# 6 ─ Arreglo: giroscopio en el pecho; ahora da un pasito y aguanta ──────────────────────
_a = rob.pon(P(capas=C1)) + rob.capa(0.1, pon=["giro"], quita=["tapa"])
_giro = rob.punto("tr", (0, -0.14, 0.385))
_a += rob.va(0.1, 0.48, P(rob.pose, giro=560), "lineal")
_a += g_en("dedo", (0, 1.9, HOMBRO_Z), 0.48) + g_va("dedo", (0, 0.2, HOMBRO_Z), 0.5, 0.08, "frena")
_r = rigido(rob.pose)
_a += rob.va(0.48, 0.58, P(rob.pose, giro=700), "lineal")
_a += rob.va(0.58, 0.67, P(tumbar(_r, 13, PUNTA), giro=830, brazo_i=25, brazo_d=-15), "frena")
_a += g_va("dedo", (0, 1.9, HOMBRO_Z), 0.62, 0.14)
_a += rob.va(0.67, 0.76, P(_r, ly=-0.42, alt=0.93, tronco=8, muslo_d=27, rod_d=6, muslo_i=-20, rod_i=16, pie_i=12,
                           brazo_i=22, brazo_d=-18, giro=960), "lineal")
_a += rob.va(0.76, 0.88, P(_r, ly=-0.72, giro=1130), "lineal") + rob.va(0.88, 1.0, P(_r, ly=-0.72, giro=1300, cabeza=-6), "lineal")
_a += g_en("dedo", None, 0.8)
escena("Porque no sabe que se está cayendo. Le pones un giroscopio en el pecho, que funciona como tu oído, y cuando se inclina da un pasito y aguanta.",
       [(0.0, mira((0.42, -1.2, 1.5), (0, 0, 1.52)), mira((0.3, -0.95, 1.45), (0, 0, 1.5))),
        (0.48, mira((2.7, -0.45, 1.2), (0, 0.05, 1.25)), mira((2.5, -0.6, 1.15), (0, -0.25, 1.25)))],
       _a, etiquetas=[et("GIROSCOPIO", _giro, (0.16, 0.46), 0.034, 0.16)],
       sonidos=son("clic", 0.1, 0.58) + son("servo", 0.12, 0.68) + son("pisada", 0.76, 0.88) + son("blip", 0.9))


# 7 ─ El escalón: pisa con media suela, el tobillo se dobla... al suelo ─────────────────
_a = rob.pon(P(x=X_ESC, y=1.05, capas=C2)) + rob.camina(0.03, 0.34, 2)
ANTE_ESC = P(rob.pose)                              # de pie delante de la tarima
_m, _rd = pierna_a(0.2, ALT + CADERA[2] - (ESC_H + 0.09))
_a += rob.va(0.36, 0.48, P(ANTE_ESC, muslo_i=62, rod_i=100, pie_i=10, tronco=3, brazo_d=15, brazo_i=-10))
_a += rob.va(0.5, 0.6, P(ANTE_ESC, muslo_i=_m, rod_i=_rd, tronco=4), "acelera")
_a += rob.va(0.6, 0.7, P(rob.pose, rollpie_i=30, roll=8, roll_x=0.28, brazo_i=-45, brazo_d=40, cabeza=-8), "acelera")
_a += rob.va(0.7, 0.9, P(rob.pose, roll=90, rollpie_i=0, muslo_i=12, rod_i=14, muslo_d=-8, brazo_i=-70, brazo_d=60), pasos=7,
             curva=acelera)
_a += rob.va(0.9, 0.94, P(rob.pose, roll=86), "frena") + rob.va(0.94, 0.98, P(rob.pose, roll=90), "acelera") + _ojos_ko(rob, 0.9)
escena("Ahora, un escalón. Lo pisa con media suela, se le dobla el tobillo, y otra vez al suelo.",
       [(0.0, mira((X_ESC - 1.1, -2.5, 1.0), (X_ESC, 0.3, 1.2)), mira((X_ESC - 0.9, -2.2, 0.9), (X_ESC, 0.2, 1.2))),
        (0.44, mira((ESC_X1 + 0.22, -0.8, 0.3), (ESC_X1 + 0.02, -0.13, 0.25)), mira((ESC_X1 + 0.2, -0.72, 0.28), (ESC_X1 + 0.02, -0.13, 0.24))),
        (0.72, mira((X_ESC + 1.0, -3.0, 0.6), (X_ESC + 1.0, 0, 1.2)), mira((X_ESC + 1.3, -2.8, 0.5), (X_ESC + 1.3, 0, 1.0)))],
       _a, avisos=[{"es": "¡SE TUERCE!", "en": "IT TWISTS!", "t": (0.62, 0.99), "sonido": "alerta"}],
       sonidos=son("pisada", 0.11, 0.26, 0.6) + son("servo", 0.38) + son("chispa", 0.64) + son("crash", 0.9) + son("metal", 0.9, 0.96))

# 8 ─ Arreglo: sensores de fuerza en los pies; el tobillo se ajusta y sube ──────────────
_a = rob.pon(P(ANTE_ESC, capas=C3)) + rob.va(0.04, 0.18, P(rob.pose, muslo_i=72, rod_i=28, pie_i=-68, tronco=-5,
                                                         brazo_i=-25, brazo_d=20))
_tob = rob.punto("fi")
_suela = _mas(_tob, _rx((0, -0.045, -0.095), -68))
_a += rob.va(0.5, 0.6, P(ANTE_ESC, capas=C3, muslo_i=_m, rod_i=_rd, tronco=4))
_a += rob.va(0.6, 0.66, P(rob.pose, rollpie_i=15, roll=3, roll_x=0.28, brazo_i=-30, brazo_d=25), "frena")
_a += rob.va(0.66, 0.74, P(rob.pose, rollpie_i=0, roll=0, brazo_i=-10, brazo_d=10))
SOBRE_ESC = P(ANTE_ESC, capas=C3, y=ANTE_ESC["y"] - 0.2, alt=ALT + ESC_H)
_a += rob.va(0.74, 0.86, P(SOBRE_ESC, muslo_d=-25, rod_d=50, pie_d=25, tronco=6))
_a += rob.va(0.86, 0.93, P(SOBRE_ESC)) + rob.va(0.93, 1.0, P(SOBRE_ESC, brazo=165, codo=12, cabeza=-8))
escena("Así que le pones sensores en los pies. Ahora nota dónde carga el peso, y el tobillo se ajusta solo.",
       [(0.0, mira((_suela[0] + 0.32, _suela[1] - 0.8, _suela[2] - 0.14), (_suela[0], _suela[1], _suela[2] + 0.16)),
         mira((_suela[0] + 0.26, _suela[1] - 0.7, _suela[2] - 0.12), (_suela[0], _suela[1], _suela[2] + 0.16))),
        (0.5, mira((X_ESC + 1.3, -2.0, 0.6), (X_ESC, -0.15, 0.8)), mira((X_ESC + 1.15, -2.2, 0.75), (X_ESC, -0.2, 1.2)))],
       _a, etiquetas=[et("SENSORES DE FUERZA", _suela, (0.2, 0.5), 0.03, 0.2)],
       sonidos=son("servo", 0.05, 0.52, 0.76) + son("blip", 0.2, 0.68) + son("pisada", 0.6, 0.86) + son("encendido", 0.93))

# 9 ─ Ciego: va a la cocina en línea recta... y se estampa contra la puerta ─────────────
_a = rob.pon(P(x=X_PUERTA, y=1.2, capas=C3)) + rob.camina(0.02, 0.6, 4, zancada=20, parar=False)
_r = rigido(rob.pose)
_a += rob.va(0.6, 0.66, P(tumbar(_r, -9, 0.09), cabeza=-20, brazo=35, codo=40), "frena")
_a += rob.va(0.66, 0.76, P(_r, ly=0.16, muslo_d=-16, rod_d=10, muslo_i=10, tronco=-6, cabeza=-10, brazo=15))
_a += rob.va(0.76, 0.86, P(_r, ly=0.34, tronco=4, cabeza=6)) + rob.va(0.86, 0.96, P(_r, ly=0.34, tronco=-2, cabeza=-3))
_a += _ojos_ko(rob, 0.6)
_t = 0.6
for _g in (-2.5, 4.5, -3.5, 2.5, -1.5, 0.5):
    _a.append(acc("puerta", _t, girar=(0, 0, _g), durf=0.022, suave="lineal"))
    _t += 0.022
_cab = rob.punto("cb", (0, 0, 0.36))
_a += g_en("mareo", _cab, 0.78) + [acc("mareo", 0.79, girar=(0, 0, 300), durf=0.21, suave="lineal")]
escena("Le dices que vaya a la cocina. Camina muy decidido, y se estampa contra la puerta.",
       [(0.0, mira((X_PUERTA + 1.75, 2.9, 1.6), (X_PUERTA + 0.2, -0.4, 1.75)), mira((X_PUERTA + 1.25, 1.35, 1.5), (X_PUERTA - 0.05, -0.8, 1.8)))],
       _a, avisos=[{"es": "¡BONK!", "en": "BONK!", "t": (0.61, 0.97), "sonido": "bonk"}],
       sonidos=son("pisada", 0.09, 0.24, 0.39, 0.54) + son("metal", 0.6))

# 10 ─ Está ciego ───────────────────────────────────────────────────────────────────────
_a = [acc("mareo", 0.0, girar=(0, 0, 420), durf=1.0, suave="lineal")]
_a += rob.va(0.08, 0.45, P(rob.pose, cab_yaw=16, cabeza=6)) + rob.va(0.5, 0.92, P(rob.pose, cab_yaw=-14, cabeza=-2))
escena("Claro, está ciego.",
       [(0.0, mira((X_PUERTA + 1.2, -0.84, 1.62), (_cab[0], _cab[1], 1.7)), mira((X_PUERTA + 1.05, -0.8, 1.62), (_cab[0], _cab[1], 1.7)))],
       _a, sonidos=son("servo", 0.1, 0.5))

# 11 ─ Arreglo: cámaras y LiDAR; ve la casa en 3D (nube de puntos) ──────────────────────
_a = g_en("mareo", None) + rob.pon(P(x=X_PUERTA, y=0.7, capas=C3 + ("ojos_ko",))) + rob.capa(0.08, pon=["lidar", "ojos"], quita=["ojos_ko"])
_puck = rob.punto("cb", (0, 0.01, 0.262))
_a += g_en("abanico", _puck, 0.12) + [acc("abanico", 0.13, girar=(0, 0, -840), durf=0.25, suave="lineal")] + g_en("abanico", None, 0.385)
_nube, _a0, _a1 = _nube()
_a += traer("barrido", t=T_NUBE) + [salto("barrido", T_NUBE, girar=(0, 0, _a0)),
                                  acc("barrido", NUBE_T[0], girar=(0, 0, _a1 - _a0), durf=NUBE_T[1] - NUBE_T[0], suave="lineal")]
_a += llevar("barrido", t=NUBE_T[1] + 0.015)
_marco = [cubo((LX + sx * 0.53, -0.92, 1.06), (0.03, 0.02, 2.14), "n_amarillo", "aparecer", brillo=5.0, t=0.86, mudo=True)
          for sx in (-1, 1)]
_marco += [cubo((LX, -0.92, 2.13), (1.09, 0.02, 0.03), "n_amarillo", "aparecer", brillo=5.0, t=0.86, mudo=True),
           texto3d("PUERTA", (LX, -0.9, 2.34), 0.17, "n_amarillo", (90, 0, 180), 4.0, t=0.88, mudo=True)]
escena("Le pones cámaras y un láser que mide distancias, y ahora ve toda la casa en 3D.",
       [(0.0, mira((X_PUERTA - 0.5, -0.6, 1.62), (X_PUERTA, 0.7, 1.78)), mira((X_PUERTA - 0.42, -0.45, 1.64), (X_PUERTA, 0.7, 1.78))),
        (T_NUBE, mira(CAM_NUBE, MIRA_NUBE), mira((LX, CAM_NUBE[1] - 0.45, 1.6), MIRA_NUBE), "lineal")],
       _a, piezas=_nube + _marco, etiquetas=[et("LiDAR + CÁMARAS", _puck, (0.1, 0.39), 0.04, 0.17)],
       sonidos=son("clic", 0.08) + son("servo", 0.13) + son("laser", NUBE_T[0], NUBE_T[0] + 0.17) + son("blip", 0.86, 0.9))

# 12 ─ ¿Y correr? Se le enredan las piernas y sale rodando ──────────────────────────────
_a = rob.pon(P(x=0, y=3.1, capas=C4)) + rob.camina(0.02, 0.36, 3, zancada=30, correr=True, parar=False)
_b = rob.pose
_a += rob.va(0.36, 0.46, P(_b, y=_b["y"] - 0.4, alt=0.8, tronco=44, muslo_i=55, muslo_d=40, rod_i=30, rod_d=95,
                         brazo_i=120, brazo_d=100, codo=20, cabeza=-10), "lineal")
BOLA = dict(alt=0.3, tronco=50, muslo=120, rod=140, cabeza=45, brazo=70, codo=100, pie=0)     # hecho un ovillo
_y0 = rob.pose["y"] - 0.2
_a += rob.sigue(0.46, 0.88, [tumbar(P(_b, y=_y0 - 0.42 * k, **BOLA), 51.43 * k, -0.25, 0.47) for k in range(1, 8)])
_r = rigido(P(_b, y=_y0 - 0.42 * 7 - 0.25))
_a += rob.va(0.88, 0.96, P(tumbar(_r, 450, PUNTA), cabeza=-30, brazo=40), "lineal") + _ojos_ko(rob, 0.88)
escena("¿Y si lo pones a correr? Se le enredan las piernas y sale rodando.",
       [(0.0, mira((2.7, 1.9, 0.35), (0, 3.0, 1.2)), mira((2.0, -5.7, 0.24), (0, -3.95, 0.55)), "lineal")],
       _a, avisos=[{"es": "¡SE ENREDA!", "en": "TANGLED!", "t": (0.4, 0.9), "sonido": "alerta"}],
       sonidos=son("pisada", 0.07, 0.19, 0.31) + son("metal", 0.5, 0.62, 0.74, 0.86) + son("crash", 0.92))


# 13 ─ Arreglo: lo entrenas en un simulador; miles de robots virtuales cayéndose ────────
def _sim_acciones():
    r = random.Random(5)
    A = []
    caidas = [((88, 0, 0), 0.1), ((-88, 0, 0), 0.1), ((0, 88, 0), 0.19), ((0, -88, 0), 0.19)]
    for j in range(SIM_FILAS):
        for i in range(SIM_COLS):
            gid = f"simA_{i}_{j}"
            for ola, (t_cae, t_sube, prob) in enumerate(((0.05, 0.25, 1.0), (0.42, 0.6, 0.6))):
                eje, sube = r.choice(caidas)
                t0 = t_cae + 0.013 * j + r.uniform(0, 0.05)
                t1 = t_sube + 0.008 * j + r.uniform(0, 0.05)
                if r.random() > prob:                       # este ya aprendió: solo se tambalea
                    eje, sube = tuple(c * 0.18 for c in eje), 0.0
                A.append(acc(gid, t0, (0, 0, sube), eje, durf=0.07, suave="acelera"))
                A.append(acc(gid, t1, (0, 0, -sube), tuple(-c for c in eje), durf=0.08))
    t_cambio, n = 0.77, 8
    A += llevar(*[f"simA_{i}_{j}" for j in range(SIM_FILAS) for i in range(SIM_COLS)], "txt_a", t=t_cambio)
    A += traer("simB_c", "txt_b", *[f"simB_{l}{j}" for j in range(SIM_FILAS) for l in "id"], t=t_cambio)
    dt = (1.0 - t_cambio - 0.02) / n
    for k in range(n):
        t = t_cambio + 0.01 + k * dt
        g = (-36 if k == 0 else 72 * (1 if k % 2 else -1))
        for j in range(SIM_FILAS):
            A.append(acc(f"simB_i{j}", t, girar=(g, 0, 0), durf=dt, suave="lineal"))
            A.append(acc(f"simB_d{j}", t, girar=(-g, 0, 0), durf=dt, suave="lineal"))
        A.append(acc("simB_c", t, (0, 0, 0.05 if k % 2 == 0 else -0.05), durf=dt, suave="lineal"))
    A.append(acc("sim_rayas", t_cambio + 0.01, (0, 3 * SIM_DY, 0), durf=1.0 - t_cambio - 0.02, suave="lineal"))
    return A


_barra = [cubo((SX - 4.84 + 0.88 * k, Y_BARRA - 0.075, 3.35), (0.76, 0.012, 0.46), "n_verde", "aparecer", brillo=3.5,
               t=0.06 + 0.062 * k, mudo=True) for k in range(12)]
escena("Para eso lo entrenas en un videojuego, con miles de robots cayéndose a la vez, hasta que la inteligencia artificial aprende sola.",
       [(0.0, mira((SX - 2.0, SIM_Y0 - 6.0, 5.0), (SX, SIM_Y0 + 5.5, 2.7)), mira((SX - 1.2, SIM_Y0 - 5.4, 4.5), (SX, SIM_Y0 + 5.5, 2.6))),
        (0.5, mira((SX + 0.75, SIM_Y0 - 3.6, 1.9), (SX, SIM_Y0 + 5, 1.2)), mira((SX + 0.75, SIM_Y0 - 3.1, 1.8), (SX, SIM_Y0 + 5, 1.15)))],
       _sim_acciones(), piezas=_barra,
       etiquetas=[et("IA + SIMULACIÓN", (SX, SIM_Y0 + 3 * SIM_DY, 1.75), (0.12, 0.49), 0.34)],
       sonidos=son("crash", 0.08, 0.46) + son("metal", 0.1, 0.14, 0.48, 0.52) + son("blip", 0.3, 0.62) + son("encendido", 0.77)
       + son("pisada", *[0.79 + 0.027 * k for k in range(8)]))

# 14 ─ Prueba final: empujón, escalón, puerta, carrera... ni se despeina ────────────────
# Un plano por palabra. K = cuándo empieza cada uno (si la voz real se desvía, se ajusta aquí).
K = {"empujon": 0.19, "escalon": 0.32, "puerta": 0.44, "carrera": 0.56}
_a = rob.pon(P(capas=C4, brazo=-10, codo=30)) + rob.va(0.03, 0.15, P(rob.pose, cabeza=-6, tronco=-3))
_t = K["empujon"]
_a += rob.pon(P(capas=C4), _t) + g_en("dedo", (0, 0.85, HOMBRO_Z), _t) + g_va("dedo", (0, 0.2, HOMBRO_Z), _t + 0.008, 0.032, "frena")
_r = rigido(rob.pose)
_a += rob.va(_t + 0.04, _t + 0.07, P(tumbar(_r, 12, PUNTA), brazo_i=25, brazo_d=-15), "frena")
_a += g_va("dedo", (0, 1.2, HOMBRO_Z), _t + 0.05, 0.06)
_a += rob.va(_t + 0.07, _t + 0.1, P(_r, ly=-0.42, alt=0.93, tronco=8, muslo_d=27, rod_d=6, muslo_i=-20, rod_i=16, pie_i=12,
                                    brazo_i=22, brazo_d=-18), "lineal")
_a += rob.va(_t + 0.1, _t + 0.13, P(_r, ly=-0.72), "lineal")
_t = K["escalon"]
_base, _sobre = P(ANTE_ESC, capas=C4), P(SOBRE_ESC, capas=C4)
_a += g_en("dedo", None, _t) + rob.pon(P(_base, muslo_i=62, rod_i=100, pie_i=10), _t)
_a += rob.va(_t + 0.01, _t + 0.05, P(_base, muslo_i=_m, rod_i=_rd, tronco=4), "lineal")
_a += rob.va(_t + 0.05, _t + 0.105, P(_sobre, muslo_d=-25, rod_d=50, pie_d=25, tronco=6), "lineal")
_a += rob.va(_t + 0.105, _t + 0.13, _sobre, "lineal")
_t = K["puerta"]
_a += rob.pon(P(x=X_PUERTA, y=-0.2, capas=C4, brazo_d=75, codo_d=15), _t)
_a += [acc("puerta", _t + 0.008, girar=(0, 0, -84), durf=0.05, suave="frena")] + rob.camina(_t + 0.035, _t + 0.123, 2, zancada=22, parar=False)
_t = K["carrera"]
_a += rob.pon(P(x=0, y=3.6, capas=C4), _t) + rob.camina(_t, 0.77, 4, zancada=30, correr=True)
_a += rob.va(0.81, 0.89, P(rob.pose, brazo_d=150, codo_d=120, cabeza=8)) + rob.va(0.91, 0.99, P(rob.pose, brazo_d=0, codo_d=10, cabeza=-4))
_perfil = (mira((2.7, -0.45, 1.2), (0, 0.05, 1.25)), mira((2.5, -0.6, 1.15), (0, -0.25, 1.25)))
escena("Y ahora sí: empujón, escalón, puerta y carrera. Y ni se despeina.",
       [(0.0, mira((0.7, -2.3, 0.5), (0, 0, 1.3)), mira((0.6, -2.1, 0.5), (0, 0, 1.32))),
        (K["empujon"], *_perfil),
        (K["escalon"], mira((X_ESC + 1.3, -2.0, 0.6), (X_ESC, -0.15, 0.9)), mira((X_ESC + 1.2, -2.1, 0.7), (X_ESC, -0.2, 1.15))),
        (K["puerta"], mira((X_PUERTA + 0.6, 2.3, 1.65), (X_PUERTA, -1.0, 1.85)), mira((X_PUERTA + 0.5, 2.0, 1.6), (X_PUERTA, -1.0, 1.85))),
        (K["carrera"], mira((0.45, -1.9, 0.5), (0, 1.5, 1.25)), mira((0.4, -1.75, 0.6), (0, 0.2, 1.4)))],
       _a, zas=True, sonidos=son("clic", K["empujon"] + 0.04) + son("pisada", K["empujon"] + 0.1, K["escalon"] + 0.05, K["escalon"] + 0.11,
                                                          K["puerta"] + 0.07, K["puerta"] + 0.11, 0.6, 0.65, 0.7, 0.75)
       + son("servo", K["puerta"] + 0.01, 0.82) + son("encendido", 0.91))

# 15 ─ (silencio) Se para y gira la cabeza para mirarte ─────────────────────────────────
_a = rob.va(0.2, 0.55, P(rob.pose, cab_yaw=-37, cabeza=2)) + rob.capa(0.72, quita=["ojos"]) + rob.capa(0.79, pon=["ojos"])
escena("……",
       [(0.0, mira((-0.95, -1.1, 1.62), (0, 0.2, 1.7)), mira((-0.82, -0.95, 1.62), (0, 0.2, 1.7)))],
       _a, sonidos=son("servo", 0.2) + son("blip", 0.79))

# 16 ─ Uno así ya se reserva por 20 mil dólares ─────────────────────────────────────────
_a = rob.va(0.0, 0.14, P(rob.pose, cab_yaw=0, cabeza=0)) + rob.va(0.3, 0.46, P(rob.pose, brazo_i=62, codo_i=75))
_cp, _mp = (0.32, -2.05, 1.3), (0.32, 0.2, 1.5)
_h = Hud(_cp, _mp, 2.1)
_k = dict(anim="aparecer", mudo=True)
_precio = (_h.marco(0.43, 0.2, 0.66, 0.5, "n_cian", 0.012, 3.5, t=0.4, **_k)
           + [_h.barra(0.43, 0.2, 0.64, 0.48, "pantalla_lab", 0.8, mas=0.05, t=0.4, **_k),
              _h.texto("RESERVA", 0.43, 0.355, 0.07, "n_cian", 3.0, t=0.44, **_k),
              _h.texto("20.000", 0.43, 0.215, 0.15, "n_amarillo", 4.0, t=0.5, **_k),
              _h.texto("DÓLARES", 0.43, 0.06, 0.065, "n_amarillo", 3.5, t=0.54, **_k)])
escena("Hoy uno así ya se puede reservar por veinte mil dólares.",
       [(0.0, mira(_cp, _mp), mira((_cp[0], _cp[1] + 0.15, _cp[2]), _mp))],
       _a, piezas=_precio, sonidos=son("servo", 0.3) + son("blip", 0.44) + son("encendido", 0.5))

# 17 ─ A veces lo maneja una persona a distancia, mirando por sus cámaras ───────────────
_a = rob.pon(P(x=ESQUINA[0], y=ESQUINA[1], yaw=YAW_ESQUINA, capas=C1)) + rob.va(0.08, 0.24, P(rob.pose, cab_yaw=9, cabeza=4))
_a += rob.capa(0.32, pon=["ojos_rojo"], quita=["ojos"]) + rob.esconde(0.55) + traer("tu", "hud", t=0.55)
_mr = (ESQUINA[0] + 0.25, ESQUINA[1], 1.3)
escena("Y a veces no se mueve solo: lo controla una persona a distancia, mirando por sus cámaras.",
       [(0.0, mira(CAM_CAMA, _mr), mira((CAM_CAMA[0] - 0.3, CAM_CAMA[1] - 0.6, CAM_CAMA[2] + 0.1), _mr)),
        (0.55, mira(CAM_ROBOT, TU_CABEZA), None)],
       _a, sonidos=son("chispa", 0.32) + son("blip", 0.34, 0.58, 0.7, 0.82) + son("estatica", 0.55))

# 18 ─ Cierre: ¿lo meterías en tu cuarto? ───────────────────────────────────────────────
_a = llevar("tu", "hud") + rob.pon(P(x=PIE_CAMA[0], y=PIE_CAMA[1], yaw=YAW_PIE, capas=("ojos_rojo", "tapa")))
_a += rob.va(0.08, 0.3, P(rob.pose, tronco=12, cabeza=8, cab_yaw=10))
_a += rob.capa(0.52, pon=["ojos"], quita=["ojos_rojo"])
_a += rob.va(0.54, 0.64, P(rob.pose, tronco=2, cabeza=0, cab_yaw=0, brazo_i=150, codo_i=40))
for _k2, _t in enumerate((0.66, 0.72, 0.78, 0.84)):
    _a += rob.va(_t, _t + 0.06, P(rob.pose, codo_i=85 if _k2 % 2 == 0 else 35))
_mf = (PIE_CAMA[0], PIE_CAMA[1], 1.42)
escena("¿Tú lo meterías en tu cuarto? ¡Así se hace un robot humanoide!",
       [(0.0, mira(CAM_CAMA, _mf), mira((CAM_CAMA[0], CAM_CAMA[1] - 0.1, CAM_CAMA[2] + 0.02), _mf))],
       _a, final=True, celebrar=False,
       cierre={"es": "¿LO METERÍAS\nEN TU CUARTO?", "en": "WOULD YOU LET IT\nIN YOUR ROOM?"}, cierre_t=0.0,
       sonidos=son("latido", 0.05, 0.3) + son("servo", 0.1, 0.56) + son("blip", 0.52))

ESCENARIO = E(_lab() + _escalon() + _casa() + _dedo() + _moviles() + _pista() + _simulador() + _cuarto() + _tu()
              + _hud_cuarto() + _laser_nube() + rob.piezas + esq.piezas + cam.piezas)
