"""¿Cómo se hace un puente atirantado? (el puente Gordie Howe, Detroit–Windsor, 2026)

Historia de problema -> solución. Escala estilizada: en vertical 1 unidad ~ 10 m
(torres de 22, unión de las patas a 14, pilotes de 3,6); en horizontal el vano se
acorta para que se lea en vertical. Cada lado lleva 6 tramos en vez de 27.

Datos del guion (investigador): vano de 853 m sin pilares en el río, torres de
220 m en Y invertida cuyas patas se juntan a 140 m, molde trepante de 4,5 m por
salto, seis pilotes por pata metidos 36 m hasta la roca, 216 tirantes de hasta
122 cordones, 27 tramos desde cada orilla. Abrió el 27 de julio de 2026.

Guion (11 escenas):
 0  Gancho      Este puente no cuelga de dos cables gordos: se sostiene en abanico
                desde sus torres. ¿Cómo no se cae hacia un lado?      [EN ABANICO]
 1  Pilares     Fácil: pones pilares en medio del río. Pero por aquí pasan barcos
                de carga enormes... y adiós.                          ¡CHOQUE!
 2  Cimientos   Así que no tocas el agua: dos torres, una en cada orilla. Cada pata
                se apoya en seis pilotes metidos 36 metros hasta la roca.
                                                        [PILOTES] [36 M] [ROCA]
 3  Torres      Las patas suben con un molde que trepa cuatro metros y medio cada
                vez. A 140 metros se juntan, y la torre llega a 220.
                                                     [+4,5 M] [140 M] [220 M]
 4  Se inclina  Ahora sacas la carretera hacia el río, colgando cada tramo de un
                tirante. Pero ese peso jala la torre hacia el agua... y se inclina.
                                                     ¡SE INCLINA!  [TIRANTE]
 5  Gemelo      El truco: del lado de tierra pones el mismo abanico. Cada tirante
                jala hacia el río, su gemelo jala hacia atrás, y la torre queda
                derecha.                          [TRAMO TRASERO] [EQUILIBRIO]
 6  Orden       Por eso primero construyes ese tramo trasero, sobre apoyos
                temporales. Cuando sus tirantes ya aguantan, quitas los apoyos.
                                                        [APOYOS TEMPORALES]
 7  Tirante     Cada tirante es un tubo con hasta 122 cordones de acero, tensados y
                anclados dentro de la torre y en el borde de la carretera.
                                        [216 TIRANTES] [122 CORDONES] [ANCLAJE]
 8  Empuje      Pero, inclinados, los tirantes también empujan la carretera contra
                la torre. Por eso lleva vigas de acero en los bordes que aguantan
                el apretón.                       ¡LA APRIETA!  [VIGA DE BORDE]
 9  Cierre      Desde cada orilla avanzas 27 tramos, cierras el último hueco... y
                listo: 853 metros sin un solo pilar en el agua. [27 TRAMOS] [853 M]
10  Final       ¡Bien! Has construido el puente Gordie Howe. ¿Qué construimos
                mañana?                                   [DETROIT] [WINDSOR]
"""
import math

from piezas import (arbol, auto, barco, cilindro, cubo, equis, esfera, grupo,
                    nube, segmento, COLORES_AUTO)

TITULO = {"es": "¿CÓMO SE HACE UN\nPUENTE ATIRANTADO?", "en": "HOW DO YOU BUILD A\nCABLE-STAYED BRIDGE?"}
CAMARA = {"lente": 24}

ORILLA = 11.5      # el río va de x = -11.5 a x = 11.5
G = 4.4            # altura del terreno en las orillas
ROCA = 0.8         # techo de la roca (los pilotes bajan de G hasta aquí: 36 m)
TX = 14            # torres en x = ±14 (lado -1 = Detroit, lado +1 = Windsor)
YL, YJ = 3.8, 0.5  # separación de las patas abajo y donde se juntan
ZB = G + 0.8       # base de las patas (encima de la zapata)
ZJ = G + 14        # las patas se juntan (140 m)
TOPE = G + 22      # punta de la torre (220 m)
Z = 8.2            # altura de la carretera
CY = 2.0           # los tirantes llegan a los bordes y = ±2
PASO = 2.0         # largo de cada tramo
N = 6              # tramos (y tirantes) a cada lado de la torre
EST = TX + PASO * (N + 0.5)     # donde empieza el terraplén de acceso
CALZ = Z + 0.385   # altura del asfalto
FOSO = 5.0         # el corte del terreno va de ORILLA a ORILLA + FOSO
FY = YL + 2.6      # y ocupa de -FY a FY

LADOS = ((-1, "i"), (1, "d"))


def base(lado):
    return (lado * TX, 0, ZB)


def _con_id(piezas, nombre, pivote):
    return grupo(nombre, piezas, pivote)


def flecha(p1, p2, color="rojo", radio=0.2, punta=1.1, **extra):
    """Flecha de p1 a p2 (cilindro + cono en la punta)."""
    d = [p2[i] - p1[i] for i in range(3)]
    largo = math.sqrt(sum(c * c for c in d))
    u = [c / largo for c in d]
    cuello = [p2[i] - u[i] * punta for i in range(3)]
    return [segmento(p1, cuello, radio, color, "aparecer", **extra),
            segmento(cuello, p2, radio * 2.6, color, "aparecer", tipo="cono", **extra)]


