"""Historia interactiva de terror: «12 minutos» (parte 1).

Son las 3:33. Una alarma de emergencia en el celular: impacto en doce minutos. La calle se enciende,
tu mamá no contesta, y un desconocido te habla de un búnker debajo de tu sótano.
Al final el espectador elige: A) te salvas solo en el búnker, B) vas por tu familia y arriesgas morir.

Escenarios hechos con los kits de creador/kits.py (escala real: 1 unidad = 1 metro):
  - HABITACIÓN  en el segundo piso de tu casa, al principio de la calle; su ventana mira
                calle abajo. El celular está en la mesa de noche.
  - CALLE       suburbana a lo largo del eje Y, con horizonte de edificios al fondo.
                La casa de tu mamá es la última de la derecha.
  - SÓTANO      en (200, 0): escalera, estanterías, caldera y la escotilla con luz roja.
"""
import math
import random

from kits import calle, habitacion, horizonte, sotano
from piezas import celular, cilindro, cubo, esfera, grupo, luz, modelo, texto3d

TITULO = {"es": "12 MINUTOS", "en": "12 MINUTES"}
VOZ = "htFfPSZGJwjBv1CL0aMD"   # voz de ElevenLabs elegida por el usuario
TEMA = "terror"
ESTILO = "terror_comic"
AMBIENTE = "ambiente"
DURACION_MAXIMA = 90
CAMARA = {"lente": 28}

rnd = random.Random(317)


def mira(cam, objetivo):
    """Pose de cámara: la cámara en `cam` mirando hacia `objetivo` (puntos en metros)."""
    dx, dy, dz = (cam[i] - objetivo[i] for i in range(3))
    return {"centro": tuple(objetivo), "distancia": round(math.hypot(dx, dy), 3),
            "altura": round(dz, 3), "angulo": round(math.degrees(math.atan2(dy, dx)) % 360, 2)}


# =============================================================================
# Celular: cuerpo con el prefabricado celular() y textos propios con texto3d
# =============================================================================
ESC_CEL = 0.1                            # celular real: 9 x 17 cm


def pantalla(pos, rumbo, textos, id, color="pantalla", hora="3:17", icono=False, brillo=0.45,
             anim="ninguna", t=None, botones=()):
    """Celular con varias líneas de texto. textos = [(texto, dy, tam, brillo)].

    dy y tam van en las medidas del celular a escala 1 (de +0.7 arriba a -0.7 abajo).
    botones = [(dx, dy, color)] son círculos que brillan (colgar, contestar).
    """
    x, y, z = pos
    a = math.radians(rumbo)
    e = ESC_CEL

    def g(dx, dy):
        return (x + e * (dx * math.cos(a) - dy * math.sin(a)), y + e * (dx * math.sin(a) + dy * math.cos(a)))

    p = celular(pos, rumbo, color, hora, "", "", icono, brillo, anim, id, t, escala=e)
    zt = z + 0.095 * e
    for texto, dy, tam, fuerza in textos:
        p.append(texto3d(texto, (*g(0, dy), zt), tam * e, "blanco", (0, 0, rumbo), fuerza,
                         anim=anim, id=id, t=t))
    for dx, dy, col in botones:
        p.append(cilindro((*g(dx, dy), zt), 0.085 * e, 0.012 * e, col, anim, (0, 0, rumbo),
                          brillo=3.0, id=id, t=t))
    for pieza in p:
        pieza["pivote"] = (x, y, z)
        pieza["mudo"] = True
    return p


# =============================================================================
# HABITACIÓN: segundo piso de tu casa, la ventana mira calle abajo (+Y)
# =============================================================================
_hab, HAB = habitacion((0, -9.2, 3.0), luz_lampara=False, semilla=5)
# sin el vidrio (es opaco): por el hueco de la ventana se ve la calle
_hab = [p for p in _hab if p.get("color") != "vidrio"]
# sin el listón vertical de la ventana: la cámara se asoma pegada a ella y taparía los textos
_hab = [p for p in _hab if not (p.get("color") == "madera" and list(p["dim"][:2]) == [0.05, 0.04])]
_mesa = HAB["mesa_noche"]
CEL = (_mesa[0] - 0.2, _mesa[1] - 0.06, _mesa[2])        # al lado de la lámpara
RUMBO_CEL = -6
VENTANA = HAB["ventana"]


