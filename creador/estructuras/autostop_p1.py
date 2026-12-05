"""Historia interactiva de terror: «Autostop» (parte 1).

Son las 2:40. Llevas una hora solo en la autopista hasta que, bajo la única farola encendida,
alguien levanta el pulgar. Se sube atrás sin decir nada y señala el GPS con una mano muy pálida.
El destino cambia solo: «SIN NOMBRE, llegada 3:00». El GPS te saca a un camino de tierra, el
asiento de atrás aparece vacío en el retrovisor... pero lo sigues oyendo respirar.
Al final el espectador elige: A) frenas y te bajas en la niebla, B) sigues la ruta del GPS.

El pasajero NO se ve nunca claro: es una silueta negra con capucha y la cara en sombra; solo se
le ve una mano pálida. Sin sangre ni violencia. El GPS es un navegador genérico, sin marca.

CÓMO ESTÁ MONTADO
  - Los textos de pantalla (título, subtítulos, avisos, tarjetas) flotan a 1 m de la cámara, y
    dentro de un coche todo queda a menos de 1 m. Por eso el coche y lo que se ve desde dentro
    están construidos a ESCALA 4 (S): la imagen es la misma, pero nada tapa los textos y la
    niebla del estilo queda espesa (se cierra a unos 40 m «reales»).
    Todas las medidas de este archivo van en metros reales; Esp las pasa a la escena.
  - INTERIOR: el coche no se mueve nunca. Lo que se mueve es el mundo: la autopista («mundoA»)
    y el camino de tierra («mundoB») son grupos que pasan hacia atrás.
  - EXTERIOR (escena 6b): un tramo aparte de autopista con el desvío, a escala 2.5, lejos.
  - Lo que cambia en un corte (pantallas del GPS, manos, el pasajero) son grupos «aparcados»
    bajo el suelo que se traen o se llevan con una acción.

Los sonidos propios (motor, puerta de coche, intermitente, grava, pitido del GPS, respiración,
zumbido de farola) se sintetizan y se registran desde aquí, sin tocar creador/sonido.py.
Si pones grabaciones reales en sonidos/<tipo>/, se usan esas.

Los kits de creador/kits.py (calle, habitación, sótano, horizonte de edificios) no encajan con
una autopista en un bosque: los escenarios están hechos con piezas y con los pinos de nature-kit.
"""
import math
import os
import random
import subprocess
import sys

from piezas import COLORES, cilindro, cubo, esfera, grupo, luz, modelo, segmento, texto3d, triangulo

TITULO = {"es": "AUTOSTOP", "en": "HITCHHIKER"}
VOZ = "htFfPSZGJwjBv1CL0aMD"   # la misma voz de ElevenLabs que «12 minutos» y «Puerta por puerta»
TEMA = "terror"
ESTILO = "terror"
AMBIENTE = "ambiente"
DURACION_MAXIMA = 90
CAMARA = {"lente": 28}

rnd = random.Random(240)

COLORES.update({
    "tapiz": (0.03, 0.032, 0.04), "plastico": (0.018, 0.02, 0.025), "techo_coche": (0.045, 0.045, 0.05),
    "carroceria": (0.03, 0.04, 0.07), "chaqueta": (0.11, 0.1, 0.13), "pelo_tu": (0.07, 0.045, 0.03),
    "palida": (0.55, 0.6, 0.58), "capucha": (0.012, 0.012, 0.016), "vacio": (0.001, 0.001, 0.002),
    "tierra": (0.1, 0.065, 0.038), "rodada": (0.05, 0.034, 0.02), "bosque": (0.022, 0.036, 0.022),
    "linea": (0.5, 0.5, 0.45), "gps_azul": (0.008, 0.025, 0.08), "gps_verde": (0.003, 0.03, 0.013),
    "gps_negro": (0.0, 0.0, 0.0), "ruta_azul": (0.1, 0.45, 1.0), "ruta_verde": (0.1, 0.9, 0.35),
    "punto_rojo": (1.0, 0.04, 0.02), "reflejo_niebla": (0.09, 0.12, 0.2), "reflejo_asiento": (0.022, 0.026, 0.04),
    "reflejo_techo": (0.006, 0.007, 0.01), "estatica_a": (0.7, 0.7, 0.7), "estatica_b": (0.12, 0.12, 0.12),
    "zapato": (0.13, 0.09, 0.06), "pedal": (0.22, 0.22, 0.24), "ojo_luz": (1.0, 0.92, 0.75),
    "reloj_fondo": (0.004, 0.012, 0.03), "vaquero": (0.06, 0.09, 0.18),
    # detalles del interior
    "plastico2": (0.04, 0.043, 0.052), "salpi_claro": (0.032, 0.034, 0.042), "costura": (0.13, 0.13, 0.15),
    "techo_claro": (0.075, 0.075, 0.08), "cinturon": (0.075, 0.075, 0.085), "rejilla": (0.09, 0.095, 0.11),
    "aguja": (1.0, 0.18, 0.05), "marca_velo": (0.75, 0.85, 1.0), "testigo": (0.1, 1.0, 0.3), "boton": (1.0, 0.55, 0.1),
    # navegador
    "mapa": (0.012, 0.016, 0.03), "mapa_vacio": (0.004, 0.005, 0.009), "calle": (0.1, 0.115, 0.16),
    "calle_gorda": (0.17, 0.19, 0.25), "parque": (0.02, 0.09, 0.05), "agua_mapa": (0.02, 0.07, 0.16),
    "ruta_cian": (0.15, 0.65, 1.0), "ruta_violeta": (0.75, 0.25, 1.0), "ban_azul": (0.06, 0.3, 0.95),
    "ban_ambar": (0.8, 0.16, 0.01), "ban_verde": (0.02, 0.4, 0.19), "barra_gps": (0.03, 0.035, 0.055),
    "pastilla": (0.06, 0.065, 0.09)})
BLANCO_T, AZUL_T, VERDE_T, ROJO_T, AMBAR_T = (1, 1, 1), (0.45, 0.7, 1.0), (0.35, 1.0, 0.5), (1.0, 0.1, 0.06), (1.0, 0.6, 0.1)


# =============================================================================
# Espacios a escala, cámaras y aparcar / traer / llevar
# =============================================================================
S = 4.0                                  # escala del coche y de lo que se ve desde dentro
PARK = 500.0


class Esp:
    """Un espacio en metros reales que se coloca en la escena en (ox, oy) y a escala e."""

    def __init__(self, ox, oy, e):
        self.ox, self.oy, self.e = ox, oy, e

    def P(self, p):
        return (self.ox + self.e * p[0], self.oy + self.e * p[1], self.e * p[2])

    def caja(self, c, dim, color, rot=(0, 0, 0), **k):
        return cubo(self.P(c), tuple(self.e * d for d in dim), color, "ninguna", rot, **k)

    def bola(self, c, d, color, rot=(0, 0, 0), **k):
        d = tuple(self.e * v for v in d) if isinstance(d, (tuple, list)) else self.e * d
        return esfera(self.P(c), d, color, "ninguna", rot, **k)

    def tubo(self, a, b, r, color, **k):
        return segmento(self.P(a), self.P(b), self.e * r, color, "ninguna", **k)

    def cil(self, c, r, alto, color, rot=(0, 0, 0), **k):
        return cilindro(self.P(c), self.e * r, self.e * alto, color, "ninguna", rot, **k)

    def luz(self, c, rgb, potencia, radio=0.03, **k):
        return luz(self.P(c), rgb, potencia, self.e * radio, "ninguna", **k)

    def modelo(self, ident, c, alto=None, largo=None, rumbo=0, **k):
        return modelo(ident, self.P(c), largo=largo and self.e * largo, alto=alto and self.e * alto,
                      rumbo=rumbo, anim="ninguna", **k)


CAR = Esp(0.0, 0.0, S)                   # el coche por dentro y el mundo que pasa por fuera
EXT = Esp(3000.0, 0.0, 2.5)              # el plano exterior del desvío


CAPA = 0.0004                            # separación entre capas de una pantalla (metros reales)


