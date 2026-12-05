"""¿Cómo se hace un centro de datos para IA? (campus Stargate, Abilene, Texas)

Historia de problema -> solución. Maqueta estilizada (1 unidad ~ 10 m en el
campus; el chip de la escena 3 es una maqueta gigante aparte, lejos del campus).

Guion aprobado (voz · aviso · etiquetas):

 1. Gancho. "¿Cómo construyes un edificio que gasta tanta electricidad como una
    ciudad... y que, sin refrigeración, se recalentaría en cuestión de segundos?"
    Etiqueta: ABILENE, TEXAS.
 2. Intento ingenuo. "Fácil: llenas una nave de chips y pones aire acondicionado.
    Pero cada armario quema hasta ciento treinta kilovatios. El aire no da
    abasto... y adiós." Aviso: ¡SE RECALIENTA! Etiquetas: RACK, 130 kW.
 3. Placa fría. "Así que llevas líquido al chip: una placa fría pegada a cada
    procesador. A igual volumen, el agua se lleva unas tres mil quinientas veces
    más calor que el aire." Etiquetas: PLACA FRÍA, x3.500.
 4. El calor del agua. "Pero ahora el agua sale caliente. ¿Dónde tiras ese calor?
    Una torre de refrigeración lo evapora... y en Texas, donde el agua escasea,
    eso es derrocharla sin parar." Aviso: ¡SE ACABA EL AGUA! Etiqueta: TORRE EVAPORATIVA.
 5. Circuito cerrado. "Solución: un circuito cerrado. Lo llenas una sola vez,
    casi cuatro millones de litros por edificio, y el agua da vueltas durante
    años sin evaporarse." Etiquetas: CIRCUITO CERRADO, 3,8 MILLONES DE LITROS.
 6. Enfriadoras. "Para enfriarla, fuera pones enfriadoras con ventiladores
    enormes, como el radiador de un coche. Solo en este campus hay unas
    seiscientas cuarenta." Etiquetas: ENFRIADORA, 640.
 7. Electricidad. "Ahora, electricidad: uno coma dos gigavatios, casi lo que
    gasta un millón de casas. Construyes tu propia subestación, conectada a la
    red de alta tensión de Texas." Etiquetas: SUBESTACIÓN, 1,2 GW.
 8. Respaldo. "¿Y si se va la luz? Sin bombas ni ventiladores, en segundos todo
    se recalienta. Así que añades tu propia central de turbinas de gas como
    respaldo." Aviso: ¡APAGÓN! Etiquetas: TURBINAS DE GAS, RESPALDO.
 9. Escala. "Y lo repites: ocho edificios, unos trescientos setenta mil metros
    cuadrados, con más de cinco mil seiscientos obreros en la obra cada día."
    Etiquetas: x8 EDIFICIOS, 5.600 OBREROS.
10. Final. "¡Bien! Has construido un centro de datos para IA. ¿Qué construimos mañana?"

Datos (verificados por el investigador): hasta 130 kW por rack, agua ~3.500
veces más calor que el aire a igual volumen, ~3,8 millones de litros por
edificio en circuito cerrado, ~640 enfriadoras, 1,2 GW, 8 edificios,
~370.000 m2, más de 5.600 obreros al día.

Trucos de esta escena:
 - "Cambiar de color" = una funda roja que sube desde debajo del suelo (grupo
   "calor") o que se encoge bajo la placa (grupo "chip_rojo").
 - "Apagar luces" = las ventanas amarillas se meten dentro de la pared.
 - El agua que circula son bolitas que avanzan un hueco y vuelven atrás de
   golpe (función _bucle).
"""
import math
import random

from piezas import (arbol, auto, cadena, camion, cilindro, cubo, esfera, grupo,
                    nube, parabola, segmento, COLORES_AUTO)

TITULO = {"es": "¿CÓMO SE HACE UN\nCENTRO DE DATOS\nPARA IA?"}
CAMARA = {"lente": 24}

rnd = random.Random(11)

# --- Medidas del campus --------------------------------------------------------
ALTO = 2.8                  # altura de las naves
AX0, AX1 = 3.0, 15.0        # tramo de la nave que se ve por dentro (sin techo)
RX, RY0, RY1, RZ = 18.0, -15.0, 6.0, 0.4      # anillo de agua
PASO = 3.0                  # separación de las bolitas de agua del anillo
FILA_A, FILA_B = -9.4, -12.6                  # filas de enfriadoras
COLS = [-13.5 + 3.0 * i for i in range(10)]
TORRE = (9.0, -11.5)        # torre evaporativa (escena 4)
DEPO = (2.5, -11.5)         # depósito de agua
LINEA = [42, 60, 78, 96, 114, 132]            # torres de alta tensión (y = 0)
CARRETERA = -22.0
ACCESO = -21.0              # camino de acceso (x)
MX, MY = -250.0, -150.0     # maqueta del chip, lejos del campus
COPIAS = [(0, 17), (0, 34), (0, 51), (-54, 0), (-54, 17), (-54, 34), (-54, 51)]
MOLINOS = [(-150, 75, 1.2), (-120, 125, 1.3), (-88, 100, 1.2), (-55, 128, 1.4),
           (-22, 98, 1.2), (14, 122, 1.4), (48, 100, 1.2), (84, 128, 1.4),
           (122, 104, 1.3), (160, 80, 1.2)]
N_FANS = len(COLS) * 2 * 2


def _bucle(grupos_vec, n, t0=0.0, t1=1.0):
    """Acciones para que unos grupos avancen un hueco y vuelvan de golpe, n veces."""
    acc = []
    c = (t1 - t0) / n
    for k in range(n):
        a = t0 + k * c
        for gid, v in grupos_vec:
            acc.append({"id": gid, "t": a, "durf": c * 0.86, "mover": v, "suave": "lineal"})
            acc.append({"id": gid, "t": a + c * 0.86, "dur": 0.0,
                        "mover": tuple(-x for x in v), "suave": "lineal"})
    return acc


ANILLO = [("agua_lejos", (PASO, 0, 0)), ("agua_der", (0, -PASO, 0)),
          ("agua_cerca", (-PASO, 0, 0)), ("agua_izq", (0, PASO, 0))]
ESCAPES = [(f"escape_{k}", (0, 0, 1.3)) for k in range(3)]