# --- Geometría del puente ---------------------------------------------------------
def x_tramo(lado, k, rio):
    """Centro del tramo k (1..N) a un lado de la torre. rio=True: hacia el agua."""
    return lado * (TX - PASO * k) if rio else lado * (TX + PASO * k)


def z_anclaje(k):
    return ZJ + 1.0 + (k - 1) * (TOPE - 0.8 - ZJ - 1.0) / (N - 1)


def puntas_tirante(lado, k, rio, y):
    arriba = (lado * TX, 0.3 if y > 0 else -0.3, z_anclaje(k))
    abajo = (x_tramo(lado, k, rio), y, Z + 0.3)
    return arriba, abajo


def tirantes(lado, k, rio, color="blanco", anim="crecer", **extra):
    return [segmento(*puntas_tirante(lado, k, rio, y), 0.085, color, anim, **extra) for y in (-CY, CY)]


def placa(x, color="acero", anim="subir", largo=PASO, **extra):
    return cubo((x, 0, Z), (largo + 0.02, CY * 2 + 0.3, 0.25), color, anim, **extra)


def vigas_borde(x, largo, anim="caer", color="azul", **extra):
    return [cubo((x, y, Z + 0.05), (largo, 0.32, 0.56), color, anim, **extra) for y in (-CY, CY)]


def losa(x, largo=PASO, anim="caer", color="concreto", **extra):
    return cubo((x, 0, Z + 0.225), (largo + 0.02, CY * 2 - 0.34, 0.2), color, anim, **extra)


def tramo_completo(x, anim="subir", largo=PASO, **extra):
    return ([placa(x, "acero", anim, largo, **extra), losa(x, largo, anim, **extra)]
            + vigas_borde(x, largo + 0.02, anim, **extra))


def y_pata(z):
    return YL + (YJ - YL) * (z - ZB) / (ZJ - ZB)


# --- Escenario ----------------------------------------------------------------------
def _fantasma(color="blanco"):
    """El puente terminado, de un solo color: se ve en el gancho y luego se quita."""
    p = []
    for lado, _ in LADOS:
        x = lado * TX
        for s in (-1, 1):
            p.append(segmento((x, s * YL, G), (x, s * YJ, ZJ), 0.55, color, "ninguna", tipo="cubo"))
        p.append(cubo((x, 0, (ZJ + TOPE) / 2 - 0.3), (1.3, 1.3, TOPE - ZJ + 0.6), color, "ninguna"))
        for k in range(1, N + 1):
            for rio in (True, False):
                p += tirantes(lado, k, rio, color, "ninguna")
    p.append(cubo((0, 0, Z), (EST * 2, CY * 2 + 0.4, 0.5), color, "ninguna"))
    return grupo("fantasma", p, (0, 0, Z))


def _escenario():
    p = [cubo((0, 0, -0.5), (190, 190, 1), "agua", "ninguna")]
    for lado, n in LADOS:
        fondo = 80 - ORILLA
        # Roca abajo, arcilla en medio, pasto arriba. Junto a cada torre queda un
        # hueco (el "corte") tapado por un bloque que se puede bajar.
        p.append(cubo((lado * (ORILLA + fondo / 2), 0, (ROCA - 3) / 2), (fondo, 120, ROCA + 3), "roca", "ninguna"))
        trozos = [((ORILLA + FOSO + 80) / 2, 0, 80 - ORILLA - FOSO, 120),
                  (ORILLA + FOSO / 2, (FY + 60) / 2, FOSO, 60 - FY),
                  (ORILLA + FOSO / 2, -(FY + 60) / 2, FOSO, 60 - FY)]
        for cx, cy, dx, dy in trozos:
            p.append(cubo((lado * cx, cy, (ROCA + G - 0.2) / 2), (dx, dy, G - 0.2 - ROCA), "arena", "ninguna"))
            p.append(cubo((lado * cx, cy, G - 0.1), (dx, dy, 0.2), "pasto", "ninguna"))
        cx = lado * (ORILLA + FOSO / 2 + 0.02)
        tapa = [cubo((cx, 0, (ROCA + G - 0.2) / 2), (FOSO - 0.04, FY * 2, G - 0.2 - ROCA), "arena", "ninguna"),
                cubo((cx, 0, G - 0.1), (FOSO - 0.04, FY * 2, 0.2), "pasto", "ninguna")]
        p += grupo("tapa_" + n, tapa, (cx, 0, G))
        # Terraplén de acceso con su carretera
        largo = 80 - EST
        p += [cubo((lado * (EST + largo / 2), 0, (G + Z + 0.3) / 2), (largo, 9, Z + 0.3 - G), "pasto_osc", "ninguna"),
              cubo((lado * (EST + 0.5), 0, (G + Z + 0.3) / 2), (1.2, 9.4, Z + 0.34 - G), "concreto", "ninguna"),
              cubo((lado * (EST + largo / 2), 0, CALZ - 0.04), (largo, 3.6, 0.08), "asfalto", "ninguna")]
        x = EST + 1.2
        while x < 78:
            p.append(cubo((lado * x, 0, CALZ + 0.01), (0.8, 0.1, 0.02), "amarillo", "ninguna"))
            x += 1.8
        for ax, ay, e in ((20, 12, 1.5), (24, -11, 1.7), (31, 13, 1.3), (19, -15, 1.4),
                          (36, -12, 1.5), (29, 22, 1.6), (41, 10, 1.3), (22, 20, 1.2)):
            p += arbol((lado * ax, ay, G), e)
    # Edificios al fondo: Detroit (más altos) y Windsor
    for x, y, a, h, c in ((-24, 34, 4, 13, "vidrio"), (-31, 40, 5, 19, "azul_osc"), (-38, 33, 4, 10, "concreto"),
                          (-45, 42, 5, 15, "vidrio"), (-19, 44, 4, 9, "turquesa"), (-52, 34, 4, 8, "azul_osc"),
                          (25, 38, 4, 8, "concreto"), (33, 44, 5, 11, "vidrio"), (42, 36, 4, 7, "turquesa")):
        p.append(cubo((x, y, G + h / 2), (a, a, h), c, "ninguna"))
    p += grupo("nubes", nube((-34, 55, 36), 1.8) + nube((14, 70, 40), 2.2) + nube((52, 48, 34), 1.5)
               + nube((-70, 62, 38), 1.6))
    fila = []
    for i in range(8):
        fila += auto((-EST - 2.5 - i * 2.0, -0.9, CALZ), COLORES_AUTO[i % 10], 0, "ninguna")
    p += grupo("autos_d", fila, (0, 0, 0))
    fila = []
    for i in range(6):
        fila += auto((EST + 3 + i * 2.6, 0.9, CALZ), COLORES_AUTO[(i + 4) % 10], 180, "ninguna")
    p += grupo("autos_i", fila, (0, 0, 0))
    p += grupo("carguero", barco((1, 30, 0), -90, "ninguna", 1.5), (1, 30, 0))
    p += _fantasma()
    return p


