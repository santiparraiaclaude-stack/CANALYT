"""¿Cómo se hace un puerto de contenedores? (el megapuerto de Chancay, Perú, 2024)

Historia de problema -> solución, contada como una maqueta "en corte": todo lo
que está al este de x = 0 (grupo "este") baja y desaparece cuando hace falta
ver por debajo del agua o del suelo, y vuelve a subir después. El barco, una
columna de pilotes y el túnel están justo en ese plano de corte.

Escala estilizada: en horizontal 1 unidad ~ 25 m (barco de 16 unidades); en
vertical la profundidad se exagera para que se lea (calado 1,5, cuenca
dragada a 1,9 ~ 17,8 m).

Datos del guion (investigador): portacontenedores de ~400 m, 17,8 m de calado
del puerto (el más profundo de Latinoamérica), rompeolas de casi 2,7 km con
18 000 acrópodos, ~1 200 pilotes de acero de unos 40 m, muelle de 1,5 km,
grúas pórtico STS de hasta 97 m que levantan más de 80 t y se controlan a
distancia, 40 vehículos eléctricos sin conductor conectados por 5G, 15 grúas
apiladoras automáticas sobre rieles, túnel de carga de 1,8 km del antepuerto
al muelle.

Guion (10 escenas del guion aprobado; la de las grúas va partida en 4 tomas para
poder cortar a la cabina y a la sala. El texto de la voz es exactamente el mismo):
 0  Gancho      Un barco de cuatrocientos metros llega a la costa de Perú, pero
                ahí no hay fondo para él. ¿Y cómo lo vacías con grúas casi sin
                nadie?                                                 [400 M]
 1  Encalla     Fácil: lo acercas a la playa y descargas. Pero el fondo sube, el
                casco toca la arena... y adiós: encallado.         ¡ENCALLADO!
 2  Dragado     Necesitas agua profunda. Dragas una cuenca y un canal. Así el
                puerto ofrece diecisiete coma ocho metros, el más profundo de
                Latinoamérica. Pero llegan las olas del Pacífico.
                                          ¡OLEAJE!  [CUENCA] [CANAL] [17,8 M]
 3  Rompeolas   Levantas un rompeolas de casi dos kilómetros setecientos. Lo
                cubres con dieciocho mil acrópodos: bloques de hormigón que se
                traban entre sí y rompen la ola.
                         ¡SE LO LLEVA!  [ROMPEOLAS 2,7 KM] [ACRÓPODOS]
 4  Muelle      ¿Dónde amarras? Clavas mil doscientos pilotes de acero, de unos
                cuarenta metros, y encima, el muelle: un kilómetro y medio para
                atracar. Pero cada contenedor pesa toneladas.
                                               [PILOTES] [40 M] [1,5 KM]
 5a Grúas       Montas grúas pórtico de hasta noventa y siete metros, que
                levantan más de ochenta toneladas.   [GRÚA STS] [97 M] [+80 T]
 5b Cabina     Se controlan a distancia,                    CABINA VACÍA
 5c Sala       desde una sala.                           [CONTROL REMOTO]
 5d La caja     Pero ¿adónde va cada caja?
 6  Vehículos   Cuarenta vehículos eléctricos sin conductor la llevan al patio,
                conectados por cinco G al cerebro del puerto. Pero llegan miles
                de cajas. ¿Dónde las apilas?
                                 ¡SIN CONDUCTOR!  [40 VEHÍCULOS] [5G]
 7  Apiladoras  Quince grúas apiladoras automáticas, sobre rieles, las ordenan
                en filas. Pero los camiones que vienen a recogerlas tendrían que
                cruzar toda la ciudad.        ¡ATASCO!  [GRÚA APILADORA] [15]
 8  Túnel       Excavas un túnel de un kilómetro ochocientos, solo para carga.
                Así los camiones van del antepuerto al muelle sin cruzar la
                ciudad.                            [TÚNEL 1,8 KM] [ANTEPUERTO]
 9  Final       ¡Bien! Has construido un puerto de contenedores, como el de
                Chancay. ¿Qué construimos mañana?
"""
import math

from piezas import (arbol, auto, barco, cadena, camion, cilindro, cubo, esfera,
                    grupo, nube, segmento, COLORES_AUTO)

TITULO = {"es": "¿CÓMO SE HACE UN\nPUERTO DE\nCONTENEDORES?"}
CAMARA = {"lente": 24}

# --- Medidas -------------------------------------------------------------------
ZB = -3.9          # fondo de la maqueta (arena); debajo, una capa de roca
ZR = -9.0          # base de madera de la maqueta
ZL = 1.2           # altura del terreno
ZP = 1.3           # cara de arriba del muelle y del patio
DRAGA = -1.9       # fondo de la cuenca dragada (17,8 m)
CALADO = 1.5

BX, BY = -17.3, -6.45            # barco atracado (centro, proa hacia +x)
GX = [-23.5, -17.0, -10.5]       # grúas STS
CX = GX[1]                       # la grúa que trabaja
CAJA_LOCAL = (0, 0.3, 2.85)      # el contenedor que se descarga (en el barco)
Y_CARRO_BARCO, Y_CARRO_MUELLE = BY, -3.0
Z_CARRO = 7.0
Z_SPR_ARRIBA = 4.2               # centro del spreader con la caja izada
Z_SPR_COGER = 3.16               # justo encima de la caja en el barco
Z_SPR_DEJAR = 1.84               # justo encima de la caja en el muelle

T_Y0, T_Y1 = 25, 41              # túnel (bajo el pueblo)
RA, RB = (20, 25), (41, 46)      # rampas: puerto y antepuerto
TZ = -0.9                        # suelo del túnel
TT = 0.5                         # techo del túnel
FX = -3.4                        # franja del corte para el túnel: x de FX a 0

COLORES_CAJA = ["rojo", "azul", "verde", "amarillo", "naranja", "turquesa",
                "blanco", "rosa", "morado"]


def _fondo(k):
    """Escalón k del fondo natural: y de -2.5(k+1) a -2.5k."""
    return -0.2 - 0.15 * k


# --- Barco ---------------------------------------------------------------------
B0 = (0.0, -66.0)                # el barco empieza mirando a la costa (+y)


def _pieza_barco(pos, dim, color, rot=(0, 0, 0)):
    return cubo((B0[0] + pos[0], B0[1] + pos[1], pos[2]), dim, color, "ninguna", rot)


def _barco_grande():
    p = [_pieza_barco((0, 0, -0.85), (2.6, 13.6, 1.3), "rojo"),
         _pieza_barco((0, 0, 0.7), (2.6, 13.6, 1.8), "azul_osc"),
         _pieza_barco((0, 6.8, -0.85), (1.84, 1.84, 1.3), "rojo", (0, 0, 45)),
         _pieza_barco((0, 6.8, 0.7), (1.84, 1.84, 1.8), "azul_osc", (0, 0, 45)),
         _pieza_barco((0, 0, 1.58), (2.62, 13.62, 0.06), "blanco"),
         _pieza_barco((0, -5.6, 2.6), (2.4, 1.6, 2.0), "blanco"),
         _pieza_barco((0, -5.1, 3.45), (3.2, 0.7, 0.35), "blanco"),
         _pieza_barco((0, -5.05, 3.2), (2.2, 0.05, 0.3), "azul_osc"),
         _pieza_barco((0, -6.2, 4.0), (0.7, 0.7, 0.9), "rojo")]
    for k in range(8):
        y = -3.6 + 1.3 * k
        for j in range(3):
            if (k, j) == (3, 2):
                continue                         # esa es la caja que se descarga
            color = COLORES_CAJA[(k * 3 + j * 5) % len(COLORES_CAJA)]
            p.append(_pieza_barco((0, y, 1.85 + 0.5 * j), (2.3, 1.2, 0.46), color))
    return p