def _fans(vueltas, t=0.0, durf=1.0, suave="lineal"):
    return [{"id": f"fan_{i}", "t": t, "durf": durf, "girar": (0, 0, 360 * vueltas), "suave": suave}
            for i in range(N_FANS)]


def _luces(encender, t, paso=0.03):
    dy = -0.3 if encender else 0.3
    return [{"id": f"luces_{k}", "t": t + paso * k, "dur": 0.0, "mover": (0, dy, 0), "suave": "lineal"}
            for k in range(3)]


# --- Escenario -------------------------------------------------------------------
def _molino(x, y, e, k):
    h = 16 * e
    p = [cilindro((x, y, h / 2), 0.45 * e, h, "blanco", "ninguna"),
         cubo((x, y, h + 0.3 * e), (1.2 * e, 2.4 * e, 1.2 * e), "blanco", "ninguna"),
         esfera((x, y - 1.5 * e, h + 0.3 * e), 1.1 * e, "acero", "ninguna")]
    eje = (x, y - 1.5 * e, h + 0.3 * e)
    aspas = []
    for a in (10 + 37 * k, 130 + 37 * k, 250 + 37 * k):
        r = math.radians(a)
        punta = (eje[0] + 7.5 * e * math.sin(r), eje[1], eje[2] + 7.5 * e * math.cos(r))
        aspas.append(segmento(eje, punta, 0.3 * e, "blanco", "ninguna", tipo="cubo"))
    return p + grupo(f"molino_{k}", aspas, eje)


CIUDAD = [  # x, y, ancho, fondo, alto, color
    (-24, 40, 5, 5, 9, "azul_osc"), (-18, 44, 5, 5, 15, "morado"), (-12, 39, 5, 5, 11, "vidrio"),
    (-6, 45, 6, 5, 20, "azul_osc"), (0, 40, 5, 5, 13, "turquesa"), (6, 45, 5, 5, 17, "morado"),
    (12, 40, 5, 5, 10, "vidrio"), (18, 44, 5, 5, 14, "azul_osc"), (-15, 50, 6, 5, 12, "turquesa"),
    (9, 51, 6, 5, 9, "vidrio"),
]


def _ciudad():
    casas, luces = [], [[], [], []]
    for i, (x, y, w, d, h, color) in enumerate(CIUDAD):
        casas.append(cubo((x, y, h / 2), (w, d, h), color, "ninguna"))
        z = 1.6
        while z < h - 0.8:
            luces[i % 3].append(cubo((x, y - d / 2 - 0.03, z), (w - 1.0, 0.14, 0.7), "amarillo", "ninguna"))
            z += 1.9
    p = grupo("ciudad", casas, (-3, 44, 0))
    for k in range(3):
        p += grupo(f"ciudad_luces_{k}", luces[k], (-3, 44, 0))
    return p


def _trafico():
    p = []
    for gid, y, rumbo, x0, x1 in (("trafico_a", CARRETERA - 0.8, 0, -400, 70),
                                  ("trafico_b", CARRETERA + 0.8, 180, -70, 400)):
        fila, x, k = [], x0, 0
        while x < x1:
            if k % 5 == 3:
                fila += camion((x, y, 0.06), "blanco", rumbo, "ninguna", 1.2)
            else:
                fila += auto((x, y, 0.06), COLORES_AUTO[(k * 3 + rumbo) % 10], rumbo, "ninguna", 1.3)
            x += rnd.uniform(9, 20)
            k += 1
        p += grupo(gid, fila, (0, 0, 0))
    return p


def _calor():
    """Fundas rojas de los racks, escondidas bajo el suelo hasta que 'se recalientan'."""
    p = [cubo((x, y, 1.13 - 3.2), (1.08, 0.78, 1.76), "rojo", "ninguna") for x, y in _pos_racks()]
    return grupo("calor", p, (9, 0, 0))


def _pos_racks():
    return [(4.4 + 1.25 * i, -3.0 + 2.0 * j) for j in range(4) for i in range(8)]


def _vapor():
    p = []
    for k in range(10):
        d = rnd.uniform(1.6, 2.4)
        p.append(esfera((TORRE[0] + rnd.uniform(-0.4, 0.4), TORRE[1] + rnd.uniform(-0.4, 0.4),
                         -2.3 - 2.0 * k), (d, d, d * 0.85), "blanco", "ninguna"))
    return grupo("vapor", p, (TORRE[0], TORRE[1], 4.8))


def _escenario():
    p = [cubo((0, 0, -0.5), (1600, 1600, 1), "arena", "ninguna")]
    # Manchas de pasto seco y arbustos, fuera del campus
    for _ in range(46):
        x, y = rnd.uniform(-260, 260), rnd.uniform(-90, 260)
        if -80 < x < 150 and -32 < y < 66:
            continue
        p.append(esfera((x, y, 0), (rnd.uniform(14, 34), rnd.uniform(10, 24), 0.3),
                        rnd.choice(("pasto", "pasto", "pasto_osc")), "ninguna"))
    for _ in range(26):
        x, y = rnd.uniform(-110, 110), rnd.uniform(-55, 90)
        if -75 < x < 140 and -27 < y < 62:
            continue
        p += arbol((x, y, 0), rnd.uniform(1.2, 2.2))
    for ax in (-70, -52, -33, 30, 47, 66):
        p += arbol((ax + rnd.uniform(-3, 3), CARRETERA - 5 - rnd.uniform(0, 4), 0), rnd.uniform(1.3, 2.0))
    # Tierra agrietada
    for _ in range(34):
        x, y = rnd.uniform(-19, 21), rnd.uniform(-20, -5.5)
        p.append(cubo((x, y, 0.01), (rnd.uniform(1.2, 3.2), 0.12, 0.02), "roca", "ninguna",
                      (0, 0, rnd.uniform(0, 180))))
    # Carretera y camino de acceso
    p += [cubo((0, CARRETERA, 0.03), (900, 3.6, 0.06), "asfalto", "ninguna"),
          cubo((ACCESO, 10, 0.03), (2.8, 150, 0.06), "asfalto", "ninguna")]
    x = -150.0
    while x < 150:
        p.append(cubo((x, CARRETERA, 0.07), (1.8, 0.14, 0.02), "amarillo", "ninguna"))
        x += 5.0
    p += _trafico()
    p += grupo("nubes", nube((-70, 120, 46), 3.0) + nube((10, 160, 56), 3.6) + nube((90, 110, 44), 2.8)
               + nube((-160, 170, 60), 3.4) + nube((40, 60, 62), 2.4) + nube((-40, 30, 66), 2.2))
    for k, (x, y, e) in enumerate(MOLINOS):
        p += _molino(x, y, e, k)
    p += _ciudad()
    p += _calor()
    p += _vapor()
    return p