ESCENARIO = _escenario()


# --- Escena 1: pilares en el río ------------------------------------------------------
def _pilares():
    zv = G + 0.25
    lados = [cilindro((x, 0, G / 2 - 0.2), 0.9, G + 0.4, "concreto", "crecer", t=0.03 + 0.03 * i)
             for i, x in enumerate((-5.75, 5.75))]
    lados += [cubo((x, 0, zv), (5.75, 3.4, 0.5), "concreto", "caer", t=0.16 + 0.03 * i)
              for i, x in enumerate((-8.625, 8.625))]
    p = grupo("pilares", lados, (0, 0, 0))
    p += grupo("pilar_c", [cilindro((0, 0, G / 2 - 0.2), 0.9, G + 0.4, "concreto", "crecer", t=0.06)], (0, 0, 0))
    p += grupo("viga_i", [cubo((-2.875, 0, zv), (5.75, 3.4, 0.5), "concreto", "caer", t=0.2)], (-5.75, 0, zv))
    p += grupo("viga_d", [cubo((2.875, 0, zv), (5.75, 3.4, 0.5), "concreto", "caer", t=0.23)], (5.75, 0, zv))
    p += grupo("barco", barco((0, 30, 0), -90, "aparecer", 1.5, t=0.3, mudo=True), (0, 30, 0))
    p += grupo("x1", equis((0, -4.5, 8.5), 3.4, t=0.7), (0, -4.5, 8.5))
    return p


# --- Escena 2: pilotes y zapatas ---------------------------------------------------------
def _pilotes():
    p = []
    k = 0
    for fila_x in (1.3, 3.7):
        for dy in (-1.4, 0, 1.4):
            for s in (-1, 1):
                for lado, _ in LADOS:
                    x, y = lado * (ORILLA + fila_x), s * YL + dy
                    p.append(segmento((x, y, G - 0.05), (x, y, ROCA - 0.3), 0.36, "concreto", "crecer",
                                      t=0.15 + 0.03 * k, mudo=(lado == 1)))
                k += 1
    for i, s in enumerate((-1, 1)):
        for lado, _ in LADOS:
            p.append(cubo((lado * (ORILLA + FOSO / 2), s * YL, G + 0.4), (FOSO - 0.3, 4.4, 0.8), "concreto",
                          "caer", altura_caida=6, t=0.6 + 0.06 * i, mudo=(lado == 1)))
    return p


# --- Escena 3: las torres ------------------------------------------------------------------
SALTOS = 6
T_PATA = [0.04 + 0.075 * k for k in range(SALTOS)]
T_UNION = 0.54
T_MASTIL = [0.64, 0.72, 0.8]


def _torres():
    p = []
    dz = (ZJ - ZB) / SALTOS
    for lado, n in LADOS:
        x = lado * TX
        for k in range(SALTOS):
            z0, z1 = ZB + dz * k, ZB + dz * (k + 1)
            for s in (-1, 1):
                p += grupo("torre_" + n, [segmento((x, s * y_pata(z0), z0), (x, s * y_pata(z1), z1), 0.55, "blanco",
                                                   "crecer", tipo="cubo", t=T_PATA[k], mudo=(lado == 1 or s == 1))],
                           base(lado))
        for s, m in ((-1, "a"), (1, "b")):
            p += grupo(f"molde_{n}{m}", [cubo((x, s * YL, ZB + 0.3), (1.8, 1.8, 1.1), "amarillo", "aparecer",
                                              t=0.01, mudo=True)], (x, s * YL, ZB + 0.3))
        p += grupo("torre_" + n, [cubo((x, 0, ZJ - 0.2), (1.5, 2.3, 1.4), "blanco", "caer", altura_caida=5,
                                       t=T_UNION, mudo=(lado == 1))], base(lado))
        hm = (TOPE - ZJ - 0.5) / 3
        for k in range(3):
            z0 = ZJ + 0.5 + hm * k
            p += grupo("torre_" + n, [cubo((x, 0, z0 + hm / 2), (1.3, 1.3, hm), "blanco", "crecer",
                                           t=T_MASTIL[k], mudo=(lado == 1))], base(lado))
        p += grupo("molde_" + n + "m", [cubo((x, 0, ZJ + 0.9), (1.9, 1.9, 1.1), "amarillo", "aparecer",
                                             t=T_UNION + 0.05, mudo=True)], (x, 0, ZJ + 0.9))
    return p