def _caja():
    return [_pieza_barco(CAJA_LOCAL, (2.3, 1.2, 0.46), "naranja")]


def mueve_barco(**a):
    """Mismo movimiento para el barco y su caja (mismo pivote)."""
    return [dict(a, id="barco"), {k: v for k, v in dict(a, id="caja").items() if k != "sonido"}]


# --- Escenario -----------------------------------------------------------------
def _fondo_marino():
    p = [cubo((-189.985, -50, (ZR + ZB) / 2), (380.03, 400, ZB - ZR), "madera", "ninguna"),    # base de la maqueta
         cubo((-189.985, -140, (ZB - 3.0) / 2), (380.03, 180, -3.0 - ZB), "arena", "ninguna"),  # fondo profundo
         # cara del corte del agua: azul mate, para que se lea bien bajo el agua
         cubo((0.0075, -125, (ZB + 0) / 2), (0.015, 250, -ZB), "azul", "ninguna")]
    drag = []
    for k in range(20):
        y0, y1 = -2.5 * (k + 1), -2.5 * k
        h = _fondo(k)
        yc = (y0 + y1) / 2
        if k <= 4:
            x_drag = -30
        elif k <= 11:
            x_drag = -8
        else:
            x_drag = None
        xs_fin = x_drag if x_drag is not None else 0.03
        # parte que nunca se draga (de x=-380 hasta x_drag)
        p.append(cubo(((-380 + xs_fin) / 2, yc, (ZB + h) / 2), (380 + xs_fin, 2.5, h - ZB), "arena", "ninguna"))
        if x_drag is not None:
            ancho = 0.03 - x_drag
            xc = (x_drag + 0.03) / 2
            p.append(cubo((xc, yc, (ZB + DRAGA) / 2), (ancho, 2.5, DRAGA - ZB), "arena", "ninguna"))
            drag += grupo(f"drag{k}", [cubo((xc, yc, (DRAGA + h) / 2), (ancho - 0.01, 2.5, h - DRAGA),
                                            "arena", "ninguna")], (xc, yc, DRAGA))
    p += drag
    # el agua (opaca): de x = -380 a x = 0
    p.append(cubo((-190, -125, ZB / 2), (380, 250, -ZB), "agua", "ninguna"))
    return p


def _tierra():
    p = []
    # playa en pendiente suave (6 escalones) en toda la costa del oeste
    for i in range(6):
        top = 0.2 * (i + 1)
        p.append(cubo((-190 + 0.01, 0.5 + i, (ZB + top) / 2), (380, 1.0, top - ZB), "arena", "ninguna"))
    # meseta: oeste de la franja del túnel
    p.append(cubo(((-380 + FX) / 2, 78, (ZB + ZL) / 2), (380 + FX, 144, ZL - ZB), "arena", "ninguna"))
    # franja del corte (x de FX a 0): tierra normal fuera del túnel
    fx_c, fx_a = FX / 2, -FX + 0.02
    for y0, y1 in ((6, RA[0]), (RB[1], 150)):
        p.append(cubo((fx_c + 0.01, (y0 + y1) / 2, (ZB + ZL) / 2), (fx_a, y1 - y0, ZL - ZB), "arena", "ninguna"))
    # bajo el túnel y las rampas
    p.append(cubo((fx_c + 0.01, (RA[0] + RB[1]) / 2, (ZB + TZ) / 2), (fx_a, RB[1] - RA[0], TZ - ZB),
                  "roca", "ninguna"))
    # techo del túnel (bajo el pueblo)
    p.append(cubo((fx_c + 0.01, (T_Y0 + T_Y1) / 2, (TT + ZL) / 2), (fx_a, T_Y1 - T_Y0, ZL - TT), "arena", "ninguna"))
    # muro entre las dos galerías, con pasos de emergencia
    y = T_Y0
    while y < T_Y1 - 0.5:
        p.append(cubo((-1.7, y + 0.6, (TZ + TT) / 2), (0.2, 1.2, TT - TZ), "concreto", "ninguna"))
        y += 3.0
    # rampas (asfalto inclinado)
    largo = math.hypot(RA[1] - RA[0], ZP - TZ)
    a = math.atan2(ZP - TZ, RA[1] - RA[0])
    for (y0, y1), signo in ((RA, -1), (RB, 1)):       # A baja hacia +y, B sube hacia +y
        n_y, n_z = -math.sin(signo * a), math.cos(a)  # normal de la cara de arriba
        p.append(cubo((fx_c + 0.01, (y0 + y1) / 2 - n_y, (ZP + TZ) / 2 - n_z), (fx_a, largo + 0.3, 2.0),
                      "asfalto", "ninguna", (math.degrees(signo * a), 0, 0)))
    # suelo del túnel
    p.append(cubo((fx_c + 0.01, (T_Y0 + T_Y1) / 2, TZ + 0.03), (fx_a, T_Y1 - T_Y0, 0.06), "asfalto", "ninguna"))
    # relleno que se excava en la escena del túnel (rampas y galerías)
    p += grupo("relleno_rb", [cubo((fx_c + 0.02, (RB[0] + RB[1]) / 2, (TZ + ZL) / 2 + 0.01),
                                   (fx_a + 0.02, RB[1] - RB[0], ZL - TZ), "arena", "ninguna")],
               (fx_c, RB[0], TZ))
    p += grupo("relleno_ra", [cubo((fx_c + 0.02, (RA[0] + RA[1]) / 2, (TZ + ZL) / 2 + 0.01),
                                   (fx_a + 0.02, RA[1] - RA[0], ZL - TZ), "arena", "ninguna")],
               (fx_c, RA[1], TZ))
    n = 8
    paso = (T_Y1 - T_Y0) / n
    for i in range(n):
        yc = T_Y1 - paso * (i + 0.5)
        p += grupo(f"rel{i}", [cubo((fx_c + 0.02, yc, (TZ + TT) / 2), (fx_a + 0.02, paso + 0.01, TT - TZ),
                                    "roca", "ninguna")], (fx_c, yc - paso / 2, TZ))
    # cerros del desierto
    for x, y, e in ((-60, 90, (40, 30, 16)), (-20, 105, (50, 34, 20)), (-100, 60, (40, 40, 14)),
                    (-110, 110, (60, 40, 26)), (-55, 125, (60, 30, 22))):
        p.append(esfera((x, y, ZL), e, "roca", "ninguna"))
    for x, y, e in ((-75, 40, (22, 16, 7)), (-48, 70, (18, 14, 6))):
        p.append(esfera((x, y, ZL), e, "arena", "ninguna"))
    return p


def _este():
    """La parte de la maqueta al este del corte (x > 0). Baja y vuelve."""
    p = [cubo((125, -50, (ZR + ZB) / 2), (250, 400, ZB - ZR), "madera", "ninguna"),
         cubo((125, -125, ZB / 2), (250, 250, -ZB), "agua", "ninguna")]
    for i in range(6):
        top = 0.2 * (i + 1)
        p.append(cubo((125, 0.5 + i, (ZB + top) / 2), (250, 1.0, top - ZB), "arena", "ninguna"))
    p.append(cubo((125, 78, (ZB + ZL) / 2), (250, 144, ZL - ZB), "arena", "ninguna"))
    for x, y, e in ((30, 70, (40, 30, 14)), (60, 100, (50, 40, 22)), (22, 120, (40, 30, 18))):
        p.append(esfera((x, y, ZL), e, "roca", "ninguna"))
    p += arbol((8, 12, ZL), 1.0) + arbol((14, 9, ZL), 1.3)
    return grupo("este", p, (0, 0, 0))