ESCENARIO = _escenario()


# --- Escena 1: la nave -----------------------------------------------------------
def _edificio():
    p = [cubo((0, 0, 0.1), (30.8, 9.8, 0.2), "concreto", "caer", t=0.10, altura_caida=10),
         cubo((-6, 0, 1.6), (18, 9, ALTO), "concreto", "caer", t=0.16, altura_caida=10),
         cubo((-6, 0, 3.15), (18.4, 9.4, 0.3), "acero", "caer", t=0.24),
         cubo((9, 4.35, 1.6), (12, 0.3, ALTO), "concreto", "caer", t=0.18),
         cubo((14.85, 0, 1.6), (0.3, 9, ALTO), "concreto", "caer", t=0.20),
         cubo((9, -0.1, 0.23), (11.6, 8.6, 0.06), "blanco", "aparecer", t=0.2, mudo=True)]
    for x, y in ((-12, 1.5), (-8, -1.5), (-4, 1.5), (0, -1.5)):
        p.append(cubo((x, y, 3.6), (1.8, 1.3, 0.6), "blanco", "aparecer", t=0.3, mudo=True))
    tapa = [cubo((9, -4.35, 1.6), (12, 0.3, ALTO), "concreto", "caer", t=0.22),
            cubo((9, 0, 3.15), (12.4, 9.4, 0.3), "acero", "caer", t=0.27)]
    for x, y in ((6, 1.5), (10, -1.5)):
        tapa.append(cubo((x, y, 3.6), (1.8, 1.3, 0.6), "blanco", "aparecer", t=0.32, mudo=True))
    for i in range(7):
        tapa.append(cubo((4.2 + 1.6 * i, -4.52, 1.9), (1.0, 0.12, 0.6), "amarillo", "aparecer",
                         t=0.60 + 0.015 * i, mudo=i % 3 > 0))
    p += grupo("tapa", tapa, (9, 0, 3))
    for i in range(11):
        p += grupo(f"luces_{i * 3 // 11}",
                   [cubo((-14 + 1.6 * i, -4.52, 1.9), (1.0, 0.12, 0.6), "amarillo", "aparecer",
                         t=0.44 + 0.015 * i, mudo=i % 3 > 0)], (0, 0, 0))
    return p


# --- Escena 2: racks y aire acondicionado -----------------------------------------
RACK = (5.65, -3.0)         # el rack que señalan las etiquetas


def _racks():
    p = []
    pos = _pos_racks()
    for k, (x, y) in enumerate(pos):
        t = 0.06 + 0.34 * k / len(pos)
        p.append(cubo((x, y, 0.26 + 0.85), (1.0, 0.7, 1.7), "negro", "caer", t=t, altura_caida=7,
                      mudo=k % 2 == 1))
        p.append(cubo((x, y - 0.36, 1.65), (0.6, 0.05, 0.12), "verde", "aparecer", t=t + 0.05, mudo=True))
    soplo = []
    for k, x in enumerate((5.0, 7.7, 10.3, 13.0)):
        p.append(cubo((x, 4.2, 3.35), (1.9, 0.9, 0.7), "blanco", "caer", t=0.42 + 0.02 * k, altura_caida=5))
        p.append(cubo((x, 3.73, 3.3), (1.5, 0.05, 0.25), "turquesa", "aparecer", t=0.5, mudo=True))
        for j in range(3):
            soplo.append(esfera((x, 3.3 - 1.3 * j, 2.9 - 0.45 * j), 0.5, "blanco", "aparecer",
                                t=0.52, mudo=True))
    p += grupo("soplo", soplo, (9, 3, 2.5))
    hx, hy = 9.4, -1.0
    p += grupo("humo", [esfera((hx, hy, 2.4), 0.8, "acero", "aparecer", t=0.74),
                        esfera((hx + 0.3, hy + 0.1, 3.2), 1.1, "acero", "aparecer", t=0.78),
                        esfera((hx - 0.2, hy - 0.1, 4.2), 1.4, "acero", "aparecer", t=0.82)], (hx, hy, 2.0))
    return p


# --- Escena 3: el chip y la placa fría (maqueta aparte) ---------------------------
def _chip():
    n = "ninguna"
    p = [cubo((MX, MY, 0.3), (26, 18, 0.6), "azul_osc", n),
         cubo((MX, MY, 0.85), (8, 8, 0.5), "acero", n),
         cubo((MX, MY, 1.4), (6, 6, 0.6), "verde", n)]
    for dx, dy, largo, giro in ((-8.5, 5.5, 7, 0), (-8, -6, 8, 0), (8, 6.2, 7, 0), (8.5, -5.5, 6, 0),
                                (-5.5, 7, 3, 90), (5.5, -7, 3, 90), (-10.5, 0, 3, 0), (10.5, 0, 3, 0)):
        p.append(cubo((MX + dx, MY + dy, 0.62), (largo, 0.25, 0.05), "dorado", n, (0, 0, giro)))
    for dx, dy in ((-9, 3), (-7, 3), (9, -3), (7, -3), (-9, -3.2), (9, 3.2)):
        p.append(cubo((MX + dx, MY + dy, 0.85), (1.4, 1.4, 0.5), "negro", n))
    for dx, dy in ((-6, -7.5), (-4.5, -7.5), (6, 7.5), (4.5, 7.5), (-11.5, 6.5), (11.5, -6.5)):
        p.append(cilindro((MX + dx, MY + dy, 1.1), 0.45, 1.0, "turquesa", n))
    p += grupo("chip_rojo", [cubo((MX, MY, 1.42), (6.08, 6.08, 0.66), "rojo", n)], (MX, MY, 1.75))
    p += grupo("calor_chip", [esfera((MX + dx, MY + dy, 2.5), 0.8, "naranja", "aparecer", t=0.02, mudo=True)
                              for dx, dy in ((-1.6, -1.2), (1.4, -1.6), (0, 0.4), (-1.2, 1.6), (1.8, 1.2))],
               (MX, MY, 2.5))
    # La placa fría y sus dos tubos
    p.append(cubo((MX, MY, 2.4), (4.2, 4.2, 1.3), "acero", "caer", t=0.18, altura_caida=11))
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.append(cilindro((MX + sx * 1.6, MY + sy * 1.6, 3.12), 0.25, 0.16, "dorado", "aparecer",
                              t=0.26, mudo=True))
    z = 2.4
    p += [segmento((MX - 14, MY, z), (MX - 2.1, MY, z), 0.42, "azul", "crecer", t=0.30),
          cilindro((MX - 14, MY, z / 2), 0.42, z, "azul", "crecer", t=0.30, mudo=True),
          esfera((MX - 14, MY, z), 0.95, "azul", "aparecer", t=0.30, mudo=True),
          segmento((MX + 2.1, MY, z), (MX + 14, MY, z), 0.42, "rojo", "crecer", t=0.36),
          cilindro((MX + 14, MY, z / 2), 0.42, z, "rojo", "crecer", t=0.40, mudo=True),
          esfera((MX + 14, MY, z), 0.95, "rojo", "aparecer", t=0.40, mudo=True)]
    p += grupo("flujo_azul", [esfera((MX - 14 + 2 * k, MY, z), 1.2, "vidrio", "aparecer", t=0.46, mudo=True)
                              for k in range(6)], (MX, MY, z))
    p += grupo("flujo_rojo", [esfera((MX + 2 + 2 * k, MY, z), 1.2, "naranja", "aparecer", t=0.46, mudo=True)
                              for k in range(6)], (MX, MY, z))
    return p