def _acciones_moldes():
    acc = []
    dz = (ZJ - ZB) / SALTOS
    dy = (YJ - YL) / SALTOS
    hm = (TOPE - ZJ - 0.5) / 3
    for _, n in LADOS:
        for s, m in ((-1, "a"), (1, "b")):
            for k in range(SALTOS):
                acc.append({"id": f"molde_{n}{m}", "t": T_PATA[k], "dur": 0.45, "mover": (0, s * dy, dz),
                            "suave": "atras"})
            acc.append({"id": f"molde_{n}{m}", "t": T_UNION, "dur": 0.3, "quitar": True})
        for k in range(3):
            acc.append({"id": f"molde_{n}m", "t": T_MASTIL[k], "dur": 0.45, "mover": (0, 0, hm), "suave": "atras"})
        acc.append({"id": f"molde_{n}m", "t": 0.9, "dur": 0.3, "quitar": True})
    return acc


# --- Escena 4: los tramos hacia el río y la torre que se inclina ----------------------------
def _arranque(lado, n, t):
    """El tramo que pasa entre las patas, con su viga travesaño."""
    x = lado * TX
    return grupo("torre_" + n, [
        cubo((x, 0, Z - 0.5), (1.1, y_pata(Z) * 2, 0.7), "blanco", "aparecer", t=t, mudo=True),
        placa(x, anim="aparecer", t=t + 0.02, mudo=True)], base(lado))


def _voladizo(lado, n, tiempos, mudo=False):
    """Tramos 1..4 hacia el río, cada uno con sus dos tirantes (giran con la torre)."""
    p = []
    for k, t in zip(range(1, 5), tiempos):
        piezas = [placa(x_tramo(lado, k, True), t=t, desde_abajo=6, mudo=mudo)]
        piezas += tirantes(lado, k, True, t=t + 0.03, mudo=True)
        p += grupo(f"tr_{n}{k}", piezas, base(lado))
    return p


def _inclinar(angulo, t, durf, suave="suave", ids=None):
    ids = ids or (["torre_i"] + [f"tr_i{k}" for k in range(1, 5)])
    return [{"id": i, "t": t, "durf": durf, "girar": (0, angulo, 0), "suave": suave} for i in ids]


def _grietas():
    y = -YL - 2.24
    x = -ORILLA - FOSO / 2
    pts = [(x - 1.2, G + 0.75), (x - 0.6, G + 0.4), (x - 0.9, G + 0.25), (x - 0.3, G + 0.02)]
    pts2 = [(x + 0.7, G + 0.75), (x + 0.4, G + 0.45), (x + 0.9, G + 0.2)]
    p = []
    for linea in (pts, pts2):
        for (x0, z0), (x1, z1) in zip(linea, linea[1:]):
            p.append(segmento((x0, y, z0), (x1, y, z1), 0.05, "negro", "aparecer", tipo="cubo", t=0.7, mudo=True))
    return grupo("grietas", p, (x, y, G + 0.4))


# --- Escena 5: el abanico gemelo ----------------------------------------------------------------
def _apoyos(lado, n, t):
    p = []
    for i, k in enumerate((2, 4, 6)):
        x = x_tramo(lado, k, False)
        alto = Z - 0.13 - G
        for y in (-1.4, 1.4):
            p.append(cilindro((x, y, G + alto / 2), 0.2, alto, "amarillo", "crecer", t=t + 0.02 * i, mudo=(i > 0)))
        p.append(cubo((x, 0, Z - 0.3), (0.5, 3.6, 0.3), "amarillo", "aparecer", t=t + 0.02 * i + 0.03, mudo=True))
        p.append(segmento((x, -1.4, G + 0.3), (x, 1.4, Z - 0.6), 0.09, "amarillo", "aparecer",
                          t=t + 0.02 * i + 0.03, mudo=True))
    return grupo("apoyos_" + n, p, (lado * (TX + PASO * 4), 0, G))


def _trasero(lado, t0, paso_t, anim="caer"):
    return [placa(x_tramo(lado, k, False), anim=anim, t=t0 + paso_t * (k - 1), altura_caida=5, desde_abajo=4)
            for k in range(1, N + 1)]


def _gemelo():
    p = _apoyos(-1, "i", 0.02)
    p += _trasero(-1, 0.08, 0.025)
    for k in range(1, 5):
        p += grupo("torre_i", tirantes(-1, k, False, t=0.34 + 0.02 * k, mudo=(k > 1)), base(-1))
    # Flechas: un tirante jala hacia el río (rojo) y su gemelo hacia atrás (verde)
    arriba = (-TX, -1.3, z_anclaje(4) + 0.4)
    for rio, color in ((True, "rojo"), (False, "verde")):
        abajo = (x_tramo(-1, 4, rio), -CY - 1.0, Z + 0.3)
        u = [abajo[i] - arriba[i] for i in range(3)]
        p += flecha([arriba[i] + u[i] * 0.12 for i in range(3)], [arriba[i] + u[i] * 0.52 for i in range(3)],
                    color, 0.24, 1.3, t=0.62, mudo=not rio)
    grupo("flechas5", p[-4:], (-TX, -1.3, 17))
    return p