class Plano:
    """Una superficie plana (pantalla, espejo) centrada en `centro`, girada `rumbo` y con el borde de
    arriba levantado `inclina` grados (90 = vertical mirando hacia atrás). Medidas en metros reales:
    dx a la derecha, dy hacia arriba, dz hacia quien mira."""

    def __init__(self, esp, centro, rumbo, inclina):
        self.esp, self.c, self.rot = esp, centro, (inclina, 0, rumbo)
        self.a, self.b = math.radians(rumbo), math.radians(inclina)

    def L(self, dx, dy, dz=0.0):
        """Punto local -> metros reales del espacio."""
        dy, dz = dy * math.cos(self.b) - dz * math.sin(self.b), dy * math.sin(self.b) + dz * math.cos(self.b)
        return (self.c[0] + dx * math.cos(self.a) - dy * math.sin(self.a),
                self.c[1] + dx * math.sin(self.a) + dy * math.cos(self.a), self.c[2] + dz)

    def g(self, dx, dy, dz=0.0):
        return self.esp.P(self.L(dx, dy, dz))

    def rect(self, dx, dy, w, h, color, brillo=None, capa=0, grueso=0.0003):
        e = self.esp.e
        return cubo(self.g(dx, dy, CAPA * capa), (e * w, e * h, e * grueso), color, "ninguna", self.rot, brillo=brillo)

    def disco(self, dx, dy, r, color, brillo=None, capa=0):
        e = self.esp.e
        return cilindro(self.g(dx, dy, CAPA * capa), e * r, e * 0.0003, color, "ninguna", self.rot, brillo=brillo)

    def texto(self, s, dx, dy, tam, color=BLANCO_T, fuerza=1.6, capa=2):
        return texto3d(s, self.g(dx, dy, CAPA * capa + 0.0002), self.esp.e * tam, color, self.rot, fuerza,
                       anim="ninguna")

    def redondo(self, dx, dy, w, h, r, color, brillo=None, capa=0):
        """Rectángulo de esquinas redondeadas: dos rectángulos en cruz y cuatro discos."""
        p = [self.rect(dx, dy, w - 2 * r, h, color, brillo, capa), self.rect(dx, dy, w, h - 2 * r, color, brillo, capa)]
        for sx in (-1, 1):
            for sy in (-1, 1):
                p.append(self.disco(dx + sx * (w / 2 - r), dy + sy * (h / 2 - r), r, color, brillo, capa))
        return p

    def linea(self, a, b, grosor, color, brillo=None, capa=1):
        """Línea en cualquier dirección entre dos puntos (dx, dy) del plano: calles, rutas, agujas."""
        e = self.esp.e
        largo = math.hypot(b[0] - a[0], b[1] - a[1])
        giro = math.atan2(b[1] - a[1], b[0] - a[0])
        return cubo(self.g((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, CAPA * capa), (e * largo, e * grosor, e * 0.0003), color,
                    "ninguna", self._rot_girado(giro), brillo=brillo)

    def _rot_girado(self, giro):
        """Ángulos (Euler XYZ, grados) del plano con un giro más dentro del propio plano."""
        ca, sa, cb, sb, cg, sg = (math.cos(self.a), math.sin(self.a), math.cos(self.b), math.sin(self.b),
                                  math.cos(giro), math.sin(giro))
        # R = Rz(rumbo) · Rx(inclina) · Rz(giro)
        r00, r10, r20 = ca * cg - sa * cb * sg, sa * cg + ca * cb * sg, sb * sg
        r21, r22 = sb * cg, cb
        return (math.degrees(math.atan2(r21, r22)), math.degrees(-math.asin(max(-1, min(1, r20)))),
                math.degrees(math.atan2(r10, r00)))

    def punta(self, dx, dy, tam, color, brillo=None, capa=1):
        """Punta de flecha hacia arriba."""
        e = self.esp.e
        return triangulo(self.g(dx, dy, CAPA * capa), e * tam, color, "ninguna", self.rot, alto=e * 0.0004,
                         brillo=brillo)


def cam(c, o, esp=CAR):
    """Cámara en el punto c mirando hacia o (metros reales). Gira sobre sí misma: entre dos poses
    con el mismo c hace una panorámica limpia."""
    dx, dy, dz = (o[i] - c[i] for i in range(3))
    rumbo = math.degrees(math.atan2(dy, dx))
    sube = dz / max(1e-6, math.hypot(dx, dy))
    return {"centro": esp.P(c), "distancia": 0.05, "altura": round(-0.05 * sube, 5), "angulo": round(rumbo + 180, 3)}


def aparcar(piezas):
    """Deja las piezas bajo el suelo hasta que una acción traer() las suba."""
    for p in piezas:
        p["pos"] = [p["pos"][0], p["pos"][1], p["pos"][2] - PARK]
        if "pivote" in p:
            p["pivote"] = [p["pivote"][0], p["pivote"][1], p["pivote"][2] - PARK]
    return piezas


def traer(*ids, t=0.0):
    return [{"id": i, "t": t, "dur": 0.04, "mover": (0, 0, PARK), "suave": "lineal"} for i in ids]


def llevar(*ids, t=0.0):
    return [{"id": i, "t": t, "dur": 0.04, "mover": (0, 0, -PARK), "suave": "lineal"} for i in ids]


def _swap(fuera, dentro, t):
    return llevar(fuera, t=t) + traer(dentro, t=t)


def _sonidos(tipo, *ts):
    return [{"tipo": tipo, "t": t} for t in ts]


def avanza(metros, t=0.0, durf=1.0, ids=("mundoA", "autoestop")):
    """El coche avanza `metros`: el mundo pasa hacia atrás."""
    return [{"id": i, "t": t, "durf": durf, "mover": (0, -metros * S, 0), "suave": "lineal"} for i in ids]


# =============================================================================
# EL COCHE POR DENTRO (x a la derecha, y hacia delante, z arriba; el asfalto en z = 0)
# =============================================================================
OJO = (-0.37, 0.0, 1.20)                 # tus ojos
VOL = (-0.37, 0.43, 0.82)                # centro del volante
VOL_INC = math.radians(25)
VOL_R = 0.185
GPS = (0.0, 0.60, 1.09)                  # centro de la pantalla del navegador
GPS_RUMBO, GPS_INC = -22, 78
ESPEJO = (0.0, 0.50, 1.365)
P_GPS = Plano(CAR, GPS, GPS_RUMBO, GPS_INC)
P_ESPEJO = Plano(CAR, ESPEJO, -30, 97)
P_RELOJ = Plano(CAR, (-0.262, 0.556, 1.045), 0, 90)      # reloj digital del cuadro
P_VELO = Plano(CAR, (-0.455, 0.556, 0.995), 0, 90)       # velocímetro (media esfera: 0 a la izquierda, 200 a la derecha)
R_VELO = 0.078
V_INICIAL = 90                                           # km/h con los que empieza la aguja


def _ang_velo(v):
    """Ángulo de la aguja (grados, en el sentido del reloj desde arriba) para v km/h."""
    return -90 + 0.9 * v


def _en_velo(v, r):
    a = math.radians(_ang_velo(v))
    return (r * math.sin(a), r * math.cos(a))


def aguja(v0, v1, t=0.0, durf=None, dur=0.04, suave="suave"):
    """La aguja del velocímetro pasa de v0 a v1 km/h."""
    a = {"id": "aguja", "t": t, "girar": (0, 0.9 * (v1 - v0), 0), "suave": suave}
    a.update({"durf": durf} if durf is not None else {"dur": dur})
    return [a]
N_GPS = tuple(P_GPS.L(0, 0, 1)[i] - GPS[i] for i in range(3))        # hacia dónde mira la pantalla


def _volante(a, fuera=0.0):
    """Punto del aro del volante en el ángulo a (0 = a la derecha, 90 = arriba)."""
    a = math.radians(a)
    r = VOL_R
    v = (0.0, math.sin(VOL_INC), math.cos(VOL_INC))
    n = (0.0, -math.cos(VOL_INC), math.sin(VOL_INC))
    return (VOL[0] + r * math.cos(a), VOL[1] + r * math.sin(a) * v[1] + fuera * n[1],
            VOL[2] + r * math.sin(a) * v[2] + fuera * n[2])


def _asiento(x):
    c = CAR
    return [c.caja((x, -0.02, 0.5), (0.5, 0.52, 0.14), "tapiz"),
            c.caja((x, -0.32, 0.74), (0.48, 0.12, 0.5), "tapiz", (-6, 0, 0)),
            c.tubo((x - 0.06, -0.33, 0.98), (x - 0.06, -0.33, 1.06), 0.012, "acero"),
            c.tubo((x + 0.06, -0.33, 0.98), (x + 0.06, -0.33, 1.06), 0.012, "acero"),
            c.caja((x, -0.33, 1.14), (0.24, 0.09, 0.2), "tapiz")]


def _cuadro():
    """Cuadro de instrumentos: velocímetro con aguja, reloj digital y testigos."""
    m, p = P_VELO, []
    p.append(m.disco(0, 0, R_VELO + 0.006, "plastico2", None, 0))
    p.append(m.disco(0, 0, R_VELO, "reloj_fondo", 0.5, 1))
    for v in range(0, 201, 10):
        gordo = v % 40 == 0
        p.append(m.linea(_en_velo(v, R_VELO - (0.012 if gordo else 0.007)), _en_velo(v, R_VELO - 0.001),
                         0.004 if gordo else 0.002, "marca_velo", 2.0 if gordo else 1.2, 2))
    for v in range(0, 201, 40):
        x, y = _en_velo(v, R_VELO - 0.024)
        p.append(m.texto(str(v), x, y, 0.0125, AZUL_T, 2.2, 2))
    p.append(m.texto("km/h", 0, 0.022, 0.008, AZUL_T, 1.4, 2))
    p.append(m.disco(0, 0, 0.009, "plastico2", None, 4))
    aguja_ = [m.linea((0, 0), _en_velo(V_INICIAL, R_VELO - 0.014), 0.0045, "aguja", 4.0, 3)]
    p += grupo("aguja", aguja_, m.g(0, 0, 0.003))
    # reloj digital y, debajo, los testigos (luces de cruce encendidas; el intermitente va en un grupo aparte)
    r = P_RELOJ
    p += r.redondo(0, 0, 0.135, 0.056, 0.01, "reloj_fondo", 0.6, 1)
    p.append(r.disco(-0.04, -0.05, 0.008, "testigo", 1.6, 1))
    p.append(r.disco(-0.015, -0.05, 0.008, "ruta_azul", 1.2, 1))
    flecha = [r.rect(0.03, -0.05, 0.018, 0.008, "testigo", 3.0, 1)]
    for k in range(4):
        flecha.append(r.rect(0.041 + 0.003 * k, -0.05, 0.0032, 0.02 - 0.0045 * k, "testigo", 3.0, 1))
    p += aparcar(grupo("testigo_der", flecha, r.g(0, 0, 0)))
    return p


def _costuras(x):
    """Ribetes claros en el respaldo y el reposacabezas de un asiento delantero (por delante y por detrás)."""
    c, p = CAR, []
    for y0, signo in ((-0.32 + 0.066, 1), (-0.32 - 0.066, -1)):
        def pt(dx, z):
            return (x + dx, y0 + 0.105 * (z - 0.74), z)          # sigue la inclinación del respaldo
        esquinas = [pt(-0.2, 0.53), pt(0.2, 0.53), pt(0.2, 0.96), pt(-0.2, 0.96)]
        for a, b in zip(esquinas, esquinas[1:] + esquinas[:1]):
            p.append(c.tubo(a, b, 0.005, "costura"))
        for dx in (-0.08, 0.08):
            p.append(c.tubo(pt(dx, 0.55), pt(dx, 0.94), 0.004, "costura"))
        yh = -0.33 + signo * 0.048
        p.append(c.tubo((x - 0.09, yh, 1.14), (x + 0.09, yh, 1.14), 0.004, "costura"))
    for dx in (-0.08, 0.08):                                       # el cojín
        p.append(c.tubo((x + dx, -0.24, 0.573), (x + dx, 0.2, 0.573), 0.004, "costura"))
    return p


def _rejilla(x, z, ancho=0.1):
    """Salida de aire en la cara del salpicadero: marco y lamas."""
    c = CAR
    p = [c.caja((x, 0.546, z), (ancho, 0.012, 0.05), "gps_negro")]
    for k in range(4):
        p.append(c.caja((x, 0.538, z - 0.018 + 0.012 * k), (ancho - 0.012, 0.012, 0.004), "rejilla", (20, 0, 0)))
    return p


def _detalles():
    """Lo que hace que parezca un coche: salpicadero con forma, rejillas, radio, palanca, parasoles, cinturones..."""
    c, p = CAR, []
    # salpicadero: almohadilla de arriba con el borde redondeado, guantera, consola central
    p.append(c.caja((0, 0.79, 0.975), (1.56, 0.48, 0.03), "salpi_claro"))
    p.append(c.tubo((-0.78, 0.555, 0.965), (-0.62, 0.555, 0.965), 0.022, "salpi_claro"))
    p.append(c.tubo((-0.12, 0.555, 0.965), (0.78, 0.555, 0.965), 0.022, "salpi_claro"))
    p.append(c.caja((0.46, 0.546, 0.76), (0.42, 0.012, 0.17), "plastico2"))                # guantera
    p.append(c.caja((0.46, 0.538, 0.82), (0.08, 0.01, 0.012), "rejilla"))
    p.append(c.caja((0.0, 0.535, 0.76), (0.27, 0.03, 0.4), "plastico2"))                   # consola central
    p += _rejilla(-0.69, 0.9, 0.11) + _rejilla(0.69, 0.9, 0.11) + _rejilla(-0.068, 0.9, 0.105) + _rejilla(0.068, 0.9, 0.105)
    # radio: pantalla, dos ruedas y una fila de botones con luz
    radio = Plano(c, (0.0, 0.518, 0.8), 0, 90)
    p += radio.redondo(0, 0, 0.15, 0.05, 0.006, "reloj_fondo", 0.5, 0)
    p.append(radio.texto("FM  91.3", 0, 0, 0.017, AZUL_T, 1.4, 1))
    for sx in (-1, 1):
        p.append(c.cil((sx * 0.105, 0.512, 0.8), 0.017, 0.02, "rejilla", (90, 0, 0)))
    for k in range(5):
        p.append(radio.rect(-0.06 + 0.03 * k, -0.045, 0.02, 0.01, "boton", 1.0 if k != 2 else 2.5, 0))
    p.append(triangulo(radio.g(0, -0.075, 0.0005), S * 0.022, "rojo", "ninguna", radio.rot, alto=S * 0.0006, brillo=1.2))
    for sx in (-1, 1):
        p.append(c.cil((sx * 0.07, 0.512, 0.69), 0.02, 0.02, "rejilla", (90, 0, 0)))        # ruedas del aire
    # palanca de cambios, freno de mano y reposabrazos
    p.append(c.caja((0.0, 0.16, 0.635), (0.12, 0.18, 0.012), "rejilla"))
    p.append(c.bola((0.0, 0.16, 0.65), (0.075, 0.1, 0.05), "tapiz"))
    p.append(c.tubo((0.0, 0.16, 0.65), (0.0, 0.14, 0.77), 0.009, "acero"))
    p.append(c.bola((0.0, 0.138, 0.785), (0.05, 0.05, 0.055), "plastico2"))
    p.append(c.tubo((0.065, -0.12, 0.64), (0.065, 0.03, 0.7), 0.014, "plastico2"))
    p.append(c.bola((0.065, 0.03, 0.7), 0.03, "acero"))
    p.append(c.caja((0.0, -0.22, 0.665), (0.17, 0.3, 0.07), "tapiz"))
    p.append(c.tubo((0.0, -0.36, 0.702), (0.0, -0.08, 0.702), 0.004, "costura"))
    # volante: almohadilla del claxon y palancas de intermitente y limpias
    p.append(c.bola((VOL[0], VOL[1] - 0.012, VOL[2] + 0.006), (0.12, 0.04, 0.1), "plastico2"))
    p.append(c.tubo((-0.37, 0.5, 0.79), (-0.55, 0.475, 0.83), 0.008, "plastico2"))
    p.append(c.tubo((-0.37, 0.5, 0.79), (-0.19, 0.475, 0.83), 0.008, "plastico2"))
    # limpiaparabrisas apoyados en la base del cristal
    p.append(c.tubo((-0.6, 1.0, 0.995), (-0.05, 1.03, 0.99), 0.01, "gps_negro"))
    p.append(c.tubo((0.05, 1.0, 0.995), (0.6, 1.03, 0.99), 0.01, "gps_negro"))
    # techo: parasoles, plafón de la luz, asideros
    for sx in (-1, 1):
        p.append(c.caja((sx * 0.37, 0.37, 1.432), (0.36, 0.13, 0.016), "techo_claro"))
        p.append(c.tubo((sx * 0.7, -0.22, 1.39), (sx * 0.7, -0.06, 1.39), 0.009, "techo_claro"))
        p.append(c.tubo((sx * 0.7, -1.22, 1.39), (sx * 0.7, -1.06, 1.39), 0.009, "techo_claro"))
    p.append(c.caja((0, -0.45, 1.442), (0.18, 0.11, 0.008), "techo_claro"))
    # puertas: reposabrazos, manilla y altavoz
    for sx, ys in ((-1, (0.05, -1.0)), (1, (0.05,))):
        for y in ys:
            p.append(c.caja((sx * 0.755, y, 0.72), (0.05, 0.46, 0.05), "tapiz"))
            p.append(c.tubo((sx * 0.762, y + 0.12, 0.83), (sx * 0.762, y + 0.22, 0.83), 0.008, "acero"))
            p.append(c.cil((sx * 0.765, y + 0.3, 0.5), 0.07, 0.012, "rejilla", (0, 90, 0)))
            p.append(c.caja((sx * 0.775, y, 0.945), (0.03, 0.9, 0.014), "plastico2"))
    # asientos: ribetes; atrás, las tres plazas marcadas
    p += _costuras(-0.37) + _costuras(0.37)
    for dx in (-0.24, 0.24):
        p.append(c.tubo((dx, -1.478, 0.55), (dx, -1.535, 1.04), 0.005, "costura"))
        p.append(c.tubo((dx, -1.02, 0.573), (dx, -1.46, 0.573), 0.005, "costura"))
    p.append(c.tubo((-0.68, -1.535, 1.05), (0.68, -1.535, 1.05), 0.005, "costura"))
    for dx in (-0.48, 0.48):                                        # reposacabezas traseros
        p.append(c.caja((dx, -1.6, 1.15), (0.22, 0.08, 0.14), "tapiz"))
    # cinturón del copiloto, recogido en el montante
    p.append(c.tubo((0.755, -0.44, 1.32), (0.75, -0.42, 0.62), 0.011, "cinturon"))
    p.append(c.caja((0.75, -0.42, 0.95), (0.02, 0.035, 0.05), "acero"))
    return p


def _coche():
    c = CAR
    p = []
    # suelo, salpicadero y capó
    p.append(c.caja((0, -0.45, 0.27), (1.6, 3.1, 0.1), "plastico"))
    p.append(c.caja((0, 0.78, 0.80), (1.56, 0.46, 0.34), "plastico"))
    p.append(c.caja((0, 1.04, 0.5), (1.56, 0.06, 0.5), "plastico"))
    p.append(c.caja((-0.37, 0.66, 1.0), (0.5, 0.2, 0.22), "plastico"))                 # visera del cuadro
    p.append(c.caja((0.0, 0.2, 0.48), (0.2, 0.9, 0.3), "plastico"))                    # consola entre asientos
    p.append(c.caja((0, 1.78, 0.88), (1.5, 1.5, 0.08), "carroceria"))                  # capó
    # cuadro: reloj digital y dos esferas apagadas
    p += _cuadro()
    # volante: aro, radios, columna
    n = 20
    for k in range(n):
        p.append(c.tubo(_volante(360 * k / n), _volante(360 * (k + 1) / n), 0.016, "plastico"))
    for a in (0, 180, 270):
        p.append(c.tubo(VOL, _volante(a), 0.013, "plastico"))
    p.append(c.bola(VOL, (0.09, 0.05, 0.09), "plastico"))
    p.append(c.tubo(VOL, (-0.37, 0.66, 0.72), 0.03, "plastico"))
    # parabrisas: montantes; techo
    for sx in (-1, 1):
        p.append(c.tubo((sx * 0.76, 1.01, 0.97), (sx * 0.69, 0.45, 1.445), 0.035, "carroceria"))
        p.append(c.caja((sx * 0.72, -0.65, 1.44), (0.1, 2.2, 0.06), "carroceria"))
        p.append(c.caja((sx * 0.79, -0.47, 1.2), (0.06, 0.1, 0.5), "carroceria"))       # montante central
        p.append(c.tubo((sx * 0.79, -1.5, 0.95), (sx * 0.7, -1.76, 1.445), 0.04, "carroceria"))
    p.append(c.caja((0, -0.65, 1.47), (1.44, 2.2, 0.05), "techo_coche"))
    # laterales: izquierdo entero; derecho, puerta delantera y aleta trasera (la puerta trasera va aparte)
    p.append(c.caja((-0.8, -0.47, 0.625), (0.06, 2.96, 0.65), "carroceria"))
    p.append(c.caja((0.8, 0.255, 0.625), (0.06, 1.51, 0.65), "carroceria"))
    p.append(c.caja((0.8, -1.7, 0.625), (0.06, 0.5, 0.65), "carroceria"))
    p += grupo("puerta_td", [c.caja((0.8, -0.975, 0.625), (0.06, 0.95, 0.65), "carroceria"),
                             c.caja((0.765, -0.975, 0.7), (0.02, 0.8, 0.4), "tapiz"),
                             c.caja((0.8, -1.43, 1.19), (0.05, 0.05, 0.5), "carroceria")], c.P((0.8, -0.5, 0.6)))
    # asientos
    p += _asiento(-0.37) + _asiento(0.37)
    p.append(c.caja((0, -1.25, 0.5), (1.44, 0.5, 0.14), "tapiz"))
    p.append(c.caja((0, -1.55, 0.78), (1.44, 0.12, 0.6), "tapiz", (-8, 0, 0)))
    p.append(c.caja((0, -1.8, 0.99), (1.5, 0.38, 0.05), "plastico"))                    # bandeja trasera
    p.append(c.caja((0, -1.98, 0.62), (1.6, 0.06, 0.7), "carroceria"))
    p.append(c.caja((0, -2.25, 0.9), (1.5, 0.55, 0.1), "carroceria"))                   # maletero
    # retrovisor: carcasa y pie
    p.append(cubo(P_ESPEJO.g(0, 0, -0.012), (S * 0.27, S * 0.085, S * 0.02), "plastico", "ninguna", P_ESPEJO.rot))
    p.append(c.tubo((0.0, 0.53, 1.39), (0.0, 0.5, 1.45), 0.012, "plastico"))
    # navegador: cuerpo y soporte
    p.append(cubo(P_GPS.g(0, 0, -0.008), (S * 0.122, S * 0.202, S * 0.014), "gps_negro", "ninguna", P_GPS.rot))
    p.append(c.tubo((0.0, 0.68, 0.97), P_GPS.L(0, -0.02, -0.02), 0.012, "plastico"))
    p.append(c.cil((0.0, 0.68, 0.975), 0.035, 0.012, "plastico"))
    # pedales y alfombrilla
    p.append(c.caja((-0.33, 0.62, 0.325), (0.5, 0.7, 0.012), "tapiz"))
    p.append(c.caja((-0.33, 0.8, 0.47), (0.12, 0.025, 0.075), "pedal", (-25, 0, 0)))    # freno
    p.append(c.tubo((-0.33, 0.81, 0.48), (-0.33, 0.93, 0.62), 0.012, "acero"))
    p.append(c.caja((-0.15, 0.82, 0.45), (0.06, 0.025, 0.15), "pedal", (-25, 0, 0)))    # acelerador
    # luces fijas: el cuadro (azulada), los pies y los faros
    p.append(c.luz((-0.3, 0.42, 1.12), (0.4, 0.55, 1.0), 26, 0.04))
    p.append(c.luz((-0.5, 0.5, 0.58), (0.4, 0.55, 1.0), 40, 0.03))
    for sx in (-1, 1):
        p.append(c.luz((sx * 0.55, 2.5, 0.65), (1.0, 0.93, 0.8), 30000, 0.06, clase="SPOT", rot=(84, 0, 0),
                       apertura=75))
    return p


def _tu():
    """Tú: las manos al volante (siempre) y el cuerpo (solo en los planos desde atrás)."""
    c = CAR
    manos = []
    for sx, a in ((-1, 148), (1, 32)):
        m = _volante(a, 0.03)
        codo = (-0.37 + sx * 0.27, 0.12, 0.8)
        manos.append(c.bola(m, (0.085, 0.1, 0.075), "piel", brillo=0.04))
        manos.append(c.tubo(_volante(a - sx * 14, 0.035), _volante(a - sx * 14, 0.075), 0.014, "piel", brillo=0.04))  # pulgar
        manos.append(c.tubo(m, codo, 0.042, "chaqueta"))
        manos.append(c.bola(codo, 0.1, "chaqueta"))
    cuerpo = [c.caja((-0.37, -0.14, 0.78), (0.42, 0.22, 0.5), "chaqueta"),
              c.tubo((-0.37, -0.1, 1.0), (-0.37, -0.08, 1.12), 0.05, "piel"),
              c.bola((-0.37, -0.07, 1.2), (0.21, 0.23, 0.24), "piel", brillo=0.03),
              c.bola((-0.37, -0.1, 1.235), (0.225, 0.22, 0.2), "pelo_tu"),
              c.bola((-0.37, -0.15, 1.19), (0.215, 0.14, 0.2), "pelo_tu"),
              c.bola((-0.37, -0.12, 1.04), (0.3, 0.2, 0.12), "chaqueta"),                 # cuello de la chaqueta
              c.tubo((-0.75, -0.44, 1.32), (-0.5, -0.2, 1.06), 0.012, "cinturon"),        # tu cinturón
              # una luz fría muy suave, solo cuando se te ve desde atrás: recorta tu cabeza y tus hombros
              c.luz((-0.05, -0.3, 1.38), (0.5, 0.65, 1.0), 26, 0.04)]
    for sx in (-1, 1):
        hombro = (-0.37 + sx * 0.2, -0.1, 1.0)
        cuerpo.append(c.bola(hombro, 0.15, "chaqueta"))
        cuerpo.append(c.tubo(hombro, (-0.37 + sx * 0.27, 0.12, 0.8), 0.05, "chaqueta"))
    # la pierna derecha: en el acelerador; en la opción A pasa al freno
    pie = [c.caja((-0.15, 0.7, 0.4), (0.1, 0.27, 0.085), "zapato", (-28, 0, 0)),
           c.tubo((-0.15, 0.6, 0.42), (-0.2, 0.3, 0.66), 0.055, "vaquero"),
           c.bola((-0.2, 0.3, 0.66), 0.13, "vaquero")]
    return (grupo("tu_manos", manos, c.P(VOL)) + aparcar(grupo("tu_cuerpo", cuerpo, c.P(OJO)))
            + grupo("pie", pie, c.P((-0.15, 0.7, 0.4))))


# --- El pasajero ---------------------------------------------------------------
X_PAS = 0.35                              # se sienta atrás a la derecha


def _pasajero():
    """Sentado atrás: un bulto negro con capucha; donde iría la cara, solo sombra."""
    c, x = CAR, X_PAS
    L = [c.caja((x, -1.36, 0.86), (0.46, 0.24, 0.58), "capucha", (-8, 0, 0)),
         c.bola((x, -1.4, 1.12), (0.36, 0.26, 0.3), "capucha"),
         c.bola((x, -1.32, 1.25), (0.3, 0.32, 0.36), "capucha"),
         c.bola((x, -1.21, 1.235), (0.2, 0.12, 0.25), "vacio")]
    for sx in (-1, 1):
        L.append(c.bola((x + sx * 0.2, -1.36, 1.07), 0.2, "capucha"))
        L.append(c.tubo((x + sx * 0.22, -1.36, 1.05), (x + sx * 0.2, -1.15, 0.66), 0.06, "capucha"))
        L.append(c.tubo((x + sx * 0.1, -1.3, 0.6), (x + sx * 0.11, -0.92, 0.6), 0.075, "capucha"))
        L.append(c.tubo((x + sx * 0.11, -0.92, 0.6), (x + sx * 0.11, -0.88, 0.33), 0.065, "capucha"))
    return grupo("pasajero", L, c.P((x, -1.25, 0.5)))


def _autoestopista(bx, by):
    """De pie en el arcén, de cara al coche que llega, con el brazo extendido y el pulgar arriba."""
    c = CAR
    L = [c.caja((bx, by, 0.8), (0.44, 0.26, 0.62), "capucha"),
         c.caja((bx, by, 1.27), (0.5, 0.28, 0.46), "capucha"),
         c.bola((bx, by + 0.04, 1.52), (0.36, 0.26, 0.3), "capucha"),
         c.bola((bx, by - 0.02, 1.66), (0.3, 0.32, 0.36), "capucha"),
         c.bola((bx, by - 0.13, 1.645), (0.2, 0.12, 0.25), "vacio")]
    for sx in (-1, 1):
        L.append(c.tubo((bx + sx * 0.09, by, 0.0), (bx + sx * 0.09, by, 0.6), 0.07, "capucha"))
        L.append(c.bola((bx + sx * 0.25, by, 1.42), 0.2, "capucha"))
    L.append(c.tubo((bx + 0.28, by, 1.4), (bx + 0.3, by, 0.85), 0.055, "capucha"))
    mano = (bx - 0.82, by - 0.05, 1.36)
    L.append(c.tubo((bx - 0.27, by, 1.42), mano, 0.055, "capucha"))
    L.append(c.bola(mano, (0.11, 0.1, 0.1), "palida", brillo=0.12))
    L.append(c.tubo(mano, (mano[0], mano[1], mano[2] + 0.11), 0.02, "palida", brillo=0.12))
    return grupo("autoestop", L, c.P((bx, by, 0)))


def _mano(punta, atras, codo, id, dedos_abiertos=False):
    """Una mano pálida que sale de una manga negra. `punta` = yema del índice; `atras` = dirección
    (unitaria) de la yema hacia la muñeca; `codo` = por dónde sigue la manga."""
    c = CAR

    def en(d, lado=0.0, sube=0.0):
        ux, uy = -atras[1], atras[0]                       # de lado (horizontal)
        n = math.hypot(ux, uy) or 1.0
        return (punta[0] + atras[0] * d + lado * ux / n, punta[1] + atras[1] * d + lado * uy / n,
                punta[2] + atras[2] * d + sube)

    b = 0.35
    L = [c.tubo(en(0), en(0.085), 0.0095, "palida", brillo=b),                      # índice
         c.bola(en(0.135), (0.085, 0.105, 0.04), "palida", brillo=b),               # palma
         c.tubo(en(0.17), en(0.21), 0.03, "palida", brillo=b),                      # muñeca
         c.tubo(en(0.2), codo, 0.045, "capucha"), c.bola(en(0.2), 0.095, "capucha")]
    for k, lado in enumerate((-0.022, -0.042, -0.06)):                              # los otros dedos
        largo = 0.075 if dedos_abiertos else 0.03
        L.append(c.tubo(en(0.09, lado), en(0.09 - largo, lado, 0.0 if dedos_abiertos else -0.02), 0.009,
                        "palida", brillo=b))
    L.append(c.tubo(en(0.12, 0.035), en(0.075, 0.05, -0.01), 0.011, "palida", brillo=b))   # pulgar
    return grupo(id, L, c.P(punta))


def _un(v):
    n = math.sqrt(sum(x * x for x in v))
    return tuple(x / n for x in v)


ATRAS_GPS = _un((0.25, -0.95, -0.12))
PUNTA_GPS = (0.05, 0.408, 1.066)                         # a un palmo de la pantalla, sin tocarla
ATRAS_HOMBRO = _un((0.05, -0.95, 0.3))
PUNTA_HOMBRO = (-0.19, 0.02, 1.05)                         # los dedos caen por delante de tu hombro derecho
RETRASO = 0.3                                            # desde dónde entra la mano (metros hacia atrás)


def _manos_pasajero():
    g = _mano(PUNTA_GPS, ATRAS_GPS, (0.2, -0.3, 0.97), "mano_gps")
    h = _mano(PUNTA_HOMBRO, ATRAS_HOMBRO, (-0.14, -0.72, 0.9), "mano_hombro", dedos_abiertos=True)
    for piezas, atras in ((g, ATRAS_GPS), (h, ATRAS_HOMBRO)):          # esperan un poco más atrás
        for p in piezas:
            for campo in ("pos", "pivote"):
                p[campo] = [p[campo][i] + S * RETRASO * atras[i] for i in range(3)]
    return aparcar(g) + aparcar(h)


def _entra(id, atras, t, dur=0.9):
    """La mano aparece y avanza hasta su sitio."""
    return traer(id, t=t) + [{"id": id, "t": t + 0.03, "dur": dur, "suave": "suave",
                              "mover": tuple(-S * RETRASO * a for a in atras)}]


# --- Pantallas del navegador ------------------------------------------------------
PW, PH = 0.108, 0.186                    # la pantalla
# Navegador genérico con aspecto de app moderna (sin marca, logo ni personaje): mapa oscuro a vista de
# pájaro, ruta de color, tu flecha en el centro, aviso grande arriba y barra de llegada abajo.
COCHE_MAPA = (0.0, -0.028)               # tu flecha en el mapa


def _hora(hora):
    return [P_GPS.texto(hora, -0.04, 0.0865, 0.0078, BLANCO_T, 1.6, 4),
            P_GPS.rect(0.04, 0.0865, 0.011, 0.005, "blanco", 1.2, 4)]


def _mapa(calles=True):
    """El mapa: fondo oscuro y, si hay calles, una trama de barrio con un parque y un río."""
    m = P_GPS
    p = [m.rect(0, 0, PW, PH, "mapa" if calles else "mapa_vacio", 0.9)]
    if not calles:
        return p
    p.append(m.rect(-0.033, 0.012, 0.03, 0.024, "parque", 0.9, 1))
    p.append(m.linea((0.054, 0.03), (0.02, -0.05), 0.008, "agua_mapa", 1.0, 1))
    for a, b, g in (((-0.054, 0.034), (0.054, 0.022), 0.004), ((-0.054, -0.004), (0.054, -0.014), 0.004),
                    ((-0.054, -0.04), (0.054, -0.046), 0.004), ((-0.03, 0.05), (-0.022, -0.05), 0.004),
                    ((0.03, 0.05), (0.036, -0.05), 0.004), ((-0.054, 0.02), (-0.01, -0.05), 0.003),
                    ((0.0, 0.05), (0.0, -0.05), 0.0065)):
        p.append(m.linea(a, b, g, "calle_gorda" if g > 0.005 else "calle", 1.0, 2))
    return p


def _yo(color="ruta_cian"):
    """Tu posición: un círculo de color con la flecha blanca."""
    m, (x, y) = P_GPS, COCHE_MAPA
    return [m.disco(x, y, 0.0105, color, 1.6, 5), m.punta(x, y + 0.001, 0.013, "blanco", 2.6, 6)]


def _ruta(puntos, color, grosor=0.0065):
    m, p = P_GPS, []
    for a, b in zip(puntos, puntos[1:]):
        p.append(m.linea(a, b, grosor, color, 2.2, 3))
        p.append(m.disco(b[0], b[1], grosor / 2, color, 2.2, 3))
    return p


def _cartel(color, alto, y=None):
    """El aviso de arriba: un cartel de color con las esquinas redondeadas."""
    y = 0.079 - alto / 2 if y is None else y
    return P_GPS.redondo(0, y, 0.1, alto, 0.009, color, 1.1, 7), y


def _flecha_recta(dx, dy, tam):
    m = P_GPS
    return [m.rect(dx, dy - tam * 0.2, tam * 0.24, tam * 0.6, "blanco", 2.6, 8), m.punta(dx, dy + tam * 0.27, tam * 0.6, "blanco", 2.6, 8)]


def _flecha_der(dx, dy, tam):
    """Flecha de «gire a la derecha»: sube y dobla (la punta, hecha de tiras)."""
    m, c, b = P_GPS, "blanco", 2.6
    p = [m.rect(dx - tam * 0.3, dy - tam * 0.2, tam * 0.2, tam * 0.75, c, b, 8),
         m.rect(dx - tam * 0.05, dy + tam * 0.175, tam * 0.5, tam * 0.2, c, b, 8)]
    for k in range(6):
        p.append(m.rect(dx + tam * (0.22 + 0.055 * k), dy + tam * 0.175, tam * 0.06, tam * (0.56 - 0.095 * k), c, b, 8))
    return p


def _barra_abajo(alto):
    return P_GPS.redondo(0, -0.089 + alto / 2, 0.104, alto, 0.008, "barra_gps", 0.9, 7)


def _pantalla_casa():
    m = P_GPS
    p = _mapa() + _hora("2:41")
    p += _ruta([COCHE_MAPA, (0.0, 0.012), (0.03, 0.024)], "ruta_cian") + _yo()
    cartel, y = _cartel("ban_azul", 0.046)
    p += cartel + _flecha_recta(-0.034, y, 0.03)
    p += [m.texto("DESTINO:", 0.012, y + 0.013, 0.0085, BLANCO_T, 1.8, 8),
          m.texto("CASA", 0.012, y - 0.006, 0.023, BLANCO_T, 2.6, 8)]
    p += _barra_abajo(0.034)
    p += [m.texto("3:20", -0.027, -0.072, 0.017, BLANCO_T, 2.4, 8),
          m.texto("42 km", 0.026, -0.066, 0.0095, AZUL_T, 1.8, 8),
          m.texto("39 min", 0.026, -0.078, 0.0095, AZUL_T, 1.8, 8)]
    return grupo("gps_casa", p, CAR.P(GPS))


def _pantalla_estatica():
    m = P_GPS
    r = random.Random(7)
    p = [m.rect(0, 0, PW, PH, "estatica_b", 0.8, 10)]
    y = -PH / 2
    while y < PH / 2 - 0.004:
        h = r.uniform(0.002, 0.009)
        if r.random() < 0.6:
            w = r.uniform(0.3, 1.0) * PW
            p.append(m.rect(r.uniform(-1, 1) * (PW - w) / 2, y + h / 2, w, h,
                            "estatica_a" if r.random() < 0.6 else "gps_negro", r.uniform(0.6, 1.6), 11))
        y += h + r.uniform(0.0, 0.004)
    return aparcar(grupo("gps_estatica", p, CAR.P(GPS)))


def _pantalla_nueva():
    """«NUEVA RUTA»: el mapa se queda sin calles; solo una línea hacia un punto rojo."""
    m = P_GPS
    p = _mapa(calles=False) + _hora("2:41")
    p += _ruta([COCHE_MAPA, (0.0, -0.012)], "ruta_violeta") + _yo("ruta_violeta")
    p.append(m.disco(0, -0.006, 0.0085, "punto_rojo", 3.2, 5))
    cartel, y = _cartel("ban_ambar", 0.03)
    p += cartel + [m.texto("NUEVA RUTA", 0, y, 0.0145, BLANCO_T, 2.8, 8)]
    p += m.redondo(0, 0.027, 0.1, 0.036, 0.008, "pastilla", 0.9, 7)
    p += [m.texto("DESTINO:", 0, 0.037, 0.008, AMBAR_T, 1.8, 8),
          m.texto("SIN NOMBRE", 0, 0.021, 0.0145, BLANCO_T, 2.6, 8)]
    p += _barra_abajo(0.03)
    p.append(m.texto("LLEGADA 3:00", 0, -0.074, 0.013, BLANCO_T, 2.4, 8))
    return aparcar(grupo("gps_nueva", p, CAR.P(GPS)))


def _pantalla_gire():
    """«GIRE A LA DERECHA»: la autopista y un único camino que sale a la derecha."""
    m = P_GPS
    p = [m.rect(0, 0, PW, PH, "mapa", 0.9), m.linea((0.0, 0.05), (0.0, -0.05), 0.0075, "calle_gorda", 1.0, 2),
         m.linea((0.0, 0.0), (0.054, 0.006), 0.004, "calle", 1.0, 2)] + _hora("2:52")
    p += _ruta([COCHE_MAPA, (0.0, 0.0), (0.05, 0.0055)], "ruta_violeta") + _yo("ruta_violeta")
    cartel, y = _cartel("ban_verde", 0.048)
    p += cartel + _flecha_der(-0.033, y + 0.005, 0.03)
    p += [m.texto("200 m", -0.034, y - 0.017, 0.0085, BLANCO_T, 2.0, 8),
          m.texto("GIRE A LA", 0.014, y + 0.011, 0.0105, BLANCO_T, 2.2, 8),
          m.texto("DERECHA", 0.014, y - 0.007, 0.0135, BLANCO_T, 2.6, 8)]
    p += _barra_abajo(0.03)
    p.append(m.texto("LLEGADA 3:00", 0, -0.074, 0.013, BLANCO_T, 2.4, 8))
    return aparcar(grupo("gps_gire", p, CAR.P(GPS)))


def _pantalla_recto():
    """«SIGA RECTO»: una línea hacia un punto rojo en mitad de la nada. La distancia va en grupos aparte."""
    m = P_GPS
    p = _mapa(calles=False) + _hora("2:58")
    p += _ruta([COCHE_MAPA, (0.0, 0.018)], "ruta_violeta") + _yo("ruta_violeta")
    p.append(m.disco(0, 0.022, 0.0095, "punto_rojo", 3.5, 5))
    cartel, y = _cartel("ban_verde", 0.034)
    p += cartel + _flecha_recta(-0.036, y, 0.026)
    p.append(m.texto("SIGA RECTO", 0.01, y, 0.0128, BLANCO_T, 2.6, 8))
    p += _barra_abajo(0.05)
    p.append(m.texto("LLEGADA 3:00", 0, -0.079, 0.0105, AZUL_T, 2.0, 8))
    d20 = [m.texto("2 KM", 0, -0.056, 0.024, BLANCO_T, 2.8, 8)]
    d19 = [m.texto("1,9 KM", 0, -0.056, 0.024, BLANCO_T, 2.8, 8)]
    return (aparcar(grupo("gps_recto", p, CAR.P(GPS))) + aparcar(grupo("gps_d20", d20, CAR.P(GPS)))
            + aparcar(grupo("gps_d19", d19, CAR.P(GPS))))


def _luces_gps():
    pos = P_GPS.L(0, 0, 0.07)
    azul = grupo("luz_gps_azul", [CAR.luz(pos, (0.35, 0.55, 1.0), 9, 0.03)], CAR.P(GPS))
    verde = grupo("luz_gps_verde", [CAR.luz(pos, (0.3, 1.0, 0.5), 9, 0.03)], CAR.P(GPS))
    fuerte = grupo("luz_verde_fuerte", [CAR.luz((-0.05, 0.45, 1.2), (0.25, 1.0, 0.45), 130, 0.05)], CAR.P(GPS))
    return azul + aparcar(verde) + aparcar(fuerte)


def _relojes():
    a = grupo("reloj_240", [P_RELOJ.texto("2:40", 0, 0, 0.038, AZUL_T, 2.2)], CAR.P(OJO))
    b = grupo("reloj_258", [P_RELOJ.texto("2:58", 0, 0, 0.038, AZUL_T, 2.2)], CAR.P(OJO))
    return a + aparcar(b)


def _retrovisor():
    """El «reflejo»: el asiento de atrás y la luna trasera pintados en el espejo. La silueta va aparte."""
    m = P_ESPEJO
    p = [m.rect(0, 0, 0.25, 0.07, "reflejo_techo", 0.3),
         m.rect(0, 0.008, 0.19, 0.036, "reflejo_niebla", 0.7, 1),
         m.rect(0, -0.023, 0.25, 0.026, "reflejo_asiento", 0.5, 2)]
    for sx in (-1, 1):
        p.append(m.rect(sx * 0.07, -0.006, 0.04, 0.016, "reflejo_asiento", 0.5, 2))
    s = [m.disco(0.045, 0.006, 0.0155, "vacio", None, 4),
         m.rect(0.045, -0.015, 0.058, 0.03, "vacio", None, 4),
         m.disco(0.022, -0.006, 0.012, "vacio", None, 4), m.disco(0.068, -0.006, 0.012, "vacio", None, 4)]
    return p + aparcar(grupo("reflejo_pasajero", s, CAR.P(ESPEJO)))


def _cortesia():
    c = CAR
    p = [c.caja((0, -0.45, 1.44), (0.12, 0.07, 0.012), "farol", brillo=4.0),
         c.luz((0, -0.5, 1.36), (1.0, 0.85, 0.62), 75, 0.04)]
    return aparcar(grupo("cortesia", p, c.P((0, -0.45, 1.44))))


# =============================================================================
# EL MUNDO QUE PASA: la autopista (mundoA) y el camino de tierra (mundoB)
# =============================================================================
PINOS = ["nature-kit/tree-pinetalla", "nature-kit/tree-pinetallb", "nature-kit/tree-pinetallc",
         "nature-kit/tree-pinetalld", "nature-kit/tree-pinedefaulta", "nature-kit/tree-pinedefaultb",
         "nature-kit/tree-pinerounda", "nature-kit/tree-pineroundc"]

Y_FAROLA = 152.5                          # la única encendida (metros por delante del coche al empezar)
Y_PARADA = 150.9                          # lo que avanza el coche hasta parar
X_ARCEN, Y_AUTOESTOP = 2.6, Y_PARADA - 0.75


def _pino(esp, x, y, r, **k):
    return esp.modelo(r.choice(PINOS), (x, y, 0), alto=r.uniform(8, 15), rumbo=r.uniform(0, 360), **k)


def _farola(esp, y, encendida):
    p = [esp.cil((3.9, y, 3.5), 0.09, 7.0, "acero"),
         esp.tubo((3.9, y, 6.95), (2.5, y, 7.25), 0.07, "acero"),
         esp.caja((2.4, y, 7.22), (0.75, 0.32, 0.14), "acero")]
    if encendida:
        p.append(esp.caja((2.4, y, 7.13), (0.6, 0.24, 0.05), "farol", brillo=9.0))
        p.append(esp.luz((2.4, y, 7.0), (1.0, 0.55, 0.2), 300000, 0.3, clase="SPOT", rot=(0, 0, 0), apertura=100))
    return p


def _autopista(esp, y0, y1, r, hueco=None, farolas=(), encendida=None, paso=3.6):
    """Dos carriles (tú vas por el derecho, centrado en x = 0), arcén, guardarraíl y bosque."""
    L, ym = y1 - y0, (y0 + y1) / 2
    p = [esp.caja((0, ym, -0.1), (260, L, 0.1), "bosque"),
         esp.caja((-1.65, ym, -0.03), (10.2, L, 0.1), "asfalto"),
         esp.caja((1.75, ym, 0.022), (0.14, L, 0.005), "linea"),
         esp.caja((-5.25, ym, 0.022), (0.14, L, 0.005), "linea")]
    y = y0 + 2
    while y < y1:                                         # línea discontinua entre carriles
        p.append(esp.caja((-1.75, y, 0.022), (0.14, 3.0, 0.005), "linea"))
        y += 9.0
    for x in (3.5, -6.9):                                 # guardarraíl
        tramos = [(y0, y1)]
        if hueco and x > 0:
            tramos = [(y0, hueco[0]), (hueco[1], y1)]
        for a, b in tramos:
            p.append(esp.caja((x, (a + b) / 2, 0.62), (0.06, b - a, 0.3), "acero"))
            y = a + 1
            while y < b:
                p.append(esp.caja((x, y, 0.38), (0.1, 0.1, 0.76), "acero"))
                y += 4.0
    for y in farolas:
        p += _farola(esp, y, y == encendida)
    y = y0
    while y < y1:                                         # bosque a los dos lados
        for lado in (-1, 1):
            borde = 4.6 if lado > 0 else -8.0
            for k in range(2):
                x = borde + lado * (r.uniform(0, 2.5) + 5.5 * k + r.uniform(0, 3) * k)
                yy = y + r.uniform(-1.5, 1.5)
                if hueco and x > 0 and hueco[0] - 2.5 < yy < hueco[1] + 2.5:
                    continue
                if any(abs(yy - f) < 1.6 for f in farolas) and 3 < x < 5.5:
                    continue
                p.append(_pino(esp, x, yy, r))
        y += paso
    return p


def _mundo_a():
    r = random.Random(11)
    p = _autopista(CAR, -30, 310, r, farolas=(2.5, 52.5, 102.5, Y_FAROLA, 202.5), encendida=Y_FAROLA)
    return grupo("mundoA", p, CAR.P((0, 0, 0)))


def _mundo_b():
    """Camino de tierra entre árboles muy juntos."""
    c, r = CAR, random.Random(23)
    y0, y1 = -30, 330
    L, ym = y1 - y0, (y0 + y1) / 2
    p = [c.caja((0, ym, -0.1), (260, L, 0.1), "bosque"),
         c.caja((0, ym, -0.03), (3.3, L, 0.1), "tierra")]
    for sx in (-1, 1):
        p.append(c.caja((sx * 0.75, ym, 0.022), (0.4, L, 0.005), "rodada"))
    y = y0
    while y < y1:
        for lado in (-1, 1):
            p.append(_pino(c, lado * r.uniform(2.5, 4.2), y + r.uniform(-1, 1), r))
            p.append(_pino(c, lado * r.uniform(5.5, 9.5), y + r.uniform(-1.5, 1.5), r))
            if r.random() < 0.5:
                p.append(_pino(c, lado * r.uniform(10, 16), y + r.uniform(-1.5, 1.5), r))
        y += 3.2
    return aparcar(grupo("mundoB", p, c.P((0, 0, 0))))


Y_OJOS = 30.0


def _ojos():
    """Luces quietas en la niebla, a la altura de unos ojos."""
    c, p = CAR, []
    for x, z, dy in ((-3.6, 1.62, 3), (-1.5, 1.55, 0), (0.3, 1.7, 5), (2.1, 1.58, 1.5), (4.2, 1.66, 4)):
        p.append(c.bola((x, Y_OJOS + dy, z), 0.3, "ojo_luz", brillo=20.0))
    return aparcar(grupo("ojos", p, c.P((0, Y_OJOS, 1.6))))


# =============================================================================
# EXTERIOR: el desvío (escena 6b)
# =============================================================================
Y_DESVIO = 10.0
COCHE_EXT = (0.0, -2.0)
CAM_EXT = (-13.0, 6.0, 8.0)                 # al otro lado de la autopista, mirando camino adentro


def _exterior():
    e, r = EXT, random.Random(31)
    p = _autopista(e, -70, 110, r, hueco=(Y_DESVIO - 3.2, Y_DESVIO + 3.2), paso=4.2)
    p.append(e.caja((48, Y_DESVIO, -0.02), (90, 3.4, 0.1), "tierra"))
    for sy in (-1, 1):
        p.append(e.caja((48, Y_DESVIO + sy * 0.75, 0.035), (90, 0.4, 0.005), "rodada"))
    # el bosque de la derecha se abre solo para el camino: quita los pinos que lo pisan
    p = [q for q in p if not (q["tipo"] == "modelo" and q["pos"][0] > e.P((3.4, 0, 0))[0]
                              and abs(q["pos"][1] - e.P((0, Y_DESVIO, 0))[1]) < 2.6 * e.e)]
    # ni alrededor de la cámara, que mira desde el otro lado de la autopista
    p = [q for q in p if not (q["tipo"] == "modelo" and q["pos"][0] < e.P((-6, 0, 0))[0]
                              and abs(q["pos"][1] - e.P((0, CAM_EXT[1] + 2, 0))[1]) < 10 * e.e)]
    for x in range(8, 90, 4):                               # y lo cierra a los lados
        for sy in (-1, 1):
            p.append(_pino(e, x + r.uniform(-1, 1), Y_DESVIO + sy * r.uniform(3.0, 4.6), r))
    x, y = COCHE_EXT
    coche = [e.modelo("car-kit/sedan", (x, y, 0), largo=4.4, rumbo=180),
             e.caja((x - 0.6, y + 2.2, 0.62), (0.4, 0.08, 0.16), "farol", brillo=9.0),
             e.caja((x + 0.6, y + 2.2, 0.62), (0.4, 0.08, 0.16), "farol", brillo=9.0),
             e.caja((x - 0.62, y - 2.2, 0.7), (0.4, 0.08, 0.14), "ventana_roja", brillo=7.0),
             e.caja((x + 0.62, y - 2.2, 0.7), (0.4, 0.08, 0.14), "ventana_roja", brillo=7.0),
             e.luz((x, y + 2.5, 0.75), (1.0, 0.93, 0.8), 14000, 0.2, clase="SPOT", rot=(82, 0, 0), apertura=75),
             e.luz((x, y - 2.6, 0.7), (1.0, 0.1, 0.05), 120, 0.2)]
    return p + grupo("coche_ext", coche, e.P((x, y, 0)))


def _pasajero_fuera():
    """El pasajero espera aparcado, un metro fuera de la puerta trasera derecha."""
    p = _pasajero()
    for q in p:
        for campo in ("pos", "pivote"):
            q[campo] = [q[campo][0] + S * FUERA, q[campo][1], q[campo][2]]
    return aparcar(p)


FUERA = 1.05

ESCENARIO = (_coche() + _detalles() + _tu() + _pasajero_fuera() + _manos_pasajero() + _autoestopista(X_ARCEN, Y_AUTOESTOP)
             + _pantalla_casa() + _pantalla_estatica() + _pantalla_nueva() + _pantalla_gire() + _pantalla_recto()
             + _luces_gps() + _relojes() + _retrovisor() + _cortesia()
             + _mundo_a() + _mundo_b() + _ojos() + _exterior())


# =============================================================================
# SONIDOS propios de esta historia (sintetizados). Se registran en sonido.py al cargar la
# estructura desde pipeline.py; dentro de Blender no hace falta (allí no se genera audio).
# =============================================================================
FREC = 44100


def _filtra(muestras, a):
    """Pasa-bajos de un polo: a pequeño = más apagado."""
    out, y = [], 0.0
    for v in muestras:
        y += a * (v - y)
        out.append(y)
    return out


def _norma(muestras, pico=1.0):
    m = max((abs(v) for v in muestras), default=0.0) or 1.0
    return [v * pico / m for v in muestras]


def _s_motor(r):
    """El motor oído desde dentro: un ronroneo grave y parejo (3,6 s, con entrada y salida suaves)."""
    n = int(3.6 * FREC)
    out = []
    for i in range(n):
        t = i / FREC
        v = (0.6 * math.sin(2 * math.pi * 46 * t) + 0.3 * math.sin(2 * math.pi * 92 * t + 0.5 * math.sin(2 * math.pi * 7 * t))
             + 0.15 * math.sin(2 * math.pi * 138 * t)) * (0.85 + 0.15 * math.sin(2 * math.pi * 11.5 * t))
        out.append((v + 0.1 * r.uniform(-1, 1)) * min(1, t / 0.4) * min(1, (3.6 - t) / 0.9))
    return _norma(_filtra(out, 0.12))


def _s_puerta_coche(r):
    """Una puerta de coche: el golpe sordo de la chapa y el clic del cierre."""
    n = int(0.5 * FREC)
    out, fase = [], 0.0
    for i in range(n):
        t = i / FREC
        fase += 2 * math.pi * (60 + 50 * math.exp(-t * 40)) / FREC
        v = math.sin(fase) * math.exp(-t * 14) + 0.6 * r.uniform(-1, 1) * math.exp(-t * 60)
        if t > 0.09:
            v += 0.5 * r.uniform(-1, 1) * math.exp(-(t - 0.09) * 200)
        out.append(v)
    return _norma(_filtra(out, 0.25))


def _s_intermitente(r):
    """El intermitente: tic, tac, tic, tac."""
    n = int(1.5 * FREC)
    out = [0.0] * n
    for k in range(4):
        i0, f = int(k * 0.38 * FREC), (2100 if k % 2 == 0 else 1500)
        for i in range(int(0.06 * FREC)):
            t = i / FREC
            out[i0 + i] += (math.sin(2 * math.pi * f * t) + 0.3 * r.uniform(-1, 1)) * math.exp(-t * 90)
    return _norma(out)


def _s_grava(r):
    """Ruedas sobre grava y tierra: un crujido irregular (2,4 s)."""
    n = int(2.4 * FREC)
    out, nivel = [], 0.3
    for i in range(n):
        t = i / FREC
        if r.random() < 0.004:
            nivel = r.uniform(0.3, 1.0)
        nivel *= 0.9988
        out.append(r.uniform(-1, 1) * nivel * min(1, t / 0.25) * min(1, (2.4 - t) / 0.6))
    alto, bajo = _filtra(out, 0.35), _filtra(out, 0.03)
    return _norma([a - b for a, b in zip(alto, bajo)])


def _s_pitido_gps(r):
    """El aviso del navegador: dos tonos cortos."""
    out = []
    for f, dur, pausa in ((988, 0.14, 0.04), (1319, 0.18, 0.0)):
        n = int(dur * FREC)
        for i in range(n):
            t = i / FREC
            out.append((math.sin(2 * math.pi * f * t) + 0.25 * math.sin(4 * math.pi * f * t))
                       * min(1, i / 200) * min(1, (n - i) / 900))
        out += [0.0] * int(pausa * FREC)
    return _norma(out)


def _s_respiracion(r):
    """Alguien respira despacio, muy cerca: una inspiración y una espiración más larga y grave."""
    n = int(3.2 * FREC)
    out = []
    for i in range(n):
        t = i / FREC
        if t < 1.1:
            env = 0.55 * math.sin(math.pi * t / 1.1) ** 2
        elif 1.3 < t < 3.0:
            env = math.sin(math.pi * (t - 1.3) / 1.7) ** 1.5
        else:
            env = 0.0
        out.append(r.uniform(-1, 1) * env)
    return _norma(_filtra(_filtra(out, 0.09), 0.3))


def _s_zumbido(r):
    """Una farola vieja: zumbido eléctrico que titubea (2,2 s)."""
    n = int(2.2 * FREC)
    out, am = [], 1.0
    for i in range(n):
        t = i / FREC
        if i % 2205 == 0:
            am = r.choice((1.0, 1.0, 0.9, 0.55, 1.0))
        s = math.sin(2 * math.pi * 100 * t)
        v = 0.6 * (1 if s > 0 else -1) + 0.4 * math.sin(2 * math.pi * 200 * t) + 0.25 * math.sin(2 * math.pi * 300 * t)
        out.append(v * am * min(1, t / 0.3) * min(1, (2.2 - t) / 0.5))
    return _norma(_filtra(out, 0.2))


# tipo: (generador, volumen, largo máximo de una grabación real, tipo y ganancia para Real SFX)
SONIDOS_PROPIOS = {
    "motor": (_s_motor, 0.2, 4.0, ("ambience", 0.6)),
    "puerta_coche": (_s_puerta_coche, 0.6, 1.2, ("thump", 1.0)),
    "intermitente": (_s_intermitente, 0.3, 2.0, ("ui", 0.7)),
    "grava": (_s_grava, 0.4, 3.0, ("ambience", 0.7)),
    "pitido_gps": (_s_pitido_gps, 0.26, 1.0, ("ui", 0.8)),
    "respiracion": (_s_respiracion, 0.5, 4.0, ("ambience", 0.8)),
    "zumbido": (_s_zumbido, 0.14, 3.0, ("ambience", 0.5)),
}


def _registrar_sonidos():
    son = sys.modules.get("sonido")
    if son is None or not hasattr(son, "GENERADORES"):
        return                                   # dentro de Blender: no se genera audio
    for tipo, (gen, vol, largo, _) in SONIDOS_PROPIOS.items():
        son.GENERADORES.setdefault(tipo, gen)
        son.VOLUMEN.setdefault(tipo, vol)
        son.REAL_GANANCIA.setdefault(tipo, 0.6)
        son.LARGO_MAX.setdefault(tipo, largo)
    real = getattr(sys.modules.get("__main__"), "TIPOS_REAL_SFX", None)
    if isinstance(real, dict):                   # la lista de cues para Real SFX (cues_es.json)
        for tipo, (_, _, _, cue) in SONIDOS_PROPIOS.items():
            real.setdefault(tipo, cue)


_registrar_sonidos()


# =============================================================================
# Un ajuste que el sistema no trae: "opciones_cola" en una escena dice cuánto siguen en pantalla
# sus tarjetas al acabar la escena (el sistema las deja siempre 0,6 s; con 0 se van en el corte).
# Se hace desde aquí, sin tocar creador/, igual que en «Puerta por puerta».
# =============================================================================
def _ajustar_opciones():
    g = sys.modules.get("guion")
    if g is None or getattr(g.planificar, "_con_cola", False):
        return
    original = g.planificar

    def planificar(est, lt, idioma):
        plan = original(est, lt, idioma)
        con = [e for e in est.ESCENAS if e.get("opciones")]
        for esc, op in zip(con, plan.get("opciones", [])):
            if "opciones_cola" in esc:
                op["t1"] += esc["opciones_cola"] - 0.6
        return plan

    planificar._con_cola = True
    g.planificar = planificar


_ajustar_opciones()


# =============================================================================
# LA VOZ DEL GPS. Una escena con "voz": "gps" (o "gps_rara") la dice el navegador, no el narrador:
# otra voz de ElevenLabs, plana y sin emoción, pasada por un filtro de altavoz pequeño; la «rara»
# suena además más grave, con eco y temblor. Se hace desde aquí envolviendo voz.generar, sin tocar
# creador/voz.py: los demás videos no cambian. La caché funciona igual (solo se paga una vez).
# =============================================================================
VOZ_GPS = "EXAVITQu4vr4xnSDxMaL"          # voz de fábrica de ElevenLabs (femenina, neutra)
# Sin efecto: al usuario no le gustó el filtro de altavoz/eco; la voz suena limpia, como un GPS real.
FILTROS_GPS = {"gps": None, "gps_rara": None}
_FRASES_GPS = {}                          # texto -> "gps" | "gps_rara" (se rellena al final, con las ESCENAS)


def _voz_del_gps():
    v = sys.modules.get("voz")
    if v is None or getattr(v.generar, "_con_gps", False):
        return
    original = v.generar

    def generar(texto, idioma, carpeta):
        modo = _FRASES_GPS.get(texto)
        if not modo or not v.hay_clave():
            return original(texto, idioma, carpeta)
        clave, ajustes = f"ELEVENLABS_VOZ_{idioma.upper()}", v.ajustes_voz
        previa = os.environ.get(clave)
        os.environ[clave] = VOZ_GPS
        v.ajustes_voz = lambda vel: {"stability": 0.92, "similarity_boost": 0.75, "style": 0.0,
                                     "use_speaker_boost": True, "speed": min(vel, 1.0)}
        try:
            mp3, dur, palabras = original(texto, idioma, carpeta)
        finally:
            v.ajustes_voz = ajustes
            if previa is None:
                os.environ.pop(clave, None)
            else:
                os.environ[clave] = previa
        if mp3 and FILTROS_GPS.get(modo):
            filtrado = mp3[:-4] + f"_{modo}.mp3"
            if not os.path.exists(filtrado):
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp3, "-af", FILTROS_GPS[modo], filtrado],
                               check=True)
            mp3 = filtrado
        return mp3, dur, palabras

    generar._con_gps = True
    v.generar = generar