# --- Escena 4: torre evaporativa y depósito ----------------------------------------
def _aro(cx, cy, z, r, radio_tubo, color, anim, **extra):
    pts = [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)), z)
           for a in range(0, 361, 30)]
    return cadena(pts, radio_tubo, color, anim, **extra)


def _torre():
    tx, ty = TORRE
    dx, dy = DEPO
    p = [segmento((3.4, -4.1, 0.5), (14.4, -4.1, 0.5), 0.22, "rojo", "crecer", t=0.03),
         segmento((9, -4.1, 0.5), (9, -7, 0.5), 0.28, "rojo", "crecer", t=0.07)]
    torre = [segmento((9, -7, 0.5), (9, -9.4, 0.5), 0.28, "rojo", "crecer", t=0.10, mudo=True),
             cilindro((tx, ty, 0.9), 2.5, 1.8, "concreto", "crecer", t=0.12),
             cilindro((tx, ty, 2.6), 2.0, 1.6, "concreto", "crecer", t=0.17),
             cilindro((tx, ty, 4.1), 2.3, 1.4, "concreto", "crecer", t=0.22),
             cilindro((tx, ty, 4.82), 1.9, 0.06, "asfalto", "aparecer", t=0.28, mudo=True),
             segmento((dx + 2.1, dy, 0.4), (tx - 2.4, ty, 0.4), 0.2, "azul", "aparecer", t=0.34)]
    p += grupo("torre", torre, (tx, ty, 0))
    depo = [cilindro((dx, dy, 0.1), 2.35, 0.2, "concreto", "crecer", t=0.26)]
    for a in range(0, 360, 60):
        depo.append(cilindro((dx + 2.05 * math.cos(math.radians(a)), dy + 2.05 * math.sin(math.radians(a)), 2.0),
                             0.1, 3.8, "acero", "crecer", t=0.29, mudo=True))
    depo += _aro(dx, dy, 3.9, 2.05, 0.09, "acero", "aparecer", t=0.33, mudo=True)
    depo += _aro(dx, dy, 2.0, 2.05, 0.09, "acero", "aparecer", t=0.33, mudo=True)
    p += grupo("deposito", depo, (dx, dy, 0))
    p += grupo("agua_dep", [cilindro((dx, dy, 2.0), 1.9, 3.6, "azul", "crecer", t=0.31)], (dx, dy, 0))
    p += grupo("flujo_torre", [esfera((9, -4.3 - 1.5 * k, 0.5), 0.8, "naranja", "aparecer", t=0.3, mudo=True)
                               for k in range(4)], (9, -7, 0.5))
    return p


# --- Escena 5: circuito cerrado ------------------------------------------------------
def _circuito():
    r = 0.28
    esq = [(-RX, RY1, RZ), (RX, RY1, RZ), (RX, RY0, RZ), (-RX, RY0, RZ)]
    p = []
    for k in range(4):
        p.append(segmento(esq[k], esq[(k + 1) % 4], r, "azul", "crecer", t=0.10 + 0.06 * k))
        p.append(esfera(esq[k], 0.8, "azul", "aparecer", t=0.10 + 0.06 * k, mudo=True))
    for x in (-9, 0, 9):
        p.append(segmento((x, RY1, RZ), (x, 4.6, RZ), r, "azul", "aparecer", t=0.36, mudo=True))
    d, color, t = 0.9, "vidrio", 0.60
    n_x, n_y = int(2 * RX / PASO), int((RY1 - RY0) / PASO)
    p += grupo("agua_lejos", [esfera((-RX + PASO * i, RY1, RZ), d, color, "aparecer", t=t, mudo=True)
                              for i in range(n_x)], (0, RY1, RZ))
    p += grupo("agua_der", [esfera((RX, RY1 - PASO * i, RZ), d, color, "aparecer", t=t, mudo=True)
                            for i in range(n_y)], (RX, 0, RZ))
    p += grupo("agua_cerca", [esfera((RX - PASO * i, RY0, RZ), d, color, "aparecer", t=t, mudo=True)
                              for i in range(n_x)], (0, RY0, RZ))
    p += grupo("agua_izq", [esfera((-RX, RY0 + PASO * i, RZ), d, color, "aparecer", t=t, mudo=True)
                            for i in range(n_y)], (-RX, 0, RZ))
    # Camión cisterna (mira hacia +Y) y su manguera
    x, y = ACCESO, -34.0
    cis = [cubo((x, y, 0.45), (1.3, 5.0, 0.3), "asfalto", "aparecer", t=0.12),
           cilindro((x, y - 0.6, 1.35), 0.8, 3.6, "acero", "aparecer", (90, 0, 0), t=0.12, mudo=True),
           cubo((x, y + 1.9, 1.05), (1.4, 1.1, 1.3), "rojo", "aparecer", t=0.12, mudo=True),
           cubo((x, y + 2.2, 1.35), (1.2, 0.6, 0.5), "azul_osc", "aparecer", t=0.12, mudo=True)]
    p += grupo("cisterna", cis, (x, y, 0))
    p += grupo("manguera", [segmento((ACCESO + 0.7, -4.6, 1.2), (-RX, -4.6, RZ + 0.1), 0.16, "negro",
                                     "aparecer", t=0.40)], (-RX, -4.6, RZ))
    return p