# --- Escena 6: el orden de obra (torre derecha) ---------------------------------------------------
def _orden():
    p = _arranque(1, "d", 0.01)
    p += _apoyos(1, "d", 0.03)
    p += _trasero(1, 0.13, 0.04)
    for k in range(1, 5):
        p += tirantes(1, k, False, t=0.46 + 0.035 * k, mudo=(k % 2 == 0))
    return p


# --- Escena 7: qué es un tirante -------------------------------------------------------------------
K_LUPA = 3


def _detalle_tirante():
    a, b = puntas_tirante(-1, K_LUPA, True, -CY)
    u = [b[i] - a[i] for i in range(3)]
    largo = math.sqrt(sum(c * c for c in u))
    u = [c / largo for c in u]
    # dos direcciones perpendiculares al tirante, para repartir los cordones
    e1 = (0.0, 1.0, 0.0)
    dot = sum(e1[i] * u[i] for i in range(3))
    e1 = [e1[i] - dot * u[i] for i in range(3)]
    n1 = math.sqrt(sum(c * c for c in e1))
    e1 = [c / n1 for c in e1]
    e2 = [u[1] * e1[2] - u[2] * e1[1], u[2] * e1[0] - u[0] * e1[2], u[0] * e1[1] - u[1] * e1[0]]

    def pt(s, r1=0.0, r2=0.0):
        return [a[i] + u[i] * s + e1[i] * r1 + e2[i] * r2 for i in range(3)]

    c0, c1, c2 = largo * 0.36, largo * 0.52, largo * 0.68
    p = [segmento(pt(c0), pt(c1), 0.62, "blanco", "aparecer", t=0.12)]
    huecos = [(0, 0)]
    for anillo, n in ((1, 6), (2, 12)):
        for j in range(n):
            ang = 2 * math.pi * j / n
            huecos.append((0.23 * anillo * math.cos(ang), 0.23 * anillo * math.sin(ang)))
    for j, (r1, r2) in enumerate(huecos):
        p.append(segmento(pt(c1 - 0.1, r1, r2), pt(c2, r1, r2), 0.1, "dorado", "crecer",
                          t=0.2 + 0.008 * j, mudo=(j % 5 != 0)))
    p = grupo("lupa", p, pt(c1))
    # Cajas de anclaje: en la torre y en el borde de la carretera
    for k in range(1, 5):
        arriba, abajo = puntas_tirante(-1, k, True, -CY)
        p.append(cubo((arriba[0] + 0.25, -0.75, arriba[2]), (0.55, 0.3, 0.55), "rojo", "aparecer",
                      t=0.6 + 0.02 * k, mudo=(k > 1)))
        p.append(cubo((abajo[0], -CY - 0.25, Z + 0.2), (0.75, 0.4, 0.5), "rojo", "aparecer",
                      t=0.66 + 0.02 * k, mudo=True))
    # Mientras tanto, la otra torre también avanza hacia el río
    p += _voladizo(1, "d", (0.1, 0.25, 0.4, 0.55), mudo=True)
    return p


# --- Escena 8: el empuje y las vigas de borde ------------------------------------------------------
def _propio(gid, centro, pivote, ang, t, durf, suave="suave"):
    """Gira un grupo sobre un punto distinto de su pivote (para arrugar el tablero)."""
    ux, uz = centro[0] - pivote[0], centro[2] - pivote[2]
    a = math.radians(ang)
    rx, rz = ux * math.cos(a) + uz * math.sin(a), -ux * math.sin(a) + uz * math.cos(a)
    return {"id": gid, "t": t, "durf": durf, "girar": (0, ang, 0), "mover": (ux - rx, 0, uz - rz), "suave": suave}


def _arrugar(t, durf, signo, factor=1.0, suave="suave"):
    acc = []
    for k, ang in zip(range(1, 5), (7, -9, 9, -7)):
        acc.append(_propio(f"tr_i{k}", (x_tramo(-1, k, True), 0, Z), base(-1), signo * ang * factor, t, durf, suave))
    return acc


def _empuje():
    x0, x1 = -TX + 1, x_tramo(-1, 4, True) + 1          # voladizo izquierdo
    p = []
    for y in (-1.0, 1.0):
        p += flecha((x1 + 4.6, y, Z + 1.3), (x1 + 0.6, y, Z + 1.3), "rojo", 0.26, 1.3, t=0.03, mudo=(y > 0))
    p = grupo("empuje", p, (x1 + 2.6, 0, Z + 1.3))
    p += vigas_borde((x0 + x1) / 2, x1 - x0, t=0.52)
    p[-1]["t"] = 0.56
    for k in range(1, 5):
        p.append(losa(x_tramo(-1, k, True), t=0.7 + 0.045 * k))
    # El resto del tablero ya construido recibe lo mismo, sin ruido
    xa, xb = -TX - PASO * (N + 0.5), -TX + 1
    p += vigas_borde((xa + xb) / 2, xb - xa, "aparecer", t=0.6, mudo=True)
    p.append(losa((xa + xb) / 2, xb - xa, "aparecer", t=0.9, mudo=True))
    xa, xb = TX - 9, TX + PASO * (N + 0.5)
    p += vigas_borde((xa + xb) / 2, xb - xa, "aparecer", t=0.62, mudo=True)
    p.append(losa((xa + xb) / 2, xb - xa, "aparecer", t=0.92, mudo=True))
    return p