def _habitacion():
    p = list(_hab)
    # el celular con la alerta (escena 1) y su luz roja
    p += pantalla(CEL, RUMBO_CEL, [
        ("ALERTA DE\nEMERGENCIA", 0.08, 0.082, 3.5),
        ("IMPACTO\nESTIMADO EN", -0.19, 0.07, 3.0),
        ("12 MINUTOS", -0.38, 0.105, 5.0),
        ("BUSQUE REFUGIO", -0.6, 0.07, 3.5),
    ], id="cel_alerta", icono=True, hora="3:33")
    p.append(luz((CEL[0], CEL[1], CEL[2] + 0.12), (1.0, 0.2, 0.15), 1.5, 0.03, "ninguna", id="luz_alerta"))
    # el jardín delante de tu casa (para que bajo la ventana no haya vacío)
    p.append(cubo((0, -15, -0.06), (60, 20, 0.1), "pasto_osc", "ninguna"))
    return p


# =============================================================================
# CALLE suburbana (eje Y) + horizonte
# =============================================================================
_calle, CALLE = calle(y0=40, largo=90, casas_por_lado=7, autos=7, ventanas_encendidas=0.85, semilla=12)
MAMA = CALLE["casas"][-1]                # la última casa de la derecha
LADO_MAMA = 1 if MAMA[0] > 0 else -1
VENTANAS = []                            # se encienden todas a la vez en la escena 2


def _es_ventana(p):
    return p["tipo"] == "cubo" and p.get("color") in ("ventana_calida", "ventana_roja") and p.get("brillo") == 3.5


def _es_luz_ventana(p):
    return p["tipo"] == "luz" and p.get("potencia") == 40


def _calle_piezas():
    p = []
    for pieza in _calle:
        if _es_ventana(pieza) or _es_luz_ventana(pieza):
            cerca_mama = (abs(pieza["pos"][1] - MAMA[1]) < 6 and pieza["pos"][0] * LADO_MAMA > 0)
            if not cerca_mama:          # la casa de tu mamá no se enciende con las demás
                VENTANAS.append(dict(pieza, anim="aparecer", mudo=True))
            continue
        p.append(pieza)
    # la única luz encendida en casa de tu mamá (encendida desde el principio)
    fx = MAMA[0] - LADO_MAMA * 4.05
    p.append(cubo((fx, MAMA[1], 1.6), (0.05, 1.2, 1.1), "ventana_calida", "ninguna", brillo=6.0))
    p.append(luz((fx - LADO_MAMA * 0.7, MAMA[1], 2.0), (1.0, 0.6, 0.3), 60, 0.4, "ninguna"))
    # edificios en el horizonte, con ventanas encendidas
    # (las ventanas de los edificios que quedan dentro de la niebla, vistas desde tu ventana,
    #  parecerían rayas flotando en el cielo: se quitan; el edificio sigue ahí)
    for pieza in horizonte((0, 40, 0), radio=115, semilla=7)[0]:
        lejos = math.hypot(pieza["pos"][0] - VENTANA[0], pieza["pos"][1] - VENTANA[1]) > 125
        if lejos and str(pieza.get("color", "")).startswith("ventana"):
            continue
        p.append(pieza)
    # el auto que pasa sin frenar (viene desde la niebla, calle abajo)
    ax, ay = AUTO
    # sedán de Kenney (1.5 x 2.55 m) escalado a 3.9 m de largo: 2.3 de ancho, faros en ±1.96
    rapido = [modelo("car-kit/sedan", (ax, ay, 0), largo=3.9, rumbo=0, anim="ninguna"),
              cubo((ax - 0.6, ay - 1.96, 0.68), (0.36, 0.08, 0.17), "farol", "ninguna", brillo=9.0),
              cubo((ax + 0.6, ay - 1.96, 0.68), (0.36, 0.08, 0.17), "farol", "ninguna", brillo=9.0),
              cubo((ax - 0.6, ay + 1.96, 0.74), (0.36, 0.08, 0.15), "ventana_roja", "ninguna", brillo=6.0),
              cubo((ax + 0.6, ay + 1.96, 0.74), (0.36, 0.08, 0.15), "ventana_roja", "ninguna", brillo=6.0),
              luz((ax, ay - 2.2, 0.8), (1.0, 0.9, 0.7), 900, 0.2, "ninguna", clase="SPOT",
                  rot=(-82, 0, 0), apertura=70)]
    p += grupo("auto_rapido", rapido, (ax, ay, 0))
    return p