def _pueblo():
    p = [cubo((-8, (RA[0] + RB[1]) / 2, ZL + 0.03), (3.0, RB[1] - RA[0], 0.06), "asfalto", "ninguna")]
    for y in (28.5, 35.5):
        p.append(cubo((-19, y, ZL + 0.03), (30, 2.0, 0.06), "asfalto", "ninguna"))
    casas = ["blanco", "amarillo", "rosa", "turquesa", "naranja", "arena", "blanco", "azul"]
    k = 0
    for bx0, bx1 in ((-33, -10), (-6, -4)):
        for by0, by1 in ((21.5, 27.5), (29.5, 34.5), (36.5, 44)):
            x = bx0 + 0.9
            while x < bx1 - 0.5:
                y = by0 + 0.9
                while y < by1 - 0.5:
                    alto = 0.8 + 0.6 * ((k * 7) % 3)
                    p.append(cubo((x, y, ZL + alto / 2), (1.5, 1.5, alto), casas[k % len(casas)], "ninguna"))
                    p.append(cubo((x, y, ZL + alto + 0.05), (1.55, 1.55, 0.1), "rojo" if k % 2 else "madera",
                                  "ninguna"))
                    k += 1
                    y += 2.2
                x += 2.2
    for x, y in ((-36, 25), (-36, 33), (-37, 40), (-12, 47.5), (-2.5, 48), (-30, 47)):
        p += arbol((x, y, ZL), 1.1)
    # antepuerto: explanada con camiones esperando
    p.append(cubo((-8, (RB[1] + 54) / 2, ZL + 0.05), (16, 54 - RB[1], 0.1), "concreto", "ninguna"))
    for i in range(4):
        p += camion((-13 + 2.6 * i, 52.5, ZL + 0.1), ["blanco", "azul", "verde", "amarillo"][i], 90, "ninguna", 0.9)
    return p


def _escenario():
    p = _fondo_marino() + _tierra() + _pueblo() + _este()
    p += grupo("barco", _barco_grande(), (B0[0], B0[1], 0))
    p += grupo("caja", _caja(), (B0[0], B0[1], 0))
    p += grupo("nubes", nube((-40, 30, 26), 1.8) + nube((-5, 70, 30), 2.2) + nube((-70, -20, 24), 1.5)
               + nube((20, -50, 28), 1.6))
    p += grupo("pesquero1", barco((-70, -42, 0), 0, "ninguna", 0.45, "azul"), (-70, -42, 0))
    p += grupo("pesquero2", barco((-95, -60, 0), 0, "ninguna", 0.45, "verde"), (-95, -60, 0))
    return p


ESCENARIO = _escenario()


# --- Piezas de cada escena -------------------------------------------------------
def _olas1():
    """Tren de olas del Pacífico (entra al final del dragado)."""
    p = [cilindro((-30, y, 0.05), 0.32, 110, "blanco", "aparecer", (0, 90, 0), t=0.7 + 0.01 * i, mudo=True)
         for i, y in enumerate((-62, -67, -72))]
    return grupo("olas1", p, (-30, -67, 0))


def _olas2():
    return grupo("olas2", [cilindro((-30, -62, 0.08), 0.42, 110, "blanco", "aparecer", (0, 90, 0), t=0.72,
                                    mudo=True)], (-30, -62, 0))


def _arena_salta():
    p = [esfera((0.4 + dx, -20.4 + dy, 0.25), 0.55, "arena", "aparecer", t=0.5 + 0.015 * i, mudo=True)
         for i, (dx, dy) in enumerate(((1.4, 0.3), (-1.2, 0.5), (0.8, -0.6), (1.9, -0.2), (-0.4, 1.0)))]
    return grupo("arena_salta", p, (0, -20.4, 0))


def _draga():
    p = [cubo((-4, -32, 0.35), (1.8, 4.0, 0.7), "amarillo", "aparecer", t=0.02),
         cubo((-4, -33.2, 1.1), (1.4, 1.2, 0.8), "blanco", "aparecer", t=0.03, mudo=True),
         segmento((-4, -30.5, 0.7), (-4, -28.4, -1.2), 0.15, "acero", "aparecer", t=0.04, mudo=True),
         cilindro((-3.2, -32.5, 1.6), 0.14, 1.6, "rojo", "aparecer", t=0.04, mudo=True)]
    return grupo("draga", p, (-4, -32, 0))


def _manchas_dragado():
    return [cubo((-15, -6.25, 0.015), (30, 12.5, 0.03), "azul_osc", "aparecer", t=0.42),
            cubo((-4, -21.25, 0.015), (8, 17.5, 0.03), "azul_osc", "aparecer", t=0.3)]


def _regla():
    return grupo("regla", _regla_piezas(), (0, -3.2, 0))


def _regla_piezas():
    p = [cubo((0.08, -3.2, (DRAGA + 0.6) / 2), (0.12, 0.25, 0.6 - DRAGA), "amarillo", "aparecer", t=0.6)]
    z = DRAGA
    while z < 0.55:
        p.append(cubo((0.15, -3.2, z), (0.04, 0.35, 0.05), "negro", "aparecer", t=0.62, mudo=True))
        z += 0.25
    return p


def _rocas_sueltas():
    p = []
    for g in range(4):
        piezas = []
        for i in range(4):
            x = -44 + 2.4 * (g * 4 + i)
            piezas.append(esfera((x, -30, 0.2 + 0.1 * (i % 2)), (2.4, 2.2, 1.6), "roca", "caer",
                                 t=0.02 + 0.012 * (g * 4 + i), mudo=(i % 2 == 1)))
        p += grupo(f"roca{g}", piezas, (-44 + 2.4 * (g * 4 + 1.5), -30, 0))
    return p


def _rompeolas():
    p = []
    # brazo que sale de la costa (x = -46) hacia el sur
    for i in range(4):
        y = -3.75 - 7.5 * i
        p.append(cubo((-46, y, 0.1), (2.2, 7.6, 2.2), "roca", "subir", (0, 45, 0), desde_abajo=3, mudo=i > 0))
    # brazo paralelo a la costa, abraza la cuenca
    xs = [-46 + 4 * i + 2 for i in range(10)]
    for i, x in enumerate(xs):
        p.append(cubo((x, -30, 0.1), (4.1, 2.2, 2.2), "roca", "subir", (45, 0, 0), desde_abajo=3, mudo=i % 3 != 0))
    p.append(cubo((-6.2, -30, 0.1), (2.6, 2.6, 2.4), "roca", "subir", (0, 0, 45), desde_abajo=3, mudo=True))
    return p


def _acropodos():
    p = []
    k = 0
    for i in range(22):
        x = -45 + 1.8 * i
        for fila, (dy, dz) in enumerate(((-1.0, 0.75), (-1.9, 0.15))):
            if x > -6 and fila == 1:
                continue
            rot = ((k * 37) % 90, (k * 53) % 90, (k * 71) % 90)
            p.append(cubo((x + 0.4 * fila, -30 + dy, dz), (0.85, 0.85, 0.85), "concreto", "caer", rot,
                          altura_caida=4, mudo=k % 4 != 0))
            k += 1
    return p


def _espuma():
    p = [esfera((-42 + 3.4 * i, -31.6, 0.4), (2.6, 1.6, 1.4 + 0.4 * (i % 2)), "blanco", "aparecer",
                t=0.885 + 0.004 * i, mudo=i > 0) for i in range(11)]
    return grupo("espuma", p, (-25, -31.6, 0))


def _pilotes():
    p = []
    xs = [-2.5 * i for i in range(14)]
    orden = sorted(((x, y) for x in xs for y in (-1.6, -4.4)), key=lambda q: (-q[0], q[1]))
    for k, (x, y) in enumerate(orden):
        p.append(cilindro((x, y, (-2.4 + 0.95) / 2), 0.25, 3.35, "acero", "subir", desde_abajo=-6,
                          t=0.05 + 0.4 * k / len(orden), mudo=k % 4 != 0))
    return p