# --- Escena 6: enfriadoras -------------------------------------------------------------
def _enfriadoras():
    p = [cubo((0, -11, 0.1), (32, 6.4, 0.2), "concreto", "caer", t=0.03, altura_caida=9),
         segmento((-14.5, -7, 0.5), (14.5, -7, 0.5), 0.28, "rojo", "crecer", t=0.09),
         segmento((-9, -4.6, 0.5), (-9, -7, 0.5), 0.28, "rojo", "aparecer", t=0.09, mudo=True)]
    n = 0
    for i, x in enumerate(COLS):
        for j, y in enumerate((FILA_A, FILA_B)):
            t = 0.14 + 0.36 * (i * 2 + j) / 20
            p.append(cubo((x, y, 0.85), (2.4, 1.6, 1.3), "blanco", "caer", t=t, altura_caida=6,
                          mudo=(i + j) % 2 == 1))
            p.append(cubo((x, y - 0.81, 0.8), (2.0, 0.05, 0.55), "azul_osc", "aparecer", t=t + 0.04, mudo=True))
            for sx in (-0.6, 0.6):
                p.append(cilindro((x + sx, y, 1.55), 0.52, 0.1, "negro", "aparecer", t=t + 0.04, mudo=True))
                aspas = [cubo((x + sx, y, 1.63), (0.95, 0.2, 0.06), "blanco", "aparecer", (0, 0, g),
                              t=t + 0.05, mudo=True) for g in (20, 110)]
                p += grupo(f"fan_{n}", aspas, (x + sx, y, 1.63))
                n += 1
        t = 0.2 + 0.36 * i / 10
        p += [segmento((x, -7, 0.5), (x, FILA_A + 0.8, 0.5), 0.2, "rojo", "aparecer", t=t, mudo=True),
              segmento((x, FILA_A - 0.8, 0.8), (x, FILA_B + 0.8, 0.8), 0.18, "acero", "aparecer", t=t, mudo=True),
              segmento((x, FILA_B - 0.8, 0.5), (x, RY0, RZ), 0.2, "azul", "aparecer", t=t, mudo=True)]
    return p


# --- Escena 7: subestación y línea de alta tensión --------------------------------------
CY_CABLE, Z_CABLE = 2.7, 8.85


def _torre_linea(x, t):
    p = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.append(segmento((x + sx * 1.3, sy * 1.3, 0), (x + sx * 0.3, sy * 0.3, 8.6), 0.14, "acero",
                              "crecer", t=t, mudo=sx + sy != 2))
    p += [cubo((x, 0, 9.9), (0.7, 0.7, 3.0), "acero", "aparecer", t=t + 0.03, mudo=True),
          cubo((x, 0, 9.5), (0.35, 6.0, 0.3), "acero", "aparecer", t=t + 0.03, mudo=True),
          cubo((x, 0, 11.0), (0.35, 3.6, 0.3), "acero", "aparecer", t=t + 0.03, mudo=True)]
    for sy in (-1, 1):
        p.append(cilindro((x, sy * CY_CABLE, 9.1), 0.12, 0.5, "blanco", "aparecer", t=t + 0.04, mudo=True))
    return p


def _electricidad():
    p = [cubo((27, 0, 0.08), (11, 13, 0.16), "roca", "caer", t=0.08, altura_caida=9)]
    for k, y in enumerate((-4, 0, 4)):
        t = 0.28 + 0.07 * k
        p += [cubo((25, y, 1.0), (2.0, 1.6, 1.7), "acero", "caer", t=t, altura_caida=6),
              cubo((23.85, y, 0.95), (0.25, 1.4, 1.2), "asfalto", "aparecer", t=t + 0.05, mudo=True),
              cubo((26.15, y, 0.95), (0.25, 1.4, 1.2), "asfalto", "aparecer", t=t + 0.05, mudo=True)]
        for dx in (-0.6, 0, 0.6):
            p.append(cilindro((25 + dx, y, 2.3), 0.12, 0.9, "blanco", "aparecer", t=t + 0.05, mudo=True))
    # Pórtico de llegada de la línea
    p += [cubo((30, -5, 2.75), (0.3, 0.3, 5.5), "acero", "crecer", t=0.52),
          cubo((30, 5, 2.75), (0.3, 0.3, 5.5), "acero", "crecer", t=0.52, mudo=True),
          cubo((30, 0, 5.5), (0.3, 10.6, 0.3), "acero", "aparecer", t=0.56)]
    for y in (-4, 0, 4):
        p.append(segmento((30, y, 5.4), (25.6, y, 2.75), 0.06, "negro", "aparecer", t=0.58, mudo=True))
    for k, x in enumerate(LINEA):
        p += _torre_linea(x, 0.60 + 0.035 * k)
    vano = []
    for sy in (-1, 1):
        y = sy * CY_CABLE
        pts = [(x, y, z) for x, z in parabola(30, 5.4, LINEA[0], Z_CABLE, n=5)]
        vano += cadena(pts, 0.07, "negro", "aparecer", t=0.82, mudo=True)
        for k, (x0, x1) in enumerate(zip(LINEA, LINEA[1:])):
            pts = [(x, y, z) for x, z in parabola(x0, Z_CABLE, x1, Z_CABLE, z_min=7.5, n=5)]
            p += cadena(pts, 0.07, "negro", "aparecer", t=0.83 + 0.012 * k, mudo=True)
    p += grupo("vano", vano, (LINEA[0], 0, Z_CABLE))
    # Acometida hasta la nave
    p.append(segmento((23.9, -2, 0.9), (15.0, -2, 0.9), 0.16, "amarillo", "crecer", t=0.88))
    return p


# --- Escena 8: apagón y turbinas de gas ---------------------------------------------------
Y_TURB = (-10.3, -12.75, -15.2)
Z_CHIM = 0.16 + 1.8 + 4.0