AUTO = (0.0, 80.0)                      # dónde espera el auto: por el centro, sin rozar a los aparcados
LUZ_MAMA = (MAMA[0] - LADO_MAMA * 4.4, MAMA[1] - 0.6, 2.6)   # etiqueta "TU FAMILIA"


# =============================================================================
# SÓTANO (200, 0)
# =============================================================================
SX = 200.0
_sot, SOT = sotano((SX, 0, 0), escotilla=True, semilla=8)
ESC = SOT["escotilla"]


def _sotano():
    p = []
    for pieza in _sot:
        if pieza.get("id") == "bombilla":            # la bombilla casi fundida: apenas alumbra
            pieza = dict(pieza, potencia=2.5)
        if pieza.get("color") == "farol":
            pieza = dict(pieza, brillo=1.2)
        p.append(pieza)
    # polvo flotando (brilla un poco para verse en la oscuridad)
    motas = []
    for _ in range(80):
        motas.append(esfera((SX + rnd.uniform(-2.2, 2.2), rnd.uniform(-2.2, 2.6), rnd.uniform(0.3, 2.1)),
                            rnd.uniform(0.006, 0.012), "arena", "ninguna", brillo=rnd.uniform(0.4, 1.0)))
    p += grupo("polvo", motas, (SX, 0, 1.2))
    return p


ESCENARIO = _habitacion() + _calle_piezas() + _sotano()

# la linterna del celular: un foco que se enciende al bajar al sótano (desde la escalera)
LINTERNA = (SX - 1.4, -2.0, 1.5)

VIBRA = [3, -6, 6, -6, 6, -6, 6, -3]     # el celular tiembla sobre la mesa
SOBRE_CEL = (CEL[0], CEL[1], CEL[2] + 0.01)