# --- Escena 9: el cierre ------------------------------------------------------------------------------
def _cierre():
    p = []
    for j, k in enumerate((5, 6)):
        for lado, _ in LADOS:
            t = 0.05 + 0.17 * j + (0.04 if lado == 1 else 0)
            p += tramo_completo(x_tramo(lado, k, True), t=t, desde_abajo=6.5, mudo=True)
            p[-4].pop("mudo")
            p += tirantes(lado, k, True, t=t + 0.07, mudo=True)
            p += tirantes(lado, k, False, t=t + 0.07, mudo=True)
    p += tramo_completo(0, "caer", t=0.5, altura_caida=9, mudo=True)
    p[-4].pop("mudo")
    p += grupo("barco2", barco((-2, 34, 0), -90, "aparecer", 1.5, t=0.55, mudo=True, color="naranja"), (-2, 34, 0))
    return p


# --- Escena 10: asfalto, luces y autos -------------------------------------------------------------------
def _calzada():
    xs = sorted([-EST + 1 + 2 * i for i in range(int(EST))], key=abs, reverse=True)
    p = [cubo((x, 0, CALZ - 0.03), (2.03, 3.4, 0.06), "asfalto", "aparecer", t=0.02 + 0.3 * i / len(xs),
              mudo=(i % 3 != 0)) for i, x in enumerate(xs)]
    x = -EST + 0.6
    while x < EST:
        p.append(cubo((x, 0, CALZ + 0.01), (0.8, 0.1, 0.02), "amarillo", "aparecer", t=0.34, mudo=True))
        x += 1.8
    for i, x in enumerate(range(-24, 25, 4)):
        if abs(abs(x) - TX) < 1.5:
            continue
        for y in (-CY, CY):
            p.append(cilindro((x, y, Z + 1.1), 0.06, 1.6, "acero", "crecer", t=0.36 + 0.01 * i, mudo=True))
            p.append(esfera((x, y, Z + 2.0), 0.4, "amarillo", "aparecer", t=0.4 + 0.01 * i, mudo=True))
    return p


GENERAL = {"centro": (0, 0, 12), "distancia": 50, "altura": 16, "angulo": 222}