def _muelle():
    p = []
    for i in range(8):
        x = -34 + 4.25 * (i + 0.5)
        p.append(cubo((x, -3.0, 1.1), (4.27, 4.0, 0.4), "concreto", "caer", altura_caida=4,
                      t=0.42 + 0.025 * i, mudo=i % 2 == 1))
    p.append(cubo((-17, -4.9, 1.33), (34, 0.15, 0.06), "amarillo", "aparecer", t=0.64, mudo=True))
    # patio (asfalto) detrás del muelle
    p.append(cubo((-18, 9.5, 1.15), (36, 21, 0.3), "asfalto", "subir", desde_abajo=1.5, t=0.63))
    for x in (-23.5, -10.5):
        p.append(cubo((x, 9.5, 1.31), (0.12, 20, 0.02), "blanco", "aparecer", t=0.66, mudo=True))
    # bolardos y cabos
    for x in (BX - 7.0, BX - 3, BX + 3, BX + 6.5):
        p.append(cilindro((x, -4.75, 1.45), 0.12, 0.3, "negro", "aparecer", t=0.83, mudo=True))
    for x0, x1 in ((BX - 6.0, BX - 7.0), (BX - 2.0, BX - 3), (BX + 2.0, BX + 3), (BX + 5.5, BX + 6.5)):
        p.append(segmento((x0, -5.35, 1.62), (x1, -4.75, 1.55), 0.05, "amarillo", "aparecer", t=0.86))
    return p


def _grua(c, k):
    p = []
    for y in (-1.5, -4.5):
        for dx in (-1.3, 1.3):
            p.append(cubo((c + dx, y, (ZP + Z_CARRO) / 2), (0.35, 0.35, Z_CARRO - ZP), "rojo", "crecer",
                          t=0.03 + 0.08 * k, mudo=True))
    t = 0.12 + 0.08 * k
    for dx in (-1.3, 1.3):
        p.append(cubo((c + dx, -3.0, Z_CARRO), (0.4, 3.4, 0.4), "rojo", "aparecer", t=t, mudo=True))
    for y in (-1.5, -4.5):
        p.append(cubo((c, y, 6.4), (2.95, 0.3, 0.3), "blanco", "aparecer", t=t, mudo=True))
    for dx in (-0.55, 0.55):
        p.append(segmento((c + dx, 3.2, 7.45), (c + dx, -12.5, 7.45), 0.2, "blanco", "crecer", tipo="cubo",
                          t=t + 0.03, mudo=dx > 0))
    for dx in (-1.3, 1.3):
        p.append(segmento((c + dx, -1.5, 7.2), (c + dx * 0.4, -3.0, 9.6), 0.13, "rojo", "aparecer", t=t + 0.05,
                          mudo=True))
        p.append(segmento((c + dx, -4.5, 7.2), (c + dx * 0.4, -3.0, 9.6), 0.13, "rojo", "aparecer", t=t + 0.05,
                          mudo=True))
    p.append(cubo((c, -3.0, 9.65), (1.2, 0.4, 0.3), "rojo", "aparecer", t=t + 0.06, mudo=True))
    for dx in (-0.5, 0.5):
        p.append(segmento((c + dx, -3.0, 9.6), (c + dx, -12.3, 7.7), 0.04, "acero", "aparecer", t=t + 0.08,
                          mudo=True))
        p.append(segmento((c + dx, -3.0, 9.6), (c + dx, 2.8, 7.7), 0.04, "acero", "aparecer", t=t + 0.08,
                          mudo=True))
    p.append(cubo((c, 2.2, 8.05), (1.6, 1.6, 0.9), "blanco", "aparecer", t=t + 0.07, mudo=True))
    # carro con cabina (siempre sobre el barco al principio)
    cab = Y_CARRO_BARCO
    carro = [cubo((c, cab, 6.95), (1.5, 1.1, 0.3), "amarillo", "aparecer", t=t + 0.1, mudo=True)]
    for dx in (-0.4, 0.4):
        carro.append(cilindro((c + dx, cab, Z_SPR_ARRIBA + 0.5 * (6.8 - Z_SPR_ARRIBA)), 0.03,
                              6.8 - Z_SPR_ARRIBA, "negro", "aparecer", t=t + 0.1, mudo=True))
    # cabina: suelo, techo, cuatro postes y una silla vacía
    kx = c + 1.0
    carro += [cubo((kx, cab, 6.0), (0.9, 0.9, 0.06), "blanco", "aparecer", t=t + 0.1, mudo=True),
              cubo((kx, cab, 6.75), (0.95, 0.95, 0.08), "blanco", "aparecer", t=t + 0.1, mudo=True)]
    for dx in (-0.42, 0.42):
        for dy in (-0.42, 0.42):
            carro.append(cubo((kx + dx, cab + dy, 6.38), (0.06, 0.06, 0.72), "blanco", "aparecer", t=t + 0.1,
                              mudo=True))
    carro += [cubo((kx, cab, 6.17), (0.3, 0.3, 0.06), "negro", "aparecer", t=t + 0.1, mudo=True),
              cubo((kx + 0.13, cab, 6.3), (0.05, 0.3, 0.3), "negro", "aparecer", t=t + 0.1, mudo=True),
              cubo((kx - 0.3, cab, 6.2), (0.15, 0.6, 0.2), "azul_osc", "aparecer", t=t + 0.1, mudo=True)]
    spr = [cubo((c, cab, Z_SPR_ARRIBA), (1.3, 2.4, 0.15), "amarillo", "aparecer", t=t + 0.1, mudo=True)]
    for dx in (-0.4, 0.4):
        largo = Z_SPR_ARRIBA - Z_SPR_DEJAR
        spr.append(cilindro((c + dx, cab, Z_SPR_ARRIBA + largo / 2), 0.03, largo, "negro", "aparecer",
                            t=t + 0.1, mudo=True))
    if k == 1:
        p += grupo("carro", carro, (c, cab, 6.95)) + grupo("spreader", spr, (c, cab, Z_SPR_ARRIBA))
    else:
        p += carro + spr
    return p


def _gruas():
    p = []
    for k, c in enumerate(GX):
        p += _grua(c, k)
    # rieles en el borde del muelle
    for y in (-1.5, -4.5):
        p.append(cubo((-17, y, ZP + 0.03), (34, 0.12, 0.06), "acero", "aparecer", t=0.01, mudo=True))
    return p