_voz_del_gps()


# =============================================================================
# TARJETAS A/B de esta historia: recuadro de esquinas redondeadas, la letra en un círculo de color
# (A, brasa; B, verde frío) y el texto limpio, sin contorno. Se dibujan desde aquí, dentro de
# Blender, en lugar de las tarjetas del sistema; las demás historias siguen con las suyas.
# =============================================================================
COLOR_TARJETA = {"A": (0.95, 0.3, 0.13), "B": (0.2, 0.78, 0.68)}
FONDO_TARJETA, TEXTO_TARJETA, LETRA_TARJETA = (0.05, 0.045, 0.065), (0.97, 0.95, 0.9), (0.04, 0.03, 0.04)


def _tarjetas_redondeadas():
    try:
        import bpy
    except ImportError:
        return                                   # fuera de Blender (pipeline.py): nada que hacer
    M = sys.modules.get("__main__")
    if M is None or not hasattr(M, "textos_en_camara") or getattr(M.textos_en_camara, "_redondas", False):
        return
    original = M.textos_en_camara

    def placa(nombre, w, h, r, rgb, padre, pos):
        """Rectángulo plano con las esquinas redondeadas (si w = h = 2r, un círculo)."""
        n, pts = 10, []
        for cx, cy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180),
                           (w / 2 - r, -h / 2 + r, 270)):
            for k in range(n + 1):
                a = math.radians(a0 + 90 * k / n)
                pts.append((cx + r * math.cos(a), cy + r * math.sin(a), 0.0))
        malla = bpy.data.meshes.new(nombre)
        malla.from_pydata(pts, [], [list(range(len(pts)))])
        malla.update()
        malla.materials.append(M.material_luz(f"c{rgb}", rgb))
        o = M.enlazar(bpy.data.objects.new(nombre, malla))
        o.parent, o.location = padre, pos
        M.sin_sombra(o)
        return o

    def texto(cuerpo, tam, rgb, padre, pos, ancho=None):
        cu = M.curva_texto(cuerpo, tam, ancho)
        cu.materials.append(M.material_luz(f"c{rgb}", rgb))
        o = M.enlazar(bpy.data.objects.new("txt_op", cu))
        o.parent, o.location = padre, pos
        M.sin_sombra(o)
        return o

    def textos_en_camara(cam, plan, lente, conf=None):
        opciones = plan.get("opciones", [])
        original(cam, dict(plan, opciones=[]), lente, conf)
        alto1 = 36.0 / lente
        px = alto1 / 1920.0
        for op in opciones:
            n = len(op["items"])
            for k, item in enumerate(op["items"]):
                letra, _, resto = item.partition(")")
                letra, resto = letra.strip().upper(), resto.strip() or item
                color = COLOR_TARJETA.get(letra, (0.9, 0.12, 0.1))
                y = (0.5 - (0.40 + k * 0.13 - (n - 2) * 0.05)) * alto1
                f0, f1 = M.fr(op["t0"]) + k * 6, M.fr(op["t1"])
                w, h, r = 880 * px, 150 * px, 56 * px
                x_letra = -w / 2 + 88 * px
                objs = [placa("op_borde", w + 12 * px, h + 12 * px, r + 6 * px, color, cam, (0, y, -1.0015)),
                        placa("op_fondo", w, h, r, FONDO_TARJETA, cam, (0, y, -1.001)),
                        placa("op_disco", 104 * px, 104 * px, 52 * px, color, cam, (x_letra, y, -1.0004)),
                        texto(letra, 72 * px, LETRA_TARJETA, cam, (x_letra, y - 2 * px, -1.0),
                              ),
                        texto(resto, (58 if len(resto) <= 20 else 52) * px, TEXTO_TARJETA, cam,
                              (64 * px, y - 2 * px, -1.0), ancho=690 * px)]
                M.pop(objs, f0, f1)
                ventanas = op.get("resaltar") or []
                if k < len(ventanas) and ventanas[k]:          # se enciende mientras la voz lee esta opción
                    r0, r1 = ventanas[k]
                    encendido = [placa("op_halo", w + 36 * px, h + 36 * px, r + 18 * px, color, cam, (0, y, -1.002)),
                                 placa("op_lleno", w, h, r, tuple(c * 0.32 + 0.02 for c in color), cam, (0, y, -1.0008))]
                    for o in encendido:
                        M.visible_entre(o, max(f0 + 3, M.fr(r0)), M.fr(r1))

    textos_en_camara._redondas = True
    M.textos_en_camara = textos_en_camara