def _central():
    p = [cubo((28, -12.75, 0.08), (13.6, 8.6, 0.16), "concreto", "caer", t=0.50, altura_caida=9)]
    for k, y in enumerate(Y_TURB):
        t = 0.56 + 0.05 * k
        p += [cubo((23.2, y, 1.25), (1.6, 2.0, 2.2), "acero", "caer", t=t, altura_caida=6, mudo=True),
              cubo((25.1, y, 1.0), (2.0, 1.7, 1.7), "azul", "caer", t=t + 0.01, altura_caida=6, mudo=True),
              cubo((28.3, y, 0.95), (4.4, 1.5, 1.5), "blanco", "caer", t=t + 0.02, altura_caida=6),
              cubo((31.5, y, 1.06), (1.7, 1.7, 1.8), "acero", "caer", t=t + 0.03, altura_caida=6, mudo=True),
              cilindro((31.5, y, 1.96 + 2.0), 0.6, 4.0, "acero", "crecer", t=t + 0.07, mudo=True),
              cilindro((31.5, y, Z_CHIM - 0.25), 0.66, 0.3, "rojo", "aparecer", t=t + 0.12, mudo=True)]
        p += grupo(f"escape_{k}", [esfera((31.5, y, Z_CHIM - 0.5 + 1.3 * j), 0.9, "blanco", "aparecer",
                                          t=0.80, mudo=True) for j in range(3)], (31.5, y, Z_CHIM))
    p.append(segmento((22.4, -9.6, 0.9), (15.0, -3.4, 0.9), 0.16, "amarillo", "crecer", t=0.74))
    # El rayo
    rayo = cadena([(37.5, 0, 30), (35.2, 0, 23), (37.6, 0, 18), (35.4, 0, 12.5), (36.4, 0, 7.6)],
                  0.3, "amarillo", "aparecer", t=0.04, mudo=True)
    p += grupo("rayo", rayo, (36.4, 0, 7.6))
    return p


# --- Escena 9: los otros siete edificios, grúas y obreros ----------------------------------
def _copia(cx, cy, t):
    p = [cubo((cx, cy, 1.6), (30, 9, ALTO + 0.4), "concreto", "caer", t=t, altura_caida=12),
         cubo((cx, cy, 3.35), (30.4, 9.4, 0.3), "acero", "aparecer", t=t + 0.04, mudo=True),
         cubo((cx, cy - 4.52, 1.9), (27, 0.12, 0.6), "amarillo", "aparecer", t=t + 0.05, mudo=True),
         cubo((cx, cy - 7.2, 0.1), (31, 2.4, 0.2), "concreto", "aparecer", t=t + 0.03, mudo=True)]
    for dx in (-9, 0, 9):
        p.append(cubo((cx + dx, cy + 1, 3.8), (2.2, 1.4, 0.6), "blanco", "aparecer", t=t + 0.05, mudo=True))
    for x in COLS:
        p += [cubo((cx + x, cy - 7.2, 0.8), (2.3, 1.5, 1.2), "blanco", "aparecer", t=t + 0.06, mudo=True),
              cilindro((cx + x, cy - 7.2, 1.44), 0.55, 0.08, "negro", "aparecer", t=t + 0.06, mudo=True)]
    return p


GRUAS = [(-30.0, 27.0), (21.5, 42.0)]


def _grua(k, x, y, t):
    h = 19.0
    p = [cubo((x, y, h / 2), (0.9, 0.9, h), "amarillo", "crecer", t=t)]
    pluma = [cubo((x + 5.5, y, h), (17, 0.55, 0.55), "amarillo", "aparecer", t=t + 0.04, mudo=True),
             cubo((x - 2.4, y, h - 0.6), (1.6, 1.1, 1.1), "concreto", "aparecer", t=t + 0.04, mudo=True),
             cubo((x + 0.9, y, h - 0.7), (1.0, 0.9, 0.9), "blanco", "aparecer", t=t + 0.04, mudo=True),
             segmento((x + 11, y, h), (x + 11, y, h - 7), 0.07, "negro", "aparecer", t=t + 0.05, mudo=True),
             cubo((x + 11, y, h - 7.4), (1.6, 1.0, 0.8), "naranja", "aparecer", t=t + 0.05, mudo=True)]
    return p + grupo(f"pluma_{k}", pluma, (x, y, h))


def _obreros(gid, x0, x1, y0, y1, n, t):
    p = []
    for _ in range(n):
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        p += [cubo((x, y, 0.55), (0.6, 0.5, 1.0), "naranja", "aparecer", t=t, mudo=True),
              esfera((x, y, 1.3), 0.55, "amarillo", "aparecer", t=t, mudo=True)]
    return grupo(gid, p, ((x0 + x1) / 2, (y0 + y1) / 2, 0))


def _escala():
    p = []
    for k, (cx, cy) in enumerate(COPIAS):
        p += _copia(cx, cy, 0.08 + 0.06 * k)
    for k, (x, y) in enumerate(GRUAS):
        p += _grua(k, x, y, 0.03 + 0.03 * k)
    p += _obreros("obreros_a", -35, -24, -11, 3, 16, 0.02)
    p += _obreros("obreros_b", -35, -24, 8, 22, 14, 0.02)
    p += _obreros("obreros_c", -14, 10, 22.6, 25.2, 12, 0.02)
    obra = []
    for k in range(6):
        obra += camion((ACCESO, -64 + 9.0 * k, 0.06), ("blanco", "amarillo", "naranja")[k % 3], 90,
                       "aparecer", 1.3, t=0.0, mudo=True)
    p += grupo("camiones_obra", obra, (ACCESO, 0, 0))
    return p


def _ir_y_volver(gid, v, t0=0.05, tramo=0.3):
    return [{"id": gid, "t": t0 + tramo * k, "durf": tramo, "mover": tuple(x if k % 2 == 0 else -x for x in v)}
            for k in range(3)]


CHIP = {"centro": (MX, MY, 1.6), "distancia": 15, "altura": 22, "angulo": 292}