def _sala():
    """Sala de control remoto: se monta en el patio solo para esta toma."""
    x0, y0, z0 = CX - 2.0, 8.0, ZP
    t = 0.0
    p = [cubo((x0, y0, z0 + 0.05), (4.0, 3.0, 0.1), "concreto", "aparecer", t=t),
         cubo((x0, y0 + 1.45, z0 + 1.2), (4.0, 0.1, 2.3), "blanco", "aparecer", t=t, mudo=True),
         cubo((x0 - 1.95, y0, z0 + 1.2), (0.1, 3.0, 2.3), "blanco", "aparecer", t=t, mudo=True)]
    for i, dx in enumerate((-1.2, 0, 1.2)):
        p.append(cubo((x0 + dx, y0 + 1.37, z0 + 1.5), (1.05, 0.06, 0.7), "azul_osc", "aparecer", t=t, mudo=True))
        p.append(cubo((x0 + dx, y0 + 1.33, z0 + 1.5), (0.9, 0.04, 0.55), "turquesa", "aparecer", t=t, mudo=True))
    # en la pantalla del medio, una grúa con su caja
    p += [cubo((x0 - 0.2, y0 + 1.30, z0 + 1.45), (0.05, 0.02, 0.35), "rojo", "aparecer", t=t, mudo=True),
          cubo((x0 + 0.2, y0 + 1.30, z0 + 1.45), (0.05, 0.02, 0.35), "rojo", "aparecer", t=t, mudo=True),
          cubo((x0 + 0.0, y0 + 1.30, z0 + 1.65), (0.7, 0.02, 0.05), "rojo", "aparecer", t=t, mudo=True),
          cubo((x0 + 0.1, y0 + 1.30, z0 + 1.38), (0.2, 0.02, 0.1), "naranja", "aparecer", t=t, mudo=True)]
    p += [cubo((x0, y0 + 0.6, z0 + 0.7), (3.4, 0.8, 0.08), "madera", "aparecer", t=t, mudo=True),
          cubo((x0 - 1.5, y0 + 0.6, z0 + 0.35), (0.1, 0.7, 0.7), "madera", "aparecer", t=t, mudo=True),
          cubo((x0 + 1.5, y0 + 0.6, z0 + 0.35), (0.1, 0.7, 0.7), "madera", "aparecer", t=t, mudo=True)]
    # operador sentado
    p += [cubo((x0, y0 - 0.35, z0 + 0.45), (0.5, 0.5, 0.1), "negro", "aparecer", t=t, mudo=True),
          cubo((x0, y0 - 0.35, z0 + 0.22), (0.1, 0.1, 0.44), "negro", "aparecer", t=t, mudo=True),
          cubo((x0, y0 - 0.4, z0 + 0.82), (0.5, 0.32, 0.65), "azul", "aparecer", t=t, mudo=True),
          esfera((x0, y0 - 0.38, z0 + 1.32), 0.34, "piel", "aparecer", t=t, mudo=True),
          cubo((x0, y0 - 0.0, z0 + 0.55), (0.45, 0.5, 0.14), "azul_osc", "aparecer", t=t, mudo=True)]
    sala = grupo("sala", p, (x0, y0, z0))
    pal = [cubo((x0 + 0.55, y0 + 0.4, z0 + 0.78), (0.22, 0.22, 0.08), "negro", "aparecer", t=t, mudo=True),
           cilindro((x0 + 0.55, y0 + 0.4, z0 + 0.95), 0.03, 0.3, "negro", "aparecer", t=t, mudo=True),
           esfera((x0 + 0.55, y0 + 0.4, z0 + 1.12), 0.1, "rojo", "aparecer", t=t, mudo=True)]
    return sala + grupo("palanca", pal, (x0 + 0.55, y0 + 0.4, z0 + 0.8))


def _agv(nombre, x, y, color_caja, t, girado=False):
    if girado:      # aparcado de lado (a lo largo de x)
        return [cubo((x, y, ZP + 0.18), (2.6, 1.3, 0.24), "amarillo", "aparecer", t=t, mudo=True),
                cubo((x, y, ZP + 0.05), (2.4, 1.15, 0.1), "asfalto", "aparecer", t=t, mudo=True),
                cubo((x + 1.31, y, ZP + 0.2), (0.04, 0.9, 0.08), "verde", "aparecer", t=t, mudo=True)]
    p = [cubo((x, y, ZP + 0.18), (1.3, 2.6, 0.24), "amarillo", "aparecer", t=t, mudo=True),
         cubo((x, y, ZP + 0.05), (1.15, 2.4, 0.1), "asfalto", "aparecer", t=t, mudo=True),
         cubo((x, y + 1.31, ZP + 0.2), (0.9, 0.04, 0.08), "verde", "aparecer", t=t, mudo=True)]
    if color_caja:
        p.append(cubo((x, y, ZP + 0.36 + 0.23), (1.2, 2.3, 0.46), color_caja, "aparecer", t=t, mudo=True))
    return grupo(nombre, p, (x, y, ZP)) if nombre else p


def _vehiculos():
    p = []
    p += _agv("agv1", CX, 6.0, None, 0.0)
    p += _agv("agv2", GX[0], -3.0, "azul", 0.0)
    p += _agv("agv3", GX[2], -3.0, "verde", 0.01)
    p += _agv("agv4", (GX[0] + GX[1]) / 2, 7.0, None, 0.01)
    p += _agv("agv5", (GX[1] + GX[2]) / 2, 7.0, None, 0.02)
    for i in range(4):
        p += _agv(None, -21.5 + 3.0 * i, 10.7, None, 0.02, girado=True)
    # antena 5G y torre de control
    ax, ay = ANT
    p += [cilindro((ax, ay, ZP + 3.0), 0.12, 6.0, "acero", "crecer", t=0.3),
          cubo((ax, ay, ZP + 6.1), (0.5, 0.5, 0.3), "blanco", "aparecer", t=0.33, mudo=True),
          cubo((-5.5, 9.0, ZP + 2.0), (1.6, 1.6, 4.0), "blanco", "crecer", t=0.3, mudo=True),
          cubo((-5.5, 9.0, ZP + 4.4), (2.2, 2.2, 0.8), "vidrio", "aparecer", t=0.34, mudo=True),
          cubo((-5.5, 9.0, ZP + 4.9), (2.4, 2.4, 0.2), "rojo", "aparecer", t=0.35, mudo=True)]
    for i in range(3):
        pts = [(ax + 0.6 * math.cos(a * math.pi / 8), ay + 0.6 * math.sin(a * math.pi / 8), ZP + 6.2)
               for a in range(17)]
        p += grupo(f"onda{i}", cadena(pts, 0.025, "turquesa", "aparecer", t=0.38 + 0.08 * i, mudo=True),
                   (ax, ay, ZP + 6.2))
    # cajas desordenadas que se acumulan
    des = []
    k = 0
    for i in range(18):
        x = -33 + (i * 7.3) % 29
        y = 12.5 + (i * 3.1) % 6.5
        rot = (0, (k * 11) % 9 - 4, (k * 47) % 70 - 35)
        des.append(cubo((x, y, ZP + 0.23 + 0.46 * (i % 3 == 0)), (2.3, 1.2, 0.46),
                        COLORES_CAJA[i % len(COLORES_CAJA)], "caer", rot, altura_caida=5, mudo=i % 3 != 0,
                        t=0.74 + 0.012 * i))
        k += 1
    p += grupo("desorden", des, (-18, 15.5, ZP))
    return p


ANT = (-8.4, 2.0)               # antena 5G
FILAS_Y = [(13.2, "a"), (17.6, "b")]