_tarjetas_redondeadas()


# =============================================================================
# ESCENAS
# =============================================================================
def _parpadea(id, *ts, dura=0.16):
    """El testigo se enciende un momento en cada t."""
    out = []
    for t in ts:
        out += traer(id, t=t) + llevar(id, t=t + dura)
    return out


def _estatica(*ts, dura=0.04):
    """La pantalla del GPS se llena de nieve un instante en cada t."""
    out = []
    for t in ts:
        out += traer("gps_estatica", t=t) + llevar("gps_estatica", t=t + dura)
    return out


C_GPS = P_GPS.L(0, 0.0, 0.29)             # primer plano del navegador (la pantalla queda en la mitad de abajo)
M_GPS = P_GPS.L(0, 0.06, 0)
C_GIRO = (-0.15, 0.3, 1.25)               # tu cabeza cuando te giras
M_SILUETA = (-0.1, -1.28, 1.43)
X_FINAL = X_PAS - 0.45                    # donde reaparece el pasajero: casi detrás de ti

OPC_A = {"es": "A) Frenas y te bajas", "en": "A) Brake and get out"}
OPC_B = {"es": "B) Sigues la ruta del GPS", "en": "B) Follow the GPS route"}

ESCENAS = [
    # 0 ─ Gancho: conduces solo; el reloj marca las 2:40 ────────────────────────
    {
        "es": "Son las 2:40. Llevas una hora conduciendo y no te has cruzado con nadie.",
        "en": "It's 2:40. You've been driving for an hour without passing anyone on the highway.",
        "camara": cam(OJO, (-0.33, 2.9, 0.47)),
        "camara_fin": cam(OJO, (-0.34, 2.9, 0.55)),
        "acciones": avanza(100),
        "sonidos": _sonidos("motor", 0.0, 0.5) + _sonidos("latido", 0.6),
    },
    # 1 ─ La única farola encendida y alguien con el pulgar levantado ───────────
    {
        "es": "Hasta que, bajo la única farola encendida, alguien levanta el pulgar.",
        "en": "Until, under the only streetlight still on, someone sticks out a thumb.",
        "camara": cam(OJO, (2.5, 50.0, 8.2)),
        "corte": True,
        "camara_fin": cam(OJO, (2.5, 16.0, 3.45)),
        "acciones": avanza(34) + aguja(90, 35, durf=1.0, suave="lineal"),
        "sonidos": _sonidos("motor", 0.0) + _sonidos("zumbido", 0.3, 0.7) + _sonidos("latido", 0.55),
    },
    # 2 ─ Paras; se sube atrás; la luz de cortesía se apaga ─────────────────────
    {
        "es": "Paras. Se sube atrás sin decir nada. Huele a tierra mojada.",
        "en": "You stop. They get in the back without a word. It smells of wet earth.",
        "camara": cam((-0.45, 0.3, 1.25), (0.55, -1.0, 0.95)),
        "corte": True,
        "camara_fin": cam((-0.43, 0.24, 1.25), (0.5, -1.05, 0.98)),
        "acciones": avanza(Y_PARADA - 134, durf=0.12, ids=("mundoA",)) + llevar("autoestop")
                    + aguja(35, 0, durf=0.14)
                    + traer("cortesia", t=0.05)
                    + [{"id": "puerta_td", "t": 0.16, "dur": 0.45, "girar": (0, 0, 62), "suave": "suave"}]
                    + traer("pasajero", t=0.3)
                    + [{"id": "pasajero", "t": 0.33, "dur": 0.9, "mover": (-S * FUERA, 0, 0), "suave": "suave"},
                       {"id": "puerta_td", "t": 0.6, "dur": 0.3, "girar": (0, 0, -62), "suave": "suave"}]
                    + llevar("cortesia", t=0.84) + traer("reflejo_pasajero", t=0.9),
        "sonidos": _sonidos("puerta_coche", 0.16, 0.64) + _sonidos("goteo", 0.76, 0.9),
    },
    # 3 ─ No contesta: una mano muy pálida señala el GPS ────────────────────────
    {
        "es": "Le preguntas adónde va. No contesta. Solo señala el GPS con una mano muy pálida.",
        "en": "You ask where they're headed. No answer. They just point at the GPS with a very pale hand.",
        "camara": cam((-0.2, 0.08, 1.2), (0.07, 0.55, 1.14)),
        "corte": True,
        "camara_fin": cam((-0.18, 0.1, 1.19), (0.07, 0.55, 1.13)),
        "acciones": _entra("mano_gps", ATRAS_GPS, 0.42),
        "sonidos": _sonidos("latido", 0.5, 0.85),
    },
    # 4 ─ El destino cambia solo ────────────────────────────────────────────────
    {
        "es": "La pantalla parpadea. Tu destino desaparece. Y aparece otro.",
        "en": "The screen flickers. Your destination disappears. And another one appears.",
        "camara": cam(C_GPS, M_GPS),
        "corte": True,
        "camara_fin": cam(P_GPS.L(0, 0.0, 0.265), M_GPS),
        "acciones": llevar("mano_gps") + _estatica(0.1, 0.17, 0.25)
                    + traer("gps_estatica", t=0.45) + llevar("gps_casa", "luz_gps_azul", t=0.45)
                    + llevar("gps_estatica", t=0.76) + traer("gps_nueva", "luz_gps_verde", t=0.76),
        "sonidos": _sonidos("estatica", 0.1, 0.45) + _sonidos("pitido_gps", 0.76),
    },
    # 4b ─ Lo dice el navegador, con su voz ──────────────────────────────────────
    {
        "es": "Nueva ruta. Destino: sin nombre.",
        "en": "New route. Destination: no name.",
        "camara": cam(P_GPS.L(0, 0.0, 0.265), M_GPS),
        "camara_fin": cam(P_GPS.L(0.004, 0.0, 0.25), M_GPS),
        "acciones": _estatica(0.55, dura=0.05),
        "sonidos": _sonidos("latido", 0.6),
    },
    # 5 ─ Tus manos, quietas en el volante ──────────────────────────────────────
    {
        "es": "Tú no has tocado nada.",
        "en": "You haven't touched a thing.",
        "camara": cam((-0.37, -0.05, 1.27), (-0.37, 0.5, 0.97)),
        "corte": True,
        "camara_fin": cam((-0.37, 0.08, 1.21), (-0.37, 0.5, 0.95)),
        "sonidos": _sonidos("latido", 0.15, 0.65),
    },
    # 6a ─ «GIRE A LA DERECHA» ──────────────────────────────────────────────────
    {
        "es": "El GPS te manda salir por un desvío.",
        "en": "The GPS takes you off the highway.",
        "camara": cam(P_GPS.L(0, 0.02, 0.34), P_GPS.L(0, 0.05, 0)),
        "corte": True,
        "camara_fin": cam(P_GPS.L(0, 0.015, 0.32), P_GPS.L(0, 0.05, 0)),
        # ya llevas un rato conduciendo: la autopista da un salto adelante (la farola quedó atrás)
        "acciones": _swap("gps_nueva", "gps_gire", 0.0) + _swap("reloj_240", "reloj_258", 0.0)
                    + [{"id": "mundoA", "t": 0.0, "dur": 0.04, "mover": (0, -70 * S, 0), "suave": "lineal"}]
                    + avanza(18, t=0.04, durf=0.94, ids=("mundoA",))
                    + aguja(0, 80) + aguja(80, 62, t=0.05, durf=0.9, suave="lineal")
                    + _parpadea("testigo_der", 0.25, 0.6),
        "sonidos": _sonidos("pitido_gps", 0.04) + _sonidos("motor", 0.0),
    },
    # 6a2 ─ La orden, con la voz del navegador ──────────────────────────────────
    {
        "es": "Giras a la derecha.",
        "en": "You turn right.",
        "camara": cam(P_GPS.L(0, 0.015, 0.32), P_GPS.L(0, 0.05, 0)),
        "camara_fin": cam(P_GPS.L(0, 0.01, 0.3), P_GPS.L(0, 0.05, 0)),
        "acciones": avanza(18, durf=0.96, ids=("mundoA",)) + aguja(62, 45, durf=0.9, suave="lineal")
                    + _parpadea("testigo_der", 0.05, 0.4, 0.75),
        "sonidos": _sonidos("intermitente", 0.0, 0.6),
    },
    # 6b ─ Desde fuera: el coche deja la autopista y se mete en la niebla ───────
    {
        "es": "Un camino de tierra. La niebla se cierra.",
        "en": "A dirt road. The fog closes in.",
        "camara": cam(CAM_EXT, (12.0, 11.0, 0.5), EXT),
        "corte": True,
        "camara_fin": cam(CAM_EXT, (16.0, 10.6, 1.5), EXT),
        "acciones": llevar("mundoA") + traer("mundoB")
                    + [{"id": "coche_ext", "t": 0.0, "durf": 0.25, "mover": (0, 9 * EXT.e, 0), "suave": "lineal"},
                       {"id": "coche_ext", "t": 0.25, "durf": 0.17, "mover": (3 * EXT.e, 3 * EXT.e, 0),
                        "girar": (0, 0, -90), "suave": "lineal"},
                       {"id": "coche_ext", "t": 0.42, "durf": 0.58, "mover": (50 * EXT.e, 0, 0), "suave": "lineal"}],
        "sonidos": _sonidos("intermitente", 0.0) + _sonidos("grava", 0.38, 0.72),
    },
    # 7 ─ El retrovisor: el asiento de atrás... vacío ───────────────────────────
    {
        "es": "Miras por el retrovisor para verle la cara. El asiento de atrás… está vacío.",
        "en": "You check the rearview mirror to see their face. The back seat… is empty.",
        # desde abajo, para que el techo quede a más de 1 m y no tape los subtítulos
        "camara": cam((-0.25, 0.1, 1.25), ESPEJO),
        "corte": True,
        "camara_fin": cam((-0.2, 0.18, 1.27), ESPEJO),
        "acciones": [{"id": "mundoB", "t": 0.0, "hasta_fin": True, "velocidad": (0, -4.5 * S, 0)}]
                    + aguja(45, 25)
                    + _swap("gps_gire", "gps_recto", 0.0) + traer("gps_d20")
                    + llevar("reflejo_pasajero", "pasajero", t=0.77)
                    + [{"id": "pasajero", "t": 0.86, "dur": 0.1, "mover": (-0.45 * S, 0, 0)}],
        "sonidos": _sonidos("grava", 0.0) + _sonidos("golpe", 0.77),
    },
    # 8 ─ Pero respira: justo detrás de tu nuca ─────────────────────────────────
    {
        "es": "Pero lo sigues oyendo respirar. Justo detrás de tu nuca.",
        "en": "But you can still hear them breathing. Right behind your neck.",
        "camara": cam((-0.2, -0.72, 1.3), (-0.34, -0.1, 1.26)),
        "corte": True,
        "camara_fin": cam((-0.23, -0.63, 1.29), (-0.34, -0.1, 1.26)),
        "acciones": traer("tu_cuerpo"),
        "sonidos": _sonidos("respiracion", 0.03, 0.55) + _sonidos("latido", 0.3, 0.55, 0.8),
    },
    # 9a ─ Giras la cabeza ──────────────────────────────────────────────────────
    {
        "es": "Giras la cabeza.",
        "en": "You turn your head.",
        "camara": cam(C_GIRO, (0.6, 1.5, 1.2)),
        "corte": True,
        "camara_fin": cam(C_GIRO, M_SILUETA),
        "acciones": llevar("tu_cuerpo") + traer("pasajero", "luz_verde_fuerte"),
        "sonidos": _sonidos("latido", 0.3),
    },
    # 9b ─ Está ahí: una silueta recortada por la luz verde del GPS ─────────────
    {
        "es": "Está ahí. Una silueta. La cara siempre en sombra.",
        "en": "It's there. A silhouette. The face always in shadow.",
        "camara": cam(C_GIRO, M_SILUETA),
        "camara_fin": cam((-0.13, -0.1, 1.25), M_SILUETA),
        "sonidos": _sonidos("golpe", 0.0) + _sonidos("latido", 0.35, 0.75),
    },
    # 10a ─ El GPS habla solo ───────────────────────────────────────────────────
    {
        "es": "En el mapa ya no hay calles.",
        "en": "There are no streets on the map anymore.",
        "camara": cam(P_GPS.L(0.01, 0.0, 0.3), M_GPS),
        "corte": True,
        "camara_fin": cam(P_GPS.L(0.005, 0.0, 0.285), M_GPS),
        "acciones": llevar("luz_verde_fuerte") + _estatica(0.45, 0.85),
        "sonidos": _sonidos("estatica", 0.45) + _sonidos("latido", 0.2),
    },
    # 10b ─ ... y lo dice el navegador, con la voz deformada ─────────────────────
    {
        "es": "Solo una línea recta hacia un punto rojo… en medio de la nada.",
        "en": "Just a straight line to a red dot… in the middle of nowhere.",
        "camara": cam(P_GPS.L(0.005, 0.0, 0.285), M_GPS),
        "camara_fin": cam(P_GPS.L(0.0, 0.0, 0.265), M_GPS),
        "acciones": _estatica(0.02, 0.42, 0.9),
        "sonidos": _sonidos("estatica", 0.0, 0.42) + _sonidos("susurro", 0.55),
    },
    # 11 ─ Una mano fría en tu hombro; luces quietas en la niebla ───────────────
    {
        "es": "Y una mano fría se apoya en tu hombro. «No pares», susurra. «Nos están esperando».",
        "en": "And a cold hand rests on your shoulder. 'Don't stop,' it whispers. 'They're waiting for us.'",
        # desde el asiento de atrás: empieza en tu hombro y gira despacio hacia el parabrisas
        "camara": cam((0.2, -0.62, 1.3), (-0.25, -0.07, 1.1)),
        "corte": True,
        "camara_fin": cam((0.2, -0.62, 1.3), (-0.2, 1.5, 1.17)),
        "acciones": traer("tu_cuerpo") + _entra("mano_hombro", ATRAS_HOMBRO, 0.05, dur=0.8) + traer("ojos", t=0.7),
        "sonidos": _sonidos("susurro", 0.4, 0.7) + _sonidos("latido", 0.1, 0.3, 0.55, 0.85),
    },
    # 12 ─ Quedan dos kilómetros ────────────────────────────────────────────────
    {
        "es": "Quedan dos kilómetros. ¿Qué haces?",
        "en": "Two kilometers to go. What do you do?",
        "camara": cam(P_GPS.L(0, 0.0, 0.31), M_GPS),
        "corte": True,
        "camara_fin": cam(P_GPS.L(0, 0.0, 0.28), M_GPS),
        "acciones": llevar("tu_cuerpo") + _swap("gps_d20", "gps_d19", 0.62),
        "sonidos": _sonidos("pitido_gps", 0.62) + _sonidos("latido", 0.1, 0.5, 0.85),
    },
    # 13 ─ Opción A: el pie sobre el freno ──────────────────────────────────────
    {
        "es": "¿Frenas en seco y te bajas en mitad de la niebla, sin saber dónde estás?",
        "en": "Do you slam on the brakes and get out in the middle of the fog, not knowing where you are?",
        # cámara baja y atrás: el salpicadero queda a más de 1 m y no tapa los subtítulos
        "camara": cam((-0.72, 0.3, 0.46), (-0.26, 0.78, 0.5)),
        "corte": True,
        "camara_fin": cam((-0.71, 0.33, 0.46), (-0.26, 0.78, 0.5)),
        "acciones": [{"id": "pie", "t": 0.2, "dur": 0.6, "mover": (-0.18 * S, 0.0, 0.05 * S), "suave": "suave"}],
        "opciones": {"es": [OPC_A["es"]], "en": [OPC_A["en"]]},
        "opciones_t": 0.03,
        "opciones_cola": 0.0,     # la tarjeta A se va con el corte (no sigue sobre el plano B)
        "sonidos": _sonidos("latido", 0.25, 0.7),
    },
    # 14 ─ Opción B: el GPS, la flecha al punto rojo y las luces más cerca ──────
    {
        "es": "¿O sigues la ruta del GPS, para ver quién te espera al final?",
        "en": "Or do you follow the GPS route, to see who's waiting for you at the end?",
        "camara": cam((-0.16, 0.12, 1.19), (0.03, 0.9, 1.27)),
        "corte": True,
        "camara_fin": cam((-0.15, 0.16, 1.19), (0.03, 0.9, 1.27)),
        "acciones": [{"id": "ojos", "t": 0.0, "durf": 0.95, "mover": (0, -11 * S, 0), "suave": "lineal"}],
        "opciones": {"es": [OPC_B["es"]], "en": [OPC_B["en"]]},
        "opciones_t": 0.03,
        "opciones_cola": 0.0,
        "sonidos": _sonidos("latido", 0.2, 0.6) + _sonidos("pitido_gps", 0.45),
    },
    # 15 ─ La decisión: las dos tarjetas ────────────────────────────────────────
    {
        "es": "Comenta A o B para la parte 2.",
        "en": "Comment A or B for part 2.",
        "final": True,
        # cámara baja: el techo queda a más de 1 m y no tapa el texto de cierre
        "camara": cam((0.2, -0.82, 1.2), (-0.2, 1.0, 1.1)),
        "corte": True,
        "camara_fin": cam((0.18, -0.76, 1.2), (-0.2, 1.0, 1.1)),
        "acciones": traer("tu_cuerpo"),
        "opciones": {"es": [OPC_A["es"], OPC_B["es"]], "en": [OPC_A["en"], OPC_B["en"]]},
        "opciones_t": 0.03,
        "cierre": {"es": "ELIGE EN LOS\nCOMENTARIOS\nPARA LA PARTE 2", "en": "CHOOSE IN\nTHE COMMENTS\nFOR PART 2"},
        "cierre_t": 0.3,
        "celebrar": False,
        "sonidos": _sonidos("latido", 0.1, 0.5, 0.85) + _sonidos("respiracion", 0.3),
    },
]

_FRASES_GPS.update({esc[idi]: esc["voz"] for esc in ESCENAS if esc.get("voz") for idi in ("es", "en")})