ESCENAS = [
    {   # 0 — gancho
        "es": "¿Cómo construyes un edificio que gasta tanta electricidad como una ciudad... "
              "y que, sin refrigeración, se recalentaría en cuestión de segundos?",
        "camara": {"centro": (-1, 14, 3), "distancia": 50, "altura": 17, "angulo": 264},
        "deriva": 8,
        "piezas": _edificio(),
        "acciones": (
            [{"id": "nubes", "t": 0.0, "hasta_fin": True, "velocidad": (0.9, 0, 0)},
             {"id": "trafico_a", "t": 0.0, "hasta_fin": True, "velocidad": (3.5, 0, 0)},
             {"id": "trafico_b", "t": 0.0, "hasta_fin": True, "velocidad": (-3.5, 0, 0)}]
            + [{"id": f"molino_{k}", "t": 0.0, "hasta_fin": True, "girar": (0, 360 * (22 + k % 3 * 3), 0)}
               for k in range(len(MOLINOS))]
            + [{"id": f"ciudad_luces_{k}", "t": 0.50 + 0.05 * k, "dur": 0.0, "mover": (0, 0.5, 0),
                "suave": "lineal", "sonido": "paso"} for k in range(3)]
        ),
        "etiquetas": [{"es": "ABILENE, TEXAS", "pos": (-6, 0, 3.3), "t": (0.62, 0.98)}],
    },
    {   # 1 — la nave con aire acondicionado
        "es": "Fácil: llenas una nave de chips y pones aire acondicionado. Pero cada armario quema "
              "hasta ciento treinta kilovatios. El aire no da abasto... y adiós.",
        "corte": True,
        "camara": {"centro": (9, -0.5, 1), "distancia": 16, "altura": 13, "angulo": 258},
        "camara_fin": {"centro": (9, -0.5, 1), "distancia": 14, "altura": 10, "angulo": 282},
        "piezas": _racks(),
        "acciones": (
            [{"id": "tapa", "t": 0.0, "durf": 0.05, "mover": (0, -3, 12), "suave": "acelera"},
             {"id": "tapa", "t": 0.05, "dur": 0.0, "quitar": True}]
            + _bucle([("soplo", (0, -1.3, -0.45))], 3, 0.54, 0.84)
            + [{"id": "soplo", "t": 0.85, "durf": 0.04, "quitar": True},
               {"id": "calor", "t": 0.56, "durf": 0.13, "mover": (0, 0, 3.2)},
               {"id": "humo", "t": 0.83, "durf": 0.15, "mover": (0, 0, 2.2), "suave": "frena"}]
        ),
        "avisos": [{"es": "¡SE RECALIENTA!", "t": (0.68, 0.97)}],
        "etiquetas": [{"es": "RACK", "pos": (RACK[0], RACK[1], 2.0), "t": (0.16, 0.42)},
                      {"es": "130 kW", "pos": (RACK[0] + 2.5, RACK[1], 2.0), "t": (0.46, 0.66)}],
    },
    {   # 2 — placa fría (maqueta del chip)
        "es": "Así que llevas líquido al chip: una placa fría pegada a cada procesador. A igual volumen, "
              "el agua se lleva unas tres mil quinientas veces más calor que el aire.",
        "corte": True,
        "camara": dict(CHIP),
        "camara_fin": {"centro": (MX, MY, 1.6), "distancia": 14, "altura": 18, "angulo": 304},
        "piezas": _chip(),
        "acciones": (
            # Fuera de plano: se recoge lo de las escenas anteriores
            [{"id": gid, "t": 0.0, "dur": 0.0, "quitar": True}
             for gid in ("ciudad", "ciudad_luces_0", "ciudad_luces_1", "ciudad_luces_2", "humo")]
            + [{"id": "calor", "t": 0.0, "dur": 0.0, "mover": (0, 0, -3.2)}]
            + _luces(False, 0.0, 0.0)
            + _bucle([("calor_chip", (0, 0, 1.3))], 2, 0.03, 0.17)
            + [{"id": "calor_chip", "t": 0.18, "dur": 0.15, "quitar": True},
               {"id": "chip_rojo", "t": 0.60, "durf": 0.16, "quitar": True}]
            + _bucle([("flujo_azul", (2, 0, 0)), ("flujo_rojo", (2, 0, 0))], 4, 0.48, 1.0)
        ),
        "etiquetas": [{"es": "PLACA FRÍA", "pos": (MX, MY, 3.1), "t": (0.28, 0.58)},
                      {"es": "x3.500", "pos": (MX - 6, MY, 2.9), "t": (0.70, 1.0)}],
    },
    {   # 3 — torre evaporativa: se acaba el agua
        "es": "Pero ahora el agua sale caliente. ¿Dónde tiras ese calor? Una torre de refrigeración lo "
              "evapora... y en Texas, donde el agua escasea, eso es derrocharla sin parar.",
        "corte": True,
        "camara": {"centro": (6.5, -9.5, 3.5), "distancia": 23, "altura": 11, "angulo": 248},
        "camara_fin": {"centro": (6, -10.5, 4.5), "distancia": 25, "altura": 10, "angulo": 262},
        "piezas": _torre(),
        "acciones": (
            [{"id": "vapor", "t": 0.18, "durf": 0.80, "velocidad": (0, 0, 2.6), "suave": "lineal"},
             {"id": "agua_dep", "t": 0.50, "durf": 0.44, "mover": (0, 0, -3.9), "suave": "lineal"}]
            + _bucle([("flujo_torre", (0, -1.5, 0))], 5, 0.33, 1.0)
        ),
        "avisos": [{"es": "¡SE ACABA EL AGUA!", "t": (0.60, 0.97)}],
        "etiquetas": [{"es": "TORRE EVAPORATIVA", "pos": (TORRE[0], TORRE[1] - 2.3, 4.0), "t": (0.30, 0.58)}],
    },
    {   # 4 — circuito cerrado
        "es": "Solución: un circuito cerrado. Lo llenas una sola vez, casi cuatro millones de litros por "
              "edificio, y el agua da vueltas durante años sin evaporarse.",
        "camara": {"centro": (-5, -4.5, 0), "distancia": 35, "altura": 25, "angulo": 207},
        "camara_fin": {"centro": (-6, -4.5, 0), "distancia": 33, "altura": 23, "angulo": 216},
        "piezas": _circuito(),
        "acciones": (
            [{"id": gid, "t": 0.02, "durf": 0.05, "quitar": True}
             for gid in ("torre", "vapor", "deposito", "agua_dep", "flujo_torre")]
            + [{"id": "cisterna", "t": 0.15, "durf": 0.23, "mover": (0, 30, 0), "suave": "frena"},
               {"id": "manguera", "t": 0.64, "durf": 0.03, "quitar": True},
               {"id": "cisterna", "t": 0.68, "durf": 0.3, "mover": (0, 70, 0), "suave": "acelera"}]
            + _bucle(ANILLO, 3, 0.64, 1.0)
        ),
        "etiquetas": [{"es": "CIRCUITO CERRADO", "pos": (-6, RY0, RZ + 0.3), "t": (0.12, 0.44)},
                      {"es": "3,8 MILLONES DE LITROS", "pos": (ACCESO, -4.6, 2.3), "t": (0.47, 0.66)}],
    },
    {   # 5 — enfriadoras
        "es": "Para enfriarla, fuera pones enfriadoras con ventiladores enormes, como el radiador de un "
              "coche. Solo en este campus hay unas seiscientas cuarenta.",
        "camara": {"centro": (-9, -10.5, 0.5), "distancia": 17, "altura": 11, "angulo": 236},
        "camara_fin": {"centro": (-2, -10, 0), "distancia": 30, "altura": 19, "angulo": 222},
        "piezas": _enfriadoras(),
        "acciones": (
            [{"id": "cisterna", "t": 0.0, "dur": 0.0, "quitar": True}]
            + _fans(8) + _bucle(ANILLO, 6)
        ),
        "etiquetas": [{"es": "ENFRIADORA", "pos": (COLS[1], FILA_A, 1.7), "t": (0.26, 0.60)},
                      {"es": "640", "pos": (COLS[4], FILA_B, 1.7), "t": (0.74, 1.0)}],
    },
    {   # 6 — subestación
        "es": "Ahora, electricidad: uno coma dos gigavatios, casi lo que gasta un millón de casas. "
              "Construyes tu propia subestación, conectada a la red de alta tensión de Texas.",
        "camara": {"centro": (15, -1.5, 1), "distancia": 27, "altura": 16, "angulo": 262},
        "camara_fin": {"centro": (30, 0, 3), "distancia": 40, "altura": 19, "angulo": 236},
        "piezas": _electricidad(),
        "acciones": _fans(8) + _bucle(ANILLO, 6) + _luces(True, 0.93, 0.02),
        "etiquetas": [{"es": "1,2 GW", "pos": (11, -1, 2.2), "t": (0.12, 0.42)},
                      {"es": "SUBESTACIÓN", "pos": (25, -4, 2.8), "t": (0.58, 0.98)}],
    },
    {   # 7 — apagón y turbinas de respaldo
        "es": "¿Y si se va la luz? Sin bombas ni ventiladores, en segundos todo se recalienta. "
              "Así que añades tu propia central de turbinas de gas como respaldo.",
        "corte": True,
        "camara": {"centro": (27, -2, 3), "distancia": 36, "altura": 19, "angulo": 250},
        "camara_fin": {"centro": (20, -7, 1), "distancia": 29, "altura": 20, "angulo": 262},
        "piezas": _central(),
        "acciones": (
            [{"id": "rayo", "t": 0.11, "dur": 0.0, "quitar": True},
             {"id": "vano", "t": 0.07, "durf": 0.06, "girar": (0, -24, 0), "suave": "acelera"}]
            + _luces(False, 0.09, 0.01)
            + _bucle(ANILLO, 1, 0.0, 0.11)
            + _fans(1.5, 0.0, 0.22, "frena")
            + [{"id": "calor", "t": 0.26, "durf": 0.14, "mover": (0, 0, 3.2)}]
            # Arrancan las turbinas: vuelve todo
            + _bucle(ESCAPES, 2, 0.80, 1.0)
            + _luces(True, 0.82, 0.02)
            + _fans(1.5, 0.80, 0.20, "acelera")
            + _bucle(ANILLO, 1, 0.84, 1.0)
            + [{"id": "calor", "t": 0.84, "durf": 0.10, "mover": (0, 0, -3.2)}]
        ),
        "sonidos": [{"tipo": "crash", "t": 0.05}],
        "avisos": [{"es": "¡APAGÓN!", "t": (0.08, 0.48)}],
        "etiquetas": [{"es": "TURBINAS DE GAS", "pos": (28.3, Y_TURB[1], 1.8), "t": (0.68, 0.85)},
                      {"es": "RESPALDO", "pos": (18.7, -6.5, 1.0), "t": (0.86, 1.0)}],
    },
    {   # 8 — ocho edificios
        "es": "Y lo repites: ocho edificios, unos trescientos setenta mil metros cuadrados, con más de "
              "cinco mil seiscientos obreros en la obra cada día.",
        "corte": True,
        "camara": {"centro": (-24, 18, 0), "distancia": 60, "altura": 36, "angulo": 262},
        "camara_fin": {"centro": (-26, 30, 0), "distancia": 110, "altura": 66, "angulo": 254},
        "piezas": _escala(),
        "acciones": (
            [{"id": "vano", "t": 0.0, "dur": 0.0, "girar": (0, 24, 0)},      # línea reparada
             {"id": "camiones_obra", "t": 0.0, "hasta_fin": True, "velocidad": (0, 4, 0)},
             {"id": "pluma_0", "t": 0.1, "hasta_fin": True, "girar": (0, 0, 110)},
             {"id": "pluma_1", "t": 0.1, "hasta_fin": True, "girar": (0, 0, -90)}]
            + _ir_y_volver("obreros_a", (0, 7, 0)) + _ir_y_volver("obreros_b", (-4, -5, 0))
            + _ir_y_volver("obreros_c", (9, 0, 0))
            + _fans(8) + _bucle(ANILLO, 6) + _bucle(ESCAPES, 6)
        ),
        "etiquetas": [{"es": "x8 EDIFICIOS", "pos": (-54, 17, 3.6), "t": (0.24, 0.58)},
                      {"es": "5.600 OBREROS", "pos": (-29.5, -1, 1.8), "t": (0.64, 1.0)}],
    },
    {   # 9 — final
        "es": "¡Bien! Has construido un centro de datos para IA. ¿Qué construimos mañana?",
        "final": True,
        "camara": {"centro": (-25, 30, 0), "distancia": 108, "altura": 62, "angulo": 250},
        "deriva": 14,
        "acciones": _fans(5) + _bucle(ANILLO, 4) + _bucle(ESCAPES, 4),
        "confeti": (-22, 16, 16),
    },
]