def _apiladoras():
    p = []
    # rieles
    for yb, _ in FILAS_Y:
        for dy in (-1.9, 1.9):
            p.append(cubo((-18, yb + dy, ZP + 0.03), (34, 0.12, 0.06), "acero", "aparecer", t=0.0, mudo=True))
    for i, (yb, _) in enumerate(FILAS_Y):
        x0 = -34.0
        rmg = []
        for dy in (-1.9, 1.9):
            for dx in (-0.6, 0.6):
                rmg.append(cubo((x0 + dx, yb + dy, ZP + 1.6), (0.25, 0.25, 3.2), "naranja", "crecer",
                                t=0.02 + 0.03 * i, mudo=True))
        rmg += [cubo((x0, yb, ZP + 3.3), (1.6, 4.3, 0.35), "naranja", "aparecer", t=0.06 + 0.03 * i),
                cubo((x0, yb, ZP + 2.9), (0.9, 1.0, 0.3), "amarillo", "aparecer", t=0.07 + 0.03 * i, mudo=True)]
        p += grupo(f"rmg{i}", rmg, (x0, yb, ZP))
    # pilas ordenadas por colores
    orden = ["rojo", "azul", "verde", "amarillo", "naranja", "turquesa"]
    for i, (yb, _) in enumerate(FILAS_Y):
        for col in range(9):
            x = -32 + 2.6 * col + 1.3
            color = orden[(col // 2 + i * 3) % len(orden)]
            for fila, dy in enumerate((-0.65, 0.65)):
                for nivel in range(2 + (col + fila) % 2):
                    t = 0.1 + 0.4 * col / 9 + 0.015 * nivel
                    p.append(cubo((x, yb + dy, ZP + 0.23 + 0.48 * nivel), (2.3, 1.2, 0.46), color, "caer",
                                  altura_caida=2.5, t=t, mudo=not (nivel == 0 and fila == 0 and col % 3 == 0)))
    # camiones atascados en la calle del pueblo
    cam = []
    for i in range(9):
        cam += camion((-7.3 if i % 2 else -8.7, 21.5 + 2.7 * i, ZL), ["blanco", "azul", "verde", "amarillo",
                                                                     "rosa"][i % 5], -90 if i % 2 else 90,
                      "aparecer", 0.85, t=0.55 + 0.02 * i, mudo=i % 3 != 0)
    for i, (x, y) in enumerate(((-14, 28.6), (-22, 35.3), (-27, 28.2), (-17, 35.7))):
        cam += auto((x, y, ZL), COLORES_AUTO[i + 2], 0, "aparecer", 0.8, t=0.6 + 0.02 * i, mudo=True)
    p += grupo("atasco", cam, (-8, 33, ZL))
    return p


def _tuneladora():
    p = []
    for x in (-0.8, -2.6):
        p += [cilindro((x, 45, -0.2), 0.62, 2.2, "amarillo", "aparecer", (90, 0, 0), t=0.03),
              cilindro((x, 43.8, -0.2), 0.66, 0.2, "acero", "aparecer", (90, 0, 0), t=0.03, mudo=True)]
    return grupo("tbm", p, (-1.7, 45, -0.2))


def _camiones_tunel():
    p = []
    for i in range(4):
        y = 49 + 3.0 * i
        p += grupo(f"ct{i}", camion((-0.8, y, ZP), ["blanco", "azul", "amarillo", "verde"][i], -90,
                                    "aparecer", 0.85, t=0.45, mudo=True), (-0.8, y, ZP))
    for i in range(2):
        y = 15 - 3.0 * i
        p += grupo(f"cv{i}", camion((-2.6, y, ZP), ["rojo", "blanco"][i], 90, "aparecer", 0.85,
                                    t=0.45, mudo=True), (-2.6, y, ZP))
    return p


RUTA_IDA = [(RB[1], ZP), (RB[0], TZ), (T_Y0, TZ), (RA[0], ZP), (10, ZP)]       # antepuerto -> patio
RUTA_VUELTA = [(RA[0], ZP), (RA[1], TZ), (T_Y1, TZ), (RB[1], ZP), (52, ZP)]    # patio -> antepuerto


# --- Cámaras ------------------------------------------------------------------
W = {"centro": (-18, -1, 0), "distancia": 44, "altura": 30, "angulo": 240}


def _quitar_este(t, dur=0.06):
    return [{"id": "este", "t": t, "durf": dur, "mover": (0, 0, -14), "suave": "acelera"},
            {"id": "este", "t": t + dur + 0.005, "dur": 0.05, "quitar": True}]


def _poner_este(t, dur=0.1):
    return [{"id": "este", "t": t, "dur": 0.05, "escala": 1000.0},
            {"id": "este", "t": t + 0.01, "durf": dur, "mover": (0, 0, 14), "suave": "frena"}]


ESCENAS = [
    {   # 0 — gancho
        "es": "Un barco de cuatrocientos metros llega a la costa de Perú, pero ahí no hay fondo para él. "
              "¿Y cómo lo vacías con grúas casi sin nadie?",
        "camara": {"centro": (0, -64, 1.0), "distancia": 22, "altura": 6, "angulo": 330},
        "camara_fin": {"centro": (0, -40, -1.6), "distancia": 18, "altura": 2.4, "angulo": 335},
        "acciones": (mueve_barco(t=0.0, durf=1.0, mover=(0, 21, 0), suave="lineal")
                     + _quitar_este(0.42)) + [
            {"id": "nubes", "t": 0.0, "hasta_fin": True, "velocidad": (0.35, 0, 0)},
            {"id": "pesquero1", "t": 0.0, "hasta_fin": True, "velocidad": (0.45, 0, 0)},
            {"id": "pesquero2", "t": 0.0, "hasta_fin": True, "velocidad": (0.35, 0, 0)},
        ],
        "etiquetas": [{"es": "400 M", "pos": (0, -62, 3.6), "t": (0.08, 0.3), "alto": 3, "tam": 1.1}],
    },
    {   # 1 — encalla
        "es": "Fácil: lo acercas a la playa y descargas. Pero el fondo sube, el casco toca la arena... "
              "y adiós: encallado.",
        "camara": {"centro": (0, -24, -0.8), "distancia": 16, "altura": 1.6, "angulo": 20},
        "piezas": _arena_salta(),
        "acciones": (mueve_barco(t=0.06, durf=0.42, mover=(0, 16.3, 0), suave="frena")
                     + mueve_barco(t=0.49, durf=0.06, girar=(2.5, 3, 0), sonido="crash")
                     + mueve_barco(t=0.58, durf=0.06, girar=(0, -2, 0))
                     + mueve_barco(t=0.66, durf=0.06, girar=(0, 1.5, 0))
                     + [{"id": "arena_salta", "t": 0.5, "durf": 0.18, "mover": (0, 0, 0.8), "suave": "frena"},
                        {"id": "arena_salta", "t": 0.7, "durf": 0.1, "quitar": True}]),
        "avisos": [{"es": "¡ENCALLADO!", "t": (0.55, 0.98)}],
    },
    {   # 2 — dragado
        "es": "Necesitas agua profunda. Dragas una cuenca y un canal. Así el puerto ofrece diecisiete coma ocho "
              "metros, el más profundo de Latinoamérica. Pero llegan las olas del Pacífico.",
        "camara": {"centro": (-5, -13, -0.5), "distancia": 26, "altura": 13, "angulo": 40},
        "camara_fin": {"centro": (-1.5, -6, -1.0), "distancia": 15, "altura": 5, "angulo": 35},
        "piezas": _draga() + _manchas_dragado() + _regla() + _olas1(),
        "acciones": ([{"id": "draga", "t": 0.06, "durf": 0.3, "mover": (0, 26, 0), "suave": "lineal"},
                      {"id": "draga", "t": 0.36, "durf": 0.14, "mover": (-22, 0, 0), "girar": (0, 0, 90)},
                      {"id": "draga", "t": 0.52, "durf": 0.06, "quitar": True}]
                     + [{"id": f"drag{k}", "t": 0.08 + 0.3 * (11 - k) / 11, "durf": 0.05, "mover": (0, 0, -0.3),
                         "quitar": True} for k in range(12)]
                     + mueve_barco(t=0.52, durf=0.07, girar=(-2.5, -2.5, 0))
                     + mueve_barco(t=0.58, durf=0.2, mover=(0, 15.7, 0))
                     + [{"id": "olas1", "t": 0.72, "durf": 0.28, "mover": (0, 20, 0), "suave": "lineal"}]),
        "avisos": [{"es": "¡OLEAJE!", "t": (0.8, 0.99)}],
        "etiquetas": [{"es": "CANAL", "pos": (-4, -22, 0), "t": (0.22, 0.42), "tam": 1.1, "alto": 4},
                      {"es": "CUENCA", "pos": (-14, -7, 0), "t": (0.42, 0.6), "tam": 1.1, "alto": 4},
                      {"es": "17,8 M", "pos": (0.1, -3.2, -0.8), "t": (0.64, 0.82), "alto": 2.2, "tam": 0.75}],
    },
    {   # 3 — rompeolas y acrópodos
        "es": "Levantas un rompeolas de casi dos kilómetros setecientos. Lo cubres con dieciocho mil acrópodos: "
              "bloques de hormigón que se traban entre sí y rompen la ola.",
        "camara": {"centro": (-24, -20, 0), "distancia": 38, "altura": 30, "angulo": 255},
        "camara_fin": {"centro": (-22, -24, 0), "distancia": 30, "altura": 20, "angulo": 268},
        "piezas": _rocas_sueltas() + _rompeolas() + _acropodos() + _espuma() + _olas2(),
        "ventana": (0.4, 0.62),
        "acciones": (_poner_este(0.0) + [
            {"id": "regla", "t": 0.0, "dur": 0.3, "quitar": True},
            {"id": "olas1", "t": 0.0, "durf": 0.2, "mover": (0, 12, 0), "suave": "lineal"},
            {"id": "olas1", "t": 0.2, "durf": 0.14, "mover": (0, 12, 0), "suave": "lineal"},
            {"id": "olas1", "t": 0.28, "durf": 0.06, "quitar": True},
        ] + [{"id": f"roca{g}", "t": 0.2 + 0.015 * g, "durf": 0.12,
              "mover": (1.5 * (g - 1.5), 6 + 2 * (g % 2), -1.5), "girar": (40 + 20 * g, 25 * g, 0),
              "sonido": "crash" if g == 0 else None} for g in range(4)]
          + [{"id": f"roca{g}", "t": 0.34, "durf": 0.05, "quitar": True} for g in range(4)]
          + mueve_barco(t=0.3, durf=0.05, girar=(0, 4, 0))
          + mueve_barco(t=0.35, durf=0.06, girar=(0, -7, 0))
          + mueve_barco(t=0.41, durf=0.06, girar=(0, 3, 0))
          + mueve_barco(t=0.5, durf=0.18, mover=(-10, -2, 0), girar=(0, 0, -90))
          + [{"id": "olas2", "t": 0.78, "durf": 0.1, "mover": (0, 30.4, 0), "suave": "lineal"},
             {"id": "olas2", "t": 0.88, "durf": 0.04, "quitar": True, "sonido": "splash"},
             {"id": "espuma", "t": 0.89, "durf": 0.06, "mover": (0, 0, 0.6), "suave": "frena"},
             {"id": "espuma", "t": 0.95, "durf": 0.05, "quitar": True}]),
        "avisos": [{"es": "¡SE LO LLEVA!", "t": (0.21, 0.4)}],
        "etiquetas": [{"es": "ROMPEOLAS 2,7 KM", "pos": (-20, -30, 1.2), "t": (0.44, 0.7), "alto": 4},
                      {"es": "ACRÓPODOS", "pos": (-30, -31, 0.8), "t": (0.7, 1.0), "alto": 3}],
    },
    {   # 4 — pilotes y muelle
        "es": "¿Dónde amarras? Clavas mil doscientos pilotes de acero, de unos cuarenta metros, y encima, el muelle: "
              "un kilómetro y medio para atracar. Pero cada contenedor pesa toneladas.",
        "camara": {"centro": (0, -3, -0.8), "distancia": 12, "altura": 2.2, "angulo": 355},
        "camara_fin": {"centro": (-16, -4, 1.0), "distancia": 34, "altura": 17, "angulo": 300},
        "corte": True,
        "piezas": _pilotes() + _muelle(),
        "acciones": (_quitar_este(0.0, 0.03) + _poner_este(0.48)
                     + mueve_barco(t=0.66, durf=0.16, mover=(BX + 10, BY + 15, 0), suave="frena")),
        "etiquetas": [{"es": "PILOTES", "pos": (0, -1.6, 0.6), "t": (0.12, 0.29), "alto": 1.8, "tam": 0.6},
                      {"es": "40 M", "pos": (0, -4.4, -1.0), "t": (0.31, 0.48), "alto": 3.4, "tam": 0.6},
                      {"es": "1,5 KM", "pos": (-17, -3, 1.4), "t": (0.62, 0.9), "alto": 3.5}],
    },
    {   # 5a — grúas STS
        "es": "Montas grúas pórtico de hasta noventa y siete metros, que levantan más de ochenta toneladas.",
        "camara": {"centro": (-17, -4, 4.5), "distancia": 24, "altura": 6, "angulo": 300},
        "camara_fin": {"centro": (-17, -5, 4.0), "distancia": 19, "altura": 4, "angulo": 312},
        "piezas": _gruas(),
        "acciones": [
            {"id": "spreader", "t": 0.56, "durf": 0.12, "mover": (0, 0, Z_SPR_COGER - Z_SPR_ARRIBA)},
            {"id": "spreader", "t": 0.7, "durf": 0.14, "mover": (0, 0, Z_SPR_ARRIBA - Z_SPR_COGER),
             "sonido": "subida"},
            {"id": "caja", "t": 0.7, "durf": 0.14, "mover": (0, 0, Z_SPR_ARRIBA - Z_SPR_COGER)},
        ],
        "etiquetas": [{"es": "GRÚA STS", "pos": (GX[2], -12.4, 7.5), "t": (0.2, 0.4), "alto": 1.4, "tam": 0.8},
                      {"es": "97 M", "pos": (CX, -3.0, 9.8), "t": (0.4, 0.66), "alto": 2.0},
                      {"es": "+80 T", "pos": (CX, BY, 3.9), "t": (0.8, 1.0), "alto": 1.2, "tam": 0.8}],
    },
    {   # 5b — la cabina, vacía (corte)
        "es": "Se controlan a distancia,",
        "camara": {"centro": (CX + 1.1, BY, 6.3), "distancia": 3.3, "altura": 0.7, "angulo": 275},
        "camara_fin": {"centro": (CX + 1.1, BY, 6.3), "distancia": 3.0, "altura": 0.6, "angulo": 285},
        "corte": True,
        "piezas": _sala(),
        "avisos": [{"es": "CABINA VACÍA", "t": (0.08, 0.95)}],
    },
    {   # 5c — la sala de control remoto (corte)
        "es": "desde una sala.",
        "camara": {"centro": (CX - 2.0, 8.6, 2.3), "distancia": 5.2, "altura": 1.6, "angulo": 280},
        "camara_fin": {"centro": (CX - 2.0, 8.6, 2.2), "distancia": 4.8, "altura": 1.5, "angulo": 290},
        "corte": True,
        "acciones": [
            {"id": "carro", "t": 0.2, "durf": 0.75, "mover": (0, Y_CARRO_MUELLE - Y_CARRO_BARCO, 0)},
            {"id": "spreader", "t": 0.2, "durf": 0.75, "mover": (0, Y_CARRO_MUELLE - Y_CARRO_BARCO, 0)},
            {"id": "caja", "t": 0.2, "durf": 0.75, "mover": (0, Y_CARRO_MUELLE - Y_CARRO_BARCO, 0)},
            {"id": "palanca", "t": 0.25, "durf": 0.2, "girar": (-18, 0, 0)},
            {"id": "palanca", "t": 0.6, "durf": 0.2, "girar": (18, 0, 0)},
        ],
        "etiquetas": [{"es": "CONTROL REMOTO", "pos": (CX - 2.0, 9.37, ZP + 1.8), "t": (0.15, 1.0), "alto": 0.9}],
    },
    {   # 5d — la caja en el muelle
        "es": "Pero ¿adónde va cada caja?",
        "camara": {"centro": (CX, -3.0, 2.4), "distancia": 9, "altura": 3.0, "angulo": 60},
        "corte": True,
        "acciones": [
            {"id": "sala", "t": 0.0, "dur": 0.05, "quitar": True},
            {"id": "palanca", "t": 0.0, "dur": 0.05, "quitar": True},
            {"id": "spreader", "t": 0.04, "durf": 0.4, "mover": (0, 0, Z_SPR_DEJAR - Z_SPR_ARRIBA)},
            {"id": "caja", "t": 0.04, "durf": 0.4, "mover": (0, 0, Z_SPR_DEJAR - Z_SPR_ARRIBA), "sonido": "golpe",
             "sonido_en": 1.0},
            {"id": "spreader", "t": 0.5, "durf": 0.3, "mover": (0, 0, Z_SPR_ARRIBA - Z_SPR_DEJAR)},
            {"id": "caja", "t": 0.75, "durf": 0.06, "girar": (0, 0, 8)},
            {"id": "caja", "t": 0.83, "durf": 0.06, "girar": (0, 0, -8)},
        ],
    },
    {   # 6 — vehículos sin conductor
        "es": "Cuarenta vehículos eléctricos sin conductor la llevan al patio, conectados por cinco G al cerebro "
              "del puerto. Pero llegan miles de cajas. ¿Dónde las apilas?",
        "camara": {"centro": (-16, 4, 1.5), "distancia": 19, "altura": 12, "angulo": 95},
        "camara_fin": {"centro": (-16, 5, 1.5), "distancia": 24, "altura": 16, "angulo": 100},
        "corte": True,
        "piezas": _vehiculos(),
        "acciones": ([
            {"id": "caja", "t": 0.0, "durf": 0.05, "mover": (0, 0, 0.36)},
            {"id": "agv1", "t": 0.0, "durf": 0.12, "mover": (0, -9, 0), "suave": "frena"},
            {"id": "agv1", "t": 0.15, "durf": 0.33, "mover": (0, 10, 0)},
            {"id": "caja", "t": 0.15, "durf": 0.33, "mover": (0, 10, 0)},
            {"id": "agv2", "t": 0.08, "durf": 0.32, "mover": (0, 10, 0)},
            {"id": "agv3", "t": 0.2, "durf": 0.32, "mover": (0, 10, 0)},
            {"id": "agv4", "t": 0.06, "durf": 0.32, "mover": (0, -10, 0)},
            {"id": "agv5", "t": 0.16, "durf": 0.32, "mover": (0, -10, 0)},
        ] + [a for i in range(3) for a in (
            {"id": f"onda{i}", "t": 0.38 + 0.08 * i, "durf": 0.2, "escala": 7.0, "suave": "frena"},
            {"id": f"onda{i}", "t": 0.58 + 0.08 * i, "durf": 0.04, "quitar": True})]),
        "avisos": [{"es": "¡SIN CONDUCTOR!", "t": (0.06, 0.34)}],
        "etiquetas": [{"es": "40 VEHÍCULOS", "pos": (-17.0, 10.7, 1.6), "t": (0.12, 0.4), "alto": 4.0, "tam": 0.7},
                      {"es": "5G", "pos": (ANT[0], ANT[1], ZP + 6.3), "t": (0.4, 0.68), "alto": 2.5}],
    },
    {   # 7 — grúas apiladoras y atasco
        "es": "Quince grúas apiladoras automáticas, sobre rieles, las ordenan en filas. Pero los camiones que "
              "vienen a recogerlas tendrían que cruzar toda la ciudad.",
        "camara": {"centro": (-18, 15.5, 2), "distancia": 21, "altura": 11, "angulo": 0},
        "camara_fin": {"centro": (-12, 33, 1.0), "distancia": 38, "altura": 34, "angulo": 35},
        "piezas": _apiladoras(),
        "acciones": ([{"id": "desorden", "t": 0.08, "durf": 0.1, "quitar": True}]
                     + [{"id": "rmg0", "t": 0.08, "durf": 0.16, "mover": (12, 0, 0)},
                        {"id": "rmg0", "t": 0.46, "durf": 0.1, "mover": (12, 0, 0)},
                        {"id": "rmg1", "t": 0.1, "durf": 0.22, "mover": (18, 0, 0)},
                        {"id": "rmg1", "t": 0.6, "durf": 0.08, "mover": (4, 0, 0)}]),
        "avisos": [{"es": "¡ATASCO!", "t": (0.76, 0.99)}],
        "etiquetas": [{"es": "GRÚA APILADORA", "pos": (-22, 13.2, ZP + 3.5), "t": (0.24, 0.4), "alto": 3.0},
                      {"es": "15", "pos": (-16, 17.6, ZP + 3.5), "t": (0.4, 0.58), "alto": 2.5}],
    },
    {   # 8 — túnel de carga
        "es": "Excavas un túnel de un kilómetro ochocientos, solo para carga. Así los camiones van del antepuerto "
              "al muelle sin cruzar la ciudad.",
        "camara": {"centro": (0, 31, 0.2), "distancia": 14, "altura": 6, "angulo": 330},
        "camara_fin": {"centro": (-2, 40, 0.5), "distancia": 17, "altura": 7, "angulo": 320},
        "corte": True,
        "piezas": _tuneladora() + _camiones_tunel(),
        "acciones": (_quitar_este(0.0, 0.03)
                     + [{"id": "relleno_rb", "t": 0.05, "durf": 0.05, "quitar": True},
                        {"id": "tbm", "t": 0.08, "durf": 0.45, "mover": (0, -22, 0), "suave": "lineal"}]
                     + [{"id": f"rel{i}", "t": 0.08 + 0.45 * (2.9 + 2 * i) / 22, "durf": 0.04, "quitar": True}
                        for i in range(8)]
                     + [{"id": "relleno_ra", "t": 0.47, "durf": 0.05, "quitar": True},
                        {"id": "tbm", "t": 0.54, "durf": 0.05, "quitar": True},
                        {"id": "atasco", "t": 0.72, "durf": 0.12, "quitar": True}]),
        "etiquetas": [{"es": "TÚNEL 1,8 KM", "pos": (-0.8, 31, -0.2), "t": (0.2, 0.55), "alto": 2.5},
                      {"es": "ANTEPUERTO", "pos": (-8, 50, ZL + 0.4), "t": (0.62, 1.0), "alto": 2.5}],
    },
    {   # 9 — final
        "es": "¡Bien! Has construido un puerto de contenedores, como el de Chancay. ¿Qué construimos mañana?",
        "final": True,
        "camara": dict(W),
        "deriva": 18,
        "piezas": grupo("barco2", barco((-2.5, -70, 0), 90, "aparecer", 1.6, "azul", t=0.0, mudo=True),
                        (-2.5, -70, 0)),
        "acciones": (_poner_este(0.0, 0.1)
                     + [{"id": "barco2", "t": 0.02, "hasta_fin": True, "velocidad": (0, 3.5, 0)},
                        {"id": "agv4", "t": 0.1, "durf": 0.45, "mover": (0, 10, 0)},
                        {"id": "agv5", "t": 0.25, "durf": 0.45, "mover": (0, 10, 0)}]),
        "confeti": (-17, -2, 6),
    },
]


# --- Camiones por el túnel: tramos encadenados ----------------------------------
def _tramos(nombre, y0, ruta, escena, t, vel=0.12):
    """Recorre puntos (y, z) en tramos seguidos desde y0. Las duraciones van en fracción de la escena,
    para que los tramos nunca se pisen aunque la voz real cambie la duración (pueden pasar del final)."""
    ruta = [(y0, ZP)] + ruta
    for (ya, za), (yb, zb) in zip(ruta, ruta[1:]):
        durf = math.hypot(yb - ya, zb - za) * vel / 7.0
        ESCENAS[escena]["acciones"].append({"id": nombre, "t": t, "durf": durf, "mover": (0, yb - ya, zb - za),
                                            "suave": "lineal"})
        t += durf + 0.002


ESC_TUNEL = next(i for i, e in enumerate(ESCENAS) if e["es"].startswith("Excavas"))
for _i in range(4):
    _tramos(f"ct{_i}", 49 + 3.0 * _i, RUTA_IDA, ESC_TUNEL, 0.56 + 0.07 * _i)
for _i in range(2):
    _tramos(f"cv{_i}", 15 - 3.0 * _i, RUTA_VUELTA, ESC_TUNEL, 0.58 + 0.09 * _i)