ESCENAS = [
    {   # 0 — gancho
        "es": "Este puente no cuelga de dos cables gordos: se sostiene en abanico desde sus torres. ¿Cómo no se cae hacia un lado?",
        "en": "This bridge doesn't hang from two fat cables: it's held up by fans of stays from its towers. So why doesn't it tip over?",
        "camara": {"centro": (0, 0, 13.5), "distancia": 52, "altura": 18, "angulo": 214},
        "deriva": 12,
        "acciones": [
            {"id": "carguero", "t": 0.0, "durf": 1.0, "mover": (0, -48, 0), "suave": "lineal"},
            {"id": "carguero", "t": 1.0, "dur": 0.3, "quitar": True},
            {"id": "nubes", "t": 0.0, "hasta_fin": True, "velocidad": (0.6, 0, 0)},
            {"id": "fantasma", "t": 0.93, "durf": 0.07, "quitar": True},
        ],
        "etiquetas": [{"es": "EN ABANICO", "en": "FAN OF STAYS", "pos": (TX - 5, -CY - 1, 15), "t": (0.3, 0.9), "alto": 7}],
    },
    {   # 1 — pilares en el río
        "es": "Fácil: pones pilares en medio del río. Pero por aquí pasan barcos de carga enormes... y adiós.",
        "en": "Easy: you put pillars in the middle of the river. But huge cargo ships come through here... and it's gone.",
        "camara": {"centro": (1, 3, 2), "distancia": 36, "altura": 24, "angulo": 300},
        "piezas": _pilares(),
        "acciones": [
            {"id": "barco", "t": 0.32, "durf": 0.32, "mover": (0, -25.5, 0), "suave": "lineal",
             "sonido": "crash", "sonido_en": 1.0},
            {"id": "barco", "t": 0.64, "durf": 0.06, "mover": (0, 1.2, 0), "girar": (0, 0, 8), "suave": "frena"},
            {"id": "pilar_c", "t": 0.64, "durf": 0.12, "girar": (38, 0, 0), "mover": (0, 0, -1.5), "suave": "acelera"},
            {"id": "viga_i", "t": 0.66, "durf": 0.12, "girar": (0, 62, 0), "suave": "acelera",
             "sonido": "splash", "sonido_en": 0.9},
            {"id": "viga_d", "t": 0.66, "durf": 0.12, "girar": (0, -62, 0), "suave": "acelera"},
            {"id": "pilares", "t": 0.91, "durf": 0.07, "quitar": True},
            {"id": "pilar_c", "t": 0.91, "durf": 0.07, "quitar": True},
            {"id": "viga_i", "t": 0.91, "durf": 0.07, "quitar": True},
            {"id": "viga_d", "t": 0.91, "durf": 0.07, "quitar": True},
            {"id": "barco", "t": 0.91, "durf": 0.07, "quitar": True},
            {"id": "x1", "t": 0.91, "durf": 0.07, "quitar": True},
        ],
        "avisos": [{"es": "¡CHOQUE!", "en": "CRASH!", "t": (0.64, 0.93)}],
    },
    {   # 2 — pilotes hasta la roca
        "es": "Así que no tocas el agua: dos torres, una en cada orilla. Cada pata se apoya en seis pilotes metidos 36 metros hasta la roca.",
        "en": "So you don't touch the water: two towers, one on each bank. Each leg sits on six piles driven 120 feet down to bedrock.",
        "camara": {"centro": (-ORILLA - 2, 0, 0.6), "distancia": 16, "altura": 10, "angulo": 338},
        "camara_fin": {"centro": (-ORILLA - 2, 0, 0.6), "distancia": 14, "altura": 8, "angulo": 352},
        "piezas": _pilotes(),
        "acciones": [
            {"id": "tapa_i", "t": 0.03, "durf": 0.1, "mover": (0, 0, -(G - ROCA + 0.1))},
            {"id": "tapa_d", "t": 0.03, "durf": 0.1, "mover": (0, 0, -(G - ROCA + 0.1))},
            {"id": "tapa_i", "t": 0.93, "durf": 0.07, "mover": (0, 0, G - ROCA + 0.1)},
            {"id": "tapa_d", "t": 0.93, "durf": 0.07, "mover": (0, 0, G - ROCA + 0.1)},
        ],
        "etiquetas": [
            {"es": "PILOTES", "en": "PILES", "pos": (-ORILLA - 1.3, YL, 3.4), "t": (0.3, 0.6), "alto": 3.6},
            {"es": "36 M", "en": "120 FT", "pos": (-ORILLA - 1.3, -YL, 2.4), "t": (0.5, 0.82), "alto": 4.6},
            {"es": "ROCA", "en": "BEDROCK", "pos": (-ORILLA, 0, 0.45), "t": (0.74, 0.93), "alto": 1.2},
        ],
    },
    {   # 3 — las torres suben
        "es": "Las patas suben con un molde que trepa cuatro metros y medio cada vez. A 140 metros se juntan, y la torre llega a 220.",
        "en": "The legs rise with a form that climbs fifteen feet at a time. At 460 feet they join, and the tower tops out at 722.",
        "camara": {"centro": (-TX, 0, 10), "distancia": 24, "altura": 4, "angulo": 335},
        "camara_fin": {"centro": (-TX, 0, 15.5), "distancia": 34, "altura": 6, "angulo": 318},
        "piezas": _torres(),
        "acciones": _acciones_moldes(),
        "etiquetas": [
            {"es": "+4,5 M", "en": "+15 FT", "pos": (-TX + 1.4, -y_pata(10) - 0.8, 10), "t": (0.1, 0.46), "alto": 0.8},
            {"es": "140 M", "en": "460 FT", "pos": (-TX + 1.4, -1.8, ZJ), "t": (0.58, 1.0), "alto": 0.8},
            {"es": "220 M", "en": "722 FT", "pos": (-TX, 0, TOPE), "t": (0.84, 1.0), "alto": 2.6},
        ],
    },
    {   # 4 — la torre se inclina
        "es": "Ahora sacas la carretera hacia el río, colgando cada tramo de un tirante. Pero ese peso jala la torre hacia el agua... y se inclina.",
        "en": "Now you push the road out over the river, hanging each segment from a stay. But that weight pulls the tower toward the water... and it leans.",
        "camara": {"centro": (-TX + 3, 0, 14), "distancia": 36, "altura": 6, "angulo": 262},
        "camara_fin": {"centro": (-TX + 4, 0, 14), "distancia": 34, "altura": 5, "angulo": 270},
        "corte": True,
        "piezas": _arranque(-1, "i", 0.01) + _voladizo(-1, "i", (0.07, 0.17, 0.27, 0.37)) + _grietas(),
        "acciones": (_inclinar(2, 0.48, 0.08) + _inclinar(3, 0.6, 0.1) + _inclinar(4, 0.74, 0.14, "frena")),
        "avisos": [{"es": "¡SE INCLINA!", "en": "IT LEANS!", "t": (0.56, 0.97)}],
        "etiquetas": [{"es": "TIRANTE", "en": "STAY", "pos": (-TX + 3.2, -CY, 15.6), "t": (0.2, 0.5), "alto": 4}],
    },
    {   # 5 — el abanico gemelo
        "es": "El truco: del lado de tierra pones el mismo abanico. Cada tirante jala hacia el río, su gemelo jala hacia atrás, y la torre queda derecha.",
        "en": "The trick: on the land side you add the very same fan. Each stay pulls toward the river, its twin pulls back, and the tower stands straight.",
        "camara": {"centro": (-TX - 2, 0, 14), "distancia": 38, "altura": 6, "angulo": 272},
        "camara_fin": {"centro": (-TX, 0, 14), "distancia": 36, "altura": 7, "angulo": 262},
        "piezas": _gemelo(),
        "acciones": (_inclinar(-9, 0.36, 0.16, "atras")
                     + [{"id": "grietas", "t": 0.4, "durf": 0.05, "quitar": True},
                        {"id": "flechas5", "t": 0.95, "durf": 0.05, "quitar": True}]),
        "etiquetas": [
            {"es": "TRAMO TRASERO", "en": "BACK SPAN", "pos": (-TX - 8, -CY, Z + 0.3), "t": (0.12, 0.5), "alto": 3},
            {"es": "EQUILIBRIO", "en": "BALANCE", "pos": (-TX, -0.7, TOPE - 1), "t": (0.68, 1.0), "alto": 3.4},
        ],
    },
    {   # 6 — el orden de obra
        "es": "Por eso primero construyes ese tramo trasero, sobre apoyos temporales. Cuando sus tirantes ya aguantan, quitas los apoyos.",
        "en": "That's why you build the back span first, on temporary supports. Once its stays take the load, you pull the supports out.",
        "camara": {"centro": (TX + 6.5, 0, 9), "distancia": 26, "altura": 7, "angulo": 282},
        "camara_fin": {"centro": (TX + 5, 0, 12), "distancia": 34, "altura": 8, "angulo": 270},
        "corte": True,
        "piezas": _orden(),
        "acciones": [
            {"id": "apoyos_d", "t": 0.8, "durf": 0.08, "quitar": True},
            {"id": "apoyos_i", "t": 0.8, "durf": 0.08, "quitar": True},
        ],
        "etiquetas": [{"es": "APOYOS TEMPORALES", "en": "TEMPORARY SUPPORTS", "pos": (TX + 8, -3.9, 6.4),
                       "t": (0.2, 0.76), "alto": 5}],
    },
    {   # 7 — qué es un tirante
        "es": "Cada tirante es un tubo con hasta 122 cordones de acero, tensados y anclados dentro de la torre y en el borde de la carretera.",
        "en": "Each stay is a tube holding up to 122 steel strands, tensioned and anchored inside the tower and at the edge of the road.",
        "camara": {"centro": (-TX + 3.2, -CY, 14.5), "distancia": 15, "altura": 2, "angulo": 252},
        "camara_fin": {"centro": (-TX + 4, -CY, 12.5), "distancia": 21, "altura": 3, "angulo": 262},
        "piezas": _detalle_tirante(),
        "acciones": [{"id": "lupa", "t": 0.93, "durf": 0.07, "quitar": True}],
        "etiquetas": [
            {"es": "216 TIRANTES", "en": "216 STAYS", "pos": (-TX + 1.6, -CY - 1, 19.2), "t": (0.14, 0.31), "alto": 1.5},
            {"es": "122 CORDONES", "en": "122 STRANDS", "pos": (-TX + 3.6, -CY - 0.6, 13.4), "t": (0.32, 0.66), "alto": 4.5},
            {"es": "ANCLAJE", "en": "ANCHOR", "pos": (-TX + 6, -CY - 0.3, Z + 0.3), "t": (0.7, 1.0), "alto": 2.4},
        ],
    },
    {   # 8 — el empuje
        "es": "Pero, inclinados, los tirantes también empujan la carretera contra la torre. Por eso lleva vigas de acero en los bordes que aguantan el apretón.",
        "en": "But because they're slanted, the stays also squeeze the road against the tower. That's why it has steel beams along the edges to take the squeeze.",
        "camara": {"centro": (-TX + 6, 0, 9.5), "distancia": 19, "altura": 6, "angulo": 250},
        "camara_fin": {"centro": (-TX + 5, 0, 9), "distancia": 15, "altura": 5, "angulo": 236},
        "piezas": _empuje(),
        "acciones": ([{"id": "empuje", "t": 0.08, "durf": 0.3, "mover": (-1.6, 0, 0), "suave": "frena"},
                      {"id": "empuje", "t": 0.48, "durf": 0.05, "quitar": True}]
                     + _arrugar(0.1, 0.1, 1, 0.5) + _arrugar(0.22, 0.14, 1, 0.5)
                     + _arrugar(0.56, 0.06, -1, 1.0, "atras")),
        "avisos": [{"es": "¡LA APRIETA!", "en": "IT SQUEEZES!", "t": (0.12, 0.5)}],
        "etiquetas": [{"es": "VIGA DE BORDE", "en": "EDGE BEAM", "pos": (-TX + 5, -CY - 1.0, Z + 0.1),
                       "t": (0.62, 1.0), "alto": 3.2}],
    },
    {   # 9 — el cierre
        "es": "Desde cada orilla avanzas 27 tramos, cierras el último hueco... y listo: 853 metros sin un solo pilar en el agua.",
        "en": "From each bank you push out 27 segments, close the last gap... and done: 2,800 feet without a single pillar in the water.",
        "camara": {"centro": (0, 0, 9), "distancia": 24, "altura": 9, "angulo": 246},
        "camara_fin": {"centro": (0, 0, 11), "distancia": 48, "altura": 15, "angulo": 228},
        "piezas": _cierre(),
        "acciones": [{"id": "barco2", "t": 0.56, "hasta_fin": True, "velocidad": (0, -5.5, 0)}],
        "etiquetas": [
            {"es": "27 TRAMOS", "en": "27 SEGMENTS", "pos": (-5, -CY - 2, Z + 0.4), "t": (0.15, 0.45), "alto": 4},
            {"es": "853 M", "en": "2,800 FT", "pos": (0, -CY, Z + 0.4), "t": (0.68, 1.0), "alto": 7},
        ],
    },
    {   # 10 — final
        "es": "¡Bien! Has construido el puente Gordie Howe. ¿Qué construimos mañana?",
        "en": "Nice! You just built the Gordie Howe bridge. What should we build next?",
        "final": True,
        "camara": dict(GENERAL),
        "deriva": 26,
        "piezas": _calzada(),
        "acciones": [
            {"id": "autos_d", "t": 0.3, "hasta_fin": True, "velocidad": (7, 0, 0)},
            {"id": "autos_i", "t": 0.3, "hasta_fin": True, "velocidad": (-7, 0, 0)},
        ],
        "etiquetas": [
            {"es": "DETROIT", "en": "DETROIT", "pos": (-TX, -0.7, TOPE), "t": (0.2, 1.0), "alto": 2.5},
            {"es": "WINDSOR", "en": "WINDSOR", "pos": (TX, -0.7, TOPE), "t": (0.28, 1.0), "alto": 2.5},
        ],
        "confeti": (0, 0, 16),
    },
]