ESCENAS = [
    # 1 ─ La alerta ──────────────────────────────────────────────────────────
    {
        "es": "Son las 3:33 de la madrugada. Tu celular empieza a sonar con una alarma de emergencia: el impacto será en doce minutos. Busca refugio.",
        "en": "It's 3:33 in the morning. Your phone starts blaring an emergency alarm: the impact will come in twelve minutes. Seek shelter.",
        "camara": mira((CEL[0] - 0.45, CEL[1] - 1.25, CEL[2] + 0.75), SOBRE_CEL),
        "camara_fin": mira((CEL[0] - 0.02, CEL[1] - 0.22, CEL[2] + 0.24), SOBRE_CEL),
        "acciones": [{"id": "cel_alerta", "t": 0.2 + 0.022 * k, "dur": 0.08, "girar": (0, 0, g),
                      "suave": "lineal"} for k, g in enumerate(VIBRA)]
                    + [{"id": "cel_alerta", "t": 0.62 + 0.022 * k, "dur": 0.08, "girar": (0, 0, g),
                        "suave": "lineal"} for k, g in enumerate(VIBRA)],
        "avisos": [{"es": "QUEDAN 12 MIN", "en": "12 MIN LEFT", "t": (0.55, 0.97)}],
        "sonidos": [{"tipo": "alarma", "t": 0.02}, {"tipo": "alarma", "t": 0.52}],
    },
    # 2 ─ La calle se enciende (desde tu ventana) ────────────────────────────
    {
        "es": "Te asomas a la ventana. Todas las ventanas de la calle se encienden a la vez. Una sirena. Un auto pasa sin frenar. Quedan once minutos.",
        "en": "You look out the window. Every window on the street lights up at once. A siren. A car speeds by without braking. Eleven minutes left.",
        "camara": mira((VENTANA[0], VENTANA[1] - 1.5, VENTANA[2] + 0.1), (0.0, 40, 1.8)),
        "corte": True,
        "camara_fin": mira((VENTANA[0], VENTANA[1] - 0.45, VENTANA[2] + 0.05), (0.0, 40, 1.2)),
        "piezas": [dict(v, t=0.34) for v in VENTANAS],
        "acciones": [{"id": "auto_rapido", "t": 0.0, "durf": 1.0, "mover": (0, -95, 0), "suave": "lineal"}],
        "avisos": [{"es": "QUEDAN 11 MIN", "en": "11 MIN LEFT", "t": (0.52, 0.97)}],
        "sonidos": [{"tipo": "latido", "t": 0.08}, {"tipo": "pop", "t": 0.34}, {"tipo": "latido", "t": 0.45},
                    {"tipo": "alerta", "t": 0.66}],
    },
    # 3a ─ Llamas a tu mamá ──────────────────────────────────────────────────
    {
        "es": "Llamas a tu mamá. Vive a una cuadra. Suena… suena… nadie contesta.",
        "en": "You call your mom. She lives a block away. It rings… and rings… no one answers.",
        "camara": mira((CEL[0] + 0.08, CEL[1] - 0.26, CEL[2] + 0.27), SOBRE_CEL),
        "corte": True,
        "camara_fin": mira((CEL[0] + 0.03, CEL[1] - 0.2, CEL[2] + 0.25), SOBRE_CEL),
        "piezas": pantalla(CEL, 4, [
            ("LLAMANDO...", 0.36, 0.085, 3.0),
            ("MAMÁ", 0.08, 0.2, 5.0),
            ("00:00", -0.2, 0.075, 2.5),
        ], id="cel_mama", color="azul_osc", hora="3:34", brillo=2.0, anim="aparecer", t=0.0,
            botones=[(0, -0.55, "rojo")])
        + [luz((CEL[0], CEL[1], CEL[2] + 0.12), (0.4, 0.55, 1.0), 1.2, 0.03, "aparecer", id="luz_mama", t=0.0)],
        "acciones": [{"id": "cel_alerta", "t": 0.0, "dur": 0.04, "quitar": True, "mover": (0, 0, -40)},
                     {"id": "luz_alerta", "t": 0.0, "dur": 0.04, "quitar": True, "mover": (0, 0, -40)}],
        "sonidos": [{"tipo": "latido", "t": 0.3}, {"tipo": "pop", "t": 0.42}, {"tipo": "pop", "t": 0.62}],
    },
    # 3b ─ Una sola luz al final de la calle ─────────────────────────────────
    {
        "es": "Al final de la calle, en su casa, hay una sola luz encendida.",
        "en": "At the end of the street, in her house, a single light is on.",
        "camara": mira((-1.5, MAMA[1] - 21, 1.7), (LUZ_MAMA[0], MAMA[1], 2.6)),
        "corte": True,
        "camara_fin": mira((-0.5, MAMA[1] - 14, 1.7), (LUZ_MAMA[0], MAMA[1], 2.4)),
        "etiquetas": [{"es": "TU FAMILIA", "en": "YOUR FAMILY", "pos": LUZ_MAMA, "alto": 1.2, "t": (0.4, 1.0)}],
        "avisos": [{"es": "QUEDAN 9 MIN", "en": "9 MIN LEFT", "t": (0.5, 0.97)}],
        "sonidos": [{"tipo": "latido", "t": 0.15}, {"tipo": "latido", "t": 0.6}],
    },
    # 4a ─ Número desconocido ────────────────────────────────────────────────
    {
        "es": "Entra otra llamada. Número desconocido. Es un hombre mayor y habla muy tranquilo.",
        "en": "Another call comes in. Unknown number. It's an older man, and he speaks very calmly.",
        "camara": mira((CEL[0] - 0.1, CEL[1] - 0.24, CEL[2] + 0.24), SOBRE_CEL),
        "corte": True,
        "camara_fin": mira((CEL[0] - 0.05, CEL[1] - 0.19, CEL[2] + 0.25), SOBRE_CEL),
        "piezas": pantalla(CEL, -3, [
            ("LLAMADA ENTRANTE", 0.4, 0.062, 3.0),
            ("NÚMERO\nDESCONOCIDO", 0.08, 0.098, 5.0),
            ("SIN IDENTIFICAR", -0.22, 0.055, 2.0),
        ], id="cel_desc", color="noche", hora="3:36", brillo=3.0, anim="aparecer", t=0.0,
            botones=[(-0.2, -0.55, "rojo"), (0.2, -0.55, "verde")]),
        "acciones": [{"id": "cel_mama", "t": 0.0, "dur": 0.04, "quitar": True, "mover": (0, 0, -40)},
                     {"id": "luz_mama", "t": 0.0, "dur": 0.04, "quitar": True, "mover": (0, 0, -40)}]
                    + [{"id": "cel_desc", "t": 0.1 + 0.03 * k, "dur": 0.08, "girar": (0, 0, g),
                        "suave": "lineal"} for k, g in enumerate(VIBRA)],
        "sonidos": [{"tipo": "estatica", "t": 0.05}, {"tipo": "susurro", "t": 0.6}],
    },
    # 4b ─ El búnker ─────────────────────────────────────────────────────────
    {
        "es": "«Debajo de tu sótano hay un búnker. Nadie lo conoce. La entrada está detrás de la caldera. Solo la abren desde dentro… dos minutos más». Y cuelga.",
        "en": "'Under your basement there's a bunker. No one knows about it. The entrance is behind the boiler. It only opens from inside… for two more minutes.' And he hangs up.",
        "camara": mira((CEL[0] - 0.55, CEL[1] - 0.7, CEL[2] + 0.45), SOBRE_CEL),
        "camara_fin": mira((CEL[0] - 0.02, CEL[1] - 0.2, CEL[2] + 0.26), SOBRE_CEL),
        "piezas": pantalla(CEL, -3, [
            ("LLAMADA\nFINALIZADA", 0.12, 0.1, 5.0),
            ("00:19", -0.2, 0.085, 2.5),
        ], id="cel_fin", color="noche", hora="3:37", brillo=1.5, anim="aparecer", t=0.9),
        "acciones": [{"id": "cel_desc", "t": 0.9, "dur": 0.04, "quitar": True, "mover": (0, 0, -40)}],
        "sonidos": [{"tipo": "susurro", "t": 0.05}, {"tipo": "goteo", "t": 0.35}, {"tipo": "susurro", "t": 0.5},
                    {"tipo": "goteo", "t": 0.72}, {"tipo": "pop", "t": 0.9}],
    },
    # 5 ─ El sótano ──────────────────────────────────────────────────────────
    {
        "es": "Bajas con la linterna del celular. Huele a polvo y a óxido. Detrás de la caldera hay una escotilla abierta. De abajo sale una luz roja. Y algo golpea el metal… desde dentro.",
        "en": "You go down with your phone's flashlight. It smells of dust and rust. Behind the boiler there's an open hatch. A red light comes from below. And something knocks on the metal… from inside.",
        "camara": mira((SX - 2.0, -2.5, 1.9), (SX + 1.0, 1.6, 0.9)),
        "corte": True,
        "camara_fin": mira((ESC[0] - 0.9, ESC[1] - 2.8, 1.45), (ESC[0] + 0.5, ESC[1] + 0.2, 0.5)),
        "piezas": [luz(LINTERNA, (0.8, 0.88, 1.0), 220, 0.05, "aparecer", clase="SPOT", rot=(76, 0, 12),
                       apertura=60, id="linterna", t=0.0, pivote=LINTERNA)],
        "acciones": [{"id": "linterna", "t": 0.3, "durf": 0.35, "girar": (0, 0, -30)},
                     {"id": "polvo", "t": 0.0, "hasta_fin": True, "velocidad": (0.01, 0.006, 0.007)},
                     {"id": "tapa", "t": 0.86, "dur": 0.09, "girar": (-6, 0, 0), "suave": "lineal", "sonido": "golpe"},
                     {"id": "tapa", "t": 0.875, "dur": 0.12, "girar": (6, 0, 0), "suave": "lineal"},
                     {"id": "tapa", "t": 0.93, "dur": 0.09, "girar": (-4, 0, 0), "suave": "lineal", "sonido": "golpe"},
                     {"id": "tapa", "t": 0.945, "dur": 0.12, "girar": (4, 0, 0), "suave": "lineal"}],
        "avisos": [{"es": "QUEDAN 5 MIN", "en": "5 MIN LEFT", "t": (0.45, 0.97)}],
        "sonidos": [{"tipo": "goteo", "t": 0.1}, {"tipo": "goteo", "t": 0.3}, {"tipo": "latido", "t": 0.62}],
    },
    # 6 ─ La decisión ────────────────────────────────────────────────────────
    {
        "es": "Te quedan cinco minutos. ¿Qué haces? A: corres al búnker y te salvas… solo. B: te arriesgas a ir por tu familia… y puedes morir. Elige en los comentarios para la parte 2.",
        "en": "You have five minutes left. What do you do? A: run into the bunker and survive… alone. B: risk going for your family… and you could die. Choose in the comments for part 2.",
        "final": True,
        "camara": mira((ESC[0] - 0.6, ESC[1] - 2.7, 1.5), (ESC[0] + 0.3, ESC[1] + 0.3, 0.5)),
        "camara_fin": mira((ESC[0] - 0.3, ESC[1] - 2.1, 1.25), (ESC[0] + 0.2, ESC[1] + 0.2, 0.4)),
        # la linterna parpadea y se apaga: solo queda la luz roja
        "acciones": [{"id": "linterna", "t": 0.1, "dur": 0.05, "mover": (0, 0, -60)},
                     {"id": "linterna", "t": 0.125, "dur": 0.05, "mover": (0, 0, 60)},
                     {"id": "linterna", "t": 0.2, "dur": 0.05, "quitar": True, "mover": (0, 0, -60)},
                     {"id": "tapa", "t": 0.6, "dur": 0.09, "girar": (-5, 0, 0), "suave": "lineal", "sonido": "golpe"},
                     {"id": "tapa", "t": 0.615, "dur": 0.12, "girar": (5, 0, 0), "suave": "lineal"}],
        "opciones": {"es": ["A) Te salvas solo en el búnker", "B) Vas por tu familia y arriesgas morir"],
                     "en": ["A) Survive alone in the bunker", "B) Go for your family and risk dying"]},
        "opciones_t": 0.22,
        "cierre": {"es": "ELIGE EN LOS\nCOMENTARIOS\nPARA LA PARTE 2", "en": "CHOOSE IN\nTHE COMMENTS\nFOR PART 2"},
        "cierre_t": 0.8,
        "celebrar": False,
        "sonidos": [{"tipo": "latido", "t": 0.02}, {"tipo": "latido", "t": 0.4}, {"tipo": "latido", "t": 0.8}],
    },
]
