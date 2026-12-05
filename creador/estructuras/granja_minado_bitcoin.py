"""¿Cómo se hace una granja de minería de bitcoin?

Cadena de pruebas (haces algo -> ¿y si...? -> se ve el fallo -> arreglo con su
nombre). Maqueta estilizada con tres "decorados" separados en el eje X; todas
las cámaras miran hacia -Y, así que nunca se ven entre sí:

  x = 0     tu cuarto, cortado (sin techo ni pared delantera), y encima la
            cadena de bloques del gancho
  x = 300   la colina con tu máquina sola y, detrás, las gradas de "la red"
  x = 600   el desierto: pozo de petróleo, antorcha, generador, contenedor,
            tanques de inmersión, radiador y, delante, la balanza y las monedas

Guion aprobado por el usuario (voz exacta · aviso · etiquetas):

 0. Gancho. "Cada diez minutos, la red de bitcoin entrega tres coma uno dos
    cinco bitcoins a quien gane una carrera de cálculos. ¿Cómo construyes una
    máquina que la gane... sin arruinarte con la luz?"
    Título: ¿CÓMO SE HACE UNA GRANJA DE MINERÍA DE BITCOIN?
    Etiquetas: CADA 10 MIN, 3,125 BTC.
 1A. "Compras un ASIC: doscientos setenta billones de cálculos por segundo. ¿Y
    si lo enchufas en tu cuarto? Tira como dos estufas: salta el automático."
    Aviso: ¡SALTA EL AUTOMÁTICO! Etiquetas: ASIC, 270 TH/s, 3.645 W.
 1B. "Entonces le pones su propio circuito, a doscientos cuarenta voltios."
    Etiquetas: CIRCUITO DEDICADO, 240 V.
 2A. "Minas tú solo. ¿Y si compite contigo toda la red? Es más de tres millones
    de veces más potente: un bloque cada setenta años."
    Aviso: ¡70 AÑOS! Etiquetas: TÚ: 270 TH/s, RED: ~1.000 EH/s (y los años).
 2B. "Entonces te unes a un pool: miles de mineros se reparten el premio."
    Etiqueta: POOL DE MINERÍA.
 3A. "Ya cobras. ¿Y si llega la factura de la luz? Ganas ocho dólares al día y
    gastas dieciséis: pierdes." Aviso: ¡PIERDES DINERO!
    Etiquetas: +8 $/DÍA, –16 $/DÍA.
 3B. "Entonces te mudas a un pozo de petróleo que quemaba su gas sobrante."
    Etiquetas: GAS QUEMADO, GENERADOR.
 4A. "Llenas un contenedor con cien máquinas. ¿Y si llega una ola de calor de
    cuarenta y cinco grados? Se recalientan y se apagan."
    Aviso: ¡SE RECALIENTAN! Etiquetas: x100, 45 °C.
 4B. "Entonces las sumerges en aceite dieléctrico: no conduce y se lleva el
    calor." Etiquetas: INMERSIÓN, ACEITE DIELÉCTRICO.
 5A. "Todo funciona. ¿Y si llega el halving de dos mil veintiocho? El premio
    baja a uno coma cincuenta y seis bitcoins: cobras la mitad."
    Aviso: ¡COBRAS LA MITAD! Etiquetas: 2028, 3,125 → 1,5625 BTC.
 5B. "Entonces cambias a chips nuevos que gastan un treinta por ciento menos de
    luz por cálculo." Etiquetas: 13,5 → 9,5 J/TH, –30 %.
 6. Prueba final. "¿Y ahora? Llega la factura... y la luz cuesta menos de lo que
    minas. Eso sí: si el bitcoin se desploma, vuelves a perder."
    Aviso: ¡AGUANTA!
 7. Cierre. "¡Bien! Has construido una granja de minería de bitcoin. ¿Qué
    construimos mañana?"

Datos (del guion aprobado): premio de 3,125 BTC por bloque cada ~10 min; ASIC
de 270 TH/s y 3.645 W (13,5 J/TH); red ~1.000 EH/s (unos 3,7 millones de veces
más); halving de 2028 -> 1,5625 BTC; chips nuevos 9,5 J/TH (–30 %).

Trucos de esta escena:
 - "Ponerse rojo" = una funda roja un poco más grande que aparece encima (el
   cable del cuarto, las máquinas del contenedor).
 - "Apagarse" = se quita la bombilla amarilla (queda una gris debajo), el led
   verde y los ventiladores dejan de girar.
 - La balanza es rígida (viga + platillos en un grupo que gira); el sobre de la
   factura va en su propio grupo y sigue al platillo con _inclinar().
 - El calendario de los 70 años son etiquetas que cambian (2026, 2060, 2096).
 - La moneda gigante está hecha de listones (como un círculo de píxeles) en dos
   mitades, para poder partirla.
 - La "noche" del cierre es un telón y un suelo azul oscuro (grupo "noche")
   que estaban bajo tierra y suben de golpe; el sol de Blender no cambia.
"""
import math
import random

from piezas import (arbol, camion, cilindro, cono, cubo, esfera, grupo, nube, segmento)

TITULO = {"es": "¿CÓMO SE HACE UNA\nGRANJA DE MINERÍA\nDE BITCOIN?"}
CAMARA = {"lente": 24}

rnd = random.Random(31)

# --- Medidas -----------------------------------------------------------------------
XA, XB, XC = 0.0, 300.0, 600.0
ZF = 0.3                         # piso del cuarto
CY, CZ = -6.0, 11.5              # cadena de bloques (encima del cuarto)
ASIC = (-1.5, -2.9, 2.2)         # tu máquina sobre el escritorio
ENCH = (1.4, -4.45, 2.2)         # enchufe normal
CUADRO = (3.6, -4.4, 4.4)        # cuadro eléctrico
TOMA = (2.6, -4.38, 1.5)         # enchufe industrial (circuito dedicado)
BAL_A = (3.6, -1.2, ZF)          # balanza del cuarto
LB = 1.9                         # brazo de la balanza
TU = (XB, 0.0, 2.4)              # tu máquina en la colina
CAL = (XB + 5.2, 1.5)            # calendario
POZO = (XC - 12.0, -4.0)         # balancín del pozo
ANTORCHA = (XC - 5.0, -4.0)
GEN = (XC + 1.0, -4.0)
CONT = (XC + 11.0, -4.0)         # contenedor (9 x 3.2 x 3.4), abierto hacia +Y
TANQUES = [XC + 8.0, XC + 11.5, XC + 15.0]
TY = 1.0                         # y de los tanques
RAD = (XC + 21.0, 0.6)           # radiador
MEDIDOR = (XC + 17.7, 3.2)
PILA = (XC + 3.5, 6.5)           # pila de ingresos
MONEDA = (XC + 8.5, 6.5)         # moneda gigante / balanza del desierto
RM = 2.0                         # radio de la moneda gigante
BAL_C = (MONEDA[0], MONEDA[1], 0.05)
FILAS, COLS = 3, 8               # máquinas del contenedor
RED = []                         # posiciones de las máquinas de la red, por fila


# --- Ayudas ------------------------------------------------------------------------
def _maquina(x, y, z, gid, e=1.0, anim="ninguna", **extra):
    """Minero ASIC con dos ventiladores mirando a +Y. Grupos: gid, gid_led, gid_f0, gid_f1."""
    m = dict(extra, mudo=True)
    p = grupo(gid, [cubo((x, y, z + 0.6 * e), (2.4 * e, 1.6 * e, 1.2 * e), "acero", anim, **extra),
                    cubo((x, y, z + 1.23 * e), (2.0 * e, 1.2 * e, 0.08 * e), "negro", anim, **m)]
              + [cilindro((x + s * 0.6 * e, y + 0.82 * e, z + 0.6 * e), 0.5 * e, 0.1 * e, "negro", anim,
                          (90, 0, 0), **m) for s in (-1, 1)], (x, y, z))
    p += grupo(gid + "_led", [cubo((x + 0.9 * e, y + 0.45 * e, z + 1.3 * e), (0.3 * e, 0.3 * e, 0.14 * e),
                                   "verde", anim, **m)], (x + 0.9 * e, y + 0.45 * e, z + 1.3 * e))
    for i, s in enumerate((-1, 1)):
        c = (x + s * 0.6 * e, y + 0.9 * e, z + 0.6 * e)
        p += grupo(f"{gid}_f{i}", [cubo(c, (0.86 * e, 0.06 * e, 0.17 * e), "blanco", anim, **m),
                                   cubo(c, (0.17 * e, 0.06 * e, 0.86 * e), "blanco", anim, **m)], c)
    return p


def _girar(gid, t, durf, vueltas):
    return {"id": gid, "t": t, "durf": durf, "girar": (0, 360 * vueltas, 0), "suave": "lineal"}


def _fans(gid, t, durf, vueltas):
    return [_girar(f"{gid}_f{i}", t, durf, vueltas) for i in (0, 1)]


def _moneda(pos, r, anim="aparecer", **extra):
    """Moneda de canto, mirando a +Y."""
    x, y, z = pos
    return [cilindro(pos, r, 0.16 * r + 0.05, "dorado", anim, (90, 0, 0), **extra),
            cilindro((x, y + 0.09 * r + 0.03, z), r * 0.62, 0.04, "amarillo", anim, (90, 0, 0),
                     **dict(extra, mudo=True))]


def _bucle(grupos_vec, n, t0=0.0, t1=1.0):
    """Unos grupos avanzan un poco y vuelven de golpe, n veces (burbujas, llama)."""
    acc = []
    c = (t1 - t0) / n
    for k in range(n):
        a = t0 + k * c
        for gid, v in grupos_vec:
            acc.append({"id": gid, "t": a, "durf": c * 0.84, "mover": v, "suave": "lineal"})
            acc.append({"id": gid, "t": a + c * 0.86, "dur": 0.0,
                        "mover": tuple(-x for x in v), "suave": "lineal"})
    return acc


def _flecha(base, punta, color="rojo", grosor=0.18, **extra):
    dx, dy, dz = (punta[i] - base[i] for i in range(3))
    largo = math.sqrt(dx * dx + dy * dy + dz * dz)
    k = max(0.0, (largo - grosor * 3.4) / largo)
    medio = tuple(base[i] + (punta[i] - base[i]) * k for i in range(3))
    cab = segmento(medio, punta, grosor * 2.8, color, "aparecer", **dict(extra, mudo=True))
    cab["tipo"] = "cono"
    return [segmento(base, medio, grosor, color, "aparecer", **extra), cab]


# --- Balanza y factura -------------------------------------------------------------
def _balanza(b, gid, anim="ninguna", n_monedas=5, **extra):
    """Balanza rígida. El grupo `gid` (viga, platillos y monedas) gira en su eje."""
    x, y, z = b
    m = dict(extra, mudo=True)
    p = [cubo((x, y, z + 0.15), (1.8, 1.3, 0.3), "azul_osc", anim, **extra),
         cubo((x, y, z + 1.7), (0.26, 0.26, 2.8), "acero", anim, **m)]
    g = [cubo((x, y, z + 3.0), (2 * LB + 0.3, 0.22, 0.2), "acero", anim, **m),
         esfera((x, y, z + 3.0), 0.5, "rojo", anim, **m)]
    for s in (-1, 1):
        g += [cubo((x + s * LB, y, z + 2.45), (0.07, 0.07, 1.1), "negro", anim, **m),
              cilindro((x + s * LB, y, z + 1.85), 0.9, 0.1, "blanco", anim, **m)]
    for k in range(n_monedas):
        g.append(cilindro((x - LB + (-0.3, 0.3, 0.0)[k % 3], y + (0.2, -0.15, 0.0)[k % 3],
                           z + 1.96 + 0.12 * (k // 3) + 0.001 * k), 0.3, 0.11, "dorado",
                          "caer" if anim == "ninguna" else anim, altura_caida=3,
                          **dict(extra, t=extra.get("t", 0.0) + 0.02 * k if anim != "ninguna" else 0.02 + 0.02 * k,
                                 mudo=k % 2 == 1)))
    return p + grupo(gid, g, (x, y, z + 3.0))


def _pos_sobre(ang):
    """Centro del sobre (respecto al eje de la balanza) apoyado en el platillo derecho."""
    a = math.radians(ang)
    ox, oz = LB, -0.42
    return ox * math.cos(a) + oz * math.sin(a), -ox * math.sin(a) + oz * math.cos(a)


def _sobre(b, gid, lejos, anim="ninguna", **extra):
    """Sobre de la factura de la luz, creado `lejos` unidades a la derecha del platillo."""
    x, y, z = b
    px, pz = _pos_sobre(0)
    c = (x + px + lejos, y, z + 3.0 + pz)
    m = dict(extra, mudo=True)
    f = c[1] + 0.13
    p = [cubo(c, (2.1, 0.22, 1.36), "blanco", anim, **extra),
         segmento((c[0] - 1.0, f, c[2] + 0.64), (c[0], f, c[2] + 0.05), 0.045, "rojo", anim, tipo="cubo", **m),
         segmento((c[0] + 1.0, f, c[2] + 0.64), (c[0], f, c[2] + 0.05), 0.045, "rojo", anim, tipo="cubo", **m),
         # rayo amarillo: es la factura de la luz
         segmento((c[0] + 0.15, f, c[2] - 0.02), (c[0] - 0.2, f, c[2] - 0.32), 0.06, "amarillo", anim, tipo="cubo", **m),
         segmento((c[0] - 0.2, f, c[2] - 0.32), (c[0] + 0.2, f, c[2] - 0.3), 0.06, "amarillo", anim, tipo="cubo", **m),
         segmento((c[0] + 0.2, f, c[2] - 0.3), (c[0] - 0.12, f, c[2] - 0.6), 0.06, "amarillo", anim, tipo="cubo", **m)]
    return grupo(gid, p, c)


def _inclinar(bal, sobre, a, b, t, durf, suave="suave", sonido=None):
    """Gira la balanza de `a` a `b` grados (+ = baja el lado derecho) y lleva el sobre con ella."""
    acc = [{"id": bal, "t": t, "durf": durf, "girar": (0, b - a, 0), "suave": suave}]
    if sonido:
        acc[0]["sonido"] = sonido
    if sobre:
        (x0, z0), (x1, z1) = _pos_sobre(a), _pos_sobre(b)
        acc.append({"id": sobre, "t": t, "durf": durf, "mover": (x1 - x0, 0, z1 - z0),
                    "girar": (0, b - a, 0), "suave": suave})
    return acc


# --- Escenario A: el cuarto y la cadena de bloques -----------------------------------
def _cuarto():
    pared = "arena"
    p = [cubo((0, -0.25, ZF / 2), (14.6, 9.1, ZF), "madera", "ninguna"),
         cubo((0, -4.65, ZF + 3.5), (14.6, 0.3, 7), pared, "ninguna"),
         # pared derecha con el hueco de la puerta (y de -2.6 a 0.2)
         cubo((7.15, -3.55, ZF + 3.5), (0.3, 1.9, 7), pared, "ninguna"),
         cubo((7.15, 0.7, ZF + 3.5), (0.3, 1.0, 7), pared, "ninguna"),
         cubo((7.15, -1.2, ZF + 5.9), (0.3, 2.8, 2.2), pared, "ninguna"),
         cubo((8.6, 0.3, ZF + 2.4), (2.6, 0.16, 4.8), "naranja_osc", "ninguna"),      # hoja de la puerta, abierta
         cubo((1.0, -1.0, ZF + 0.03), (8.0, 4.4, 0.06), "morado", "ninguna"),          # alfombra
         # ventana y cuadro en la pared
         cubo((-4.6, -4.47, 4.9), (2.6, 0.08, 2.2), "blanco", "ninguna"),
         cubo((-4.6, -4.42, 4.9), (2.2, 0.08, 1.8), "vidrio", "ninguna"),
         cubo((-4.6, -4.38, 4.9), (0.1, 0.08, 1.8), "blanco", "ninguna"),
         # escritorio
         cubo((ASIC[0], ASIC[1], 2.1), (3.9, 2.6, 0.2), "blanco", "ninguna")]
    for sx in (-1.7, 1.7):
        for sy in (-1.1, 1.1):
            p.append(cilindro((ASIC[0] + sx, ASIC[1] + sy, ZF + 0.85), 0.1, 1.7, "acero", "ninguna"))
    # enchufe normal
    ex, ey, ez = ENCH
    p += [cubo((ex, ey, ez), (0.7, 0.1, 0.7), "blanco", "ninguna"),
          cubo((ex - 0.13, ey + 0.06, ez), (0.09, 0.04, 0.09), "negro", "ninguna"),
          cubo((ex + 0.13, ey + 0.06, ez), (0.09, 0.04, 0.09), "negro", "ninguna")]
    # cuadro eléctrico con sus interruptores y el cable de la casa hasta el enchufe
    qx, qy, qz = CUADRO
    p += [cubo((qx, qy, qz), (1.7, 0.26, 2.2), "acero", "ninguna"),
          cubo((qx, qy + 0.14, qz + 0.75), (1.4, 0.04, 0.3), "blanco", "ninguna")]
    for k in range(5):
        p.append(cubo((qx - 0.56 + 0.28 * k, qy + 0.17, qz + 0.15), (0.16, 0.1, 0.42), "negro", "ninguna"))
    p += grupo("automatico", [cubo((qx, qy + 0.2, qz - 0.45), (0.5, 0.16, 0.34), "rojo", "ninguna")],
               (qx, qy + 0.2, qz - 0.45))
    for a, b in (((ex, ey + 0.02, ez + 0.35), (ex, ey + 0.02, qz - 0.6)),
                 ((ex, ey + 0.02, qz - 0.6), (qx - 0.85, ey + 0.02, qz - 0.6))):
        p.append(segmento(a, b, 0.05, "negro", "ninguna"))
    # bombilla colgada de un brazo
    bx = 0.2
    p += [cubo((bx, -3.9, 6.9), (0.12, 1.3, 0.12), "negro", "ninguna"),
          segmento((bx, -3.3, 6.9), (bx, -3.3, 5.7), 0.03, "negro", "ninguna"),
          esfera((bx, -3.3, 5.4), 0.55, "acero", "ninguna")]
    p += grupo("bombilla", [esfera((bx, -3.3, 5.4), 0.7, "amarillo", "ninguna")], (bx, -3.3, 5.4))
    # jardín
    for ax, ay, e in ((-11, -8, 2.2), (-13, 2, 1.8), (11, -9, 2.4), (13, 3, 1.7), (-9, 7, 1.5),
                      (10, 8, 1.6), (-16, -14, 2.6), (17, -15, 2.4), (0, -12, 2.2), (6, -14, 2.0),
                      (-6, -13, 1.8)):
        p += arbol((ax, ay, 0), e)
    return p


def _cadena_bloques():
    p = []
    for k in range(5):
        x = 8 - 3.2 * k
        p += [cubo((x, CY, CZ), (2.2, 2.2, 2.2), "naranja", "ninguna"),
              cubo((x, CY + 1.12, CZ), (1.3, 0.06, 1.3), "amarillo", "ninguna"),
              cubo((x - 1.6, CY, CZ), (1.1, 0.34, 0.34), "acero", "ninguna")]
    return grupo("cadena", p, (0, CY, CZ))


def _bloque_nuevo():
    x = -4.8
    p = grupo("bloque_nuevo", [
        cubo((x, CY, CZ), (2.2, 2.2, 2.2), "amarillo", "caer", altura_caida=9, t=0.17),
        cubo((x, CY + 1.12, CZ), (1.3, 0.06, 1.3), "naranja", "caer", altura_caida=9, t=0.17, mudo=True)],
        (x, CY, CZ))
    premio = []
    for k, (dx, r) in enumerate(((1.5, 0.62), (0.0, 0.62), (-1.5, 0.62), (-2.6, 0.26))):
        premio += _moneda((x + dx, CY + 0.6, CZ + 2.15 - (0.36 if k == 3 else 0)), r, t=0.25 + 0.035 * k)
    return p + grupo("premio", premio, (x, CY, CZ + 2.2))


# --- Escena 1: el ASIC en el cuarto ---------------------------------------------------
def _cable(puntos, radio, color, t, gid, pivote):
    return grupo(gid, [segmento(puntos[i], puntos[i + 1], radio, color, "aparecer",
                                t=t + 0.02 * i, mudo=i > 0) for i in range(len(puntos) - 1)], pivote)


CABLE_1 = [(ASIC[0] + 1.2, ASIC[1] - 0.2, ASIC[2] + 0.4), (0.3, -3.4, 2.45), (0.9, -3.9, 1.5),
           (ENCH[0], ENCH[1] + 0.3, ENCH[2])]
CASA_1 = [(ENCH[0], ENCH[1] + 0.05, ENCH[2] + 0.35), (ENCH[0], ENCH[1] + 0.05, CUADRO[2] - 0.6),
          (CUADRO[0] - 0.85, ENCH[1] + 0.05, CUADRO[2] - 0.6)]


def _enchufar():
    p = _maquina(*ASIC, "asic", anim="caer", altura_caida=6, t=0.02)
    p += _cable(CABLE_1, 0.07, "negro", 0.47, "cable_viejo", CABLE_1[1])
    p += grupo("cable_viejo", [cubo((ENCH[0], ENCH[1] + 0.22, ENCH[2]), (0.5, 0.4, 0.5), "negro", "aparecer",
                                    t=0.53)], CABLE_1[1])
    # el cable y el de la casa se ponen rojos
    p += _cable(CABLE_1, 0.12, "rojo", 0.68, "cable_rojo", CABLE_1[1])
    p += _cable(CASA_1, 0.1, "rojo", 0.72, "cable_rojo", CABLE_1[1])
    # chispa en el cuadro
    qx, qy, qz = CUADRO
    ch = [esfera((qx, qy + 0.6, qz - 0.45), 1.3, "amarillo", "aparecer", t=0.81, mudo=True),
          esfera((qx, qy + 0.75, qz - 0.45), 0.7, "blanco", "aparecer", t=0.81, mudo=True)]
    for k in range(7):
        a = math.radians(51 * k + 10)
        base = (qx, qy + 0.6, qz - 0.45)
        punta = (qx + 1.5 * math.cos(a), qy + 0.6, qz - 0.45 + 1.5 * math.sin(a))
        s = segmento(base, punta, 0.2, "amarillo", "aparecer", t=0.81, mudo=True)
        s["tipo"] = "cono"
        ch.append(s)
    return p + grupo("chispa", ch, (qx, qy + 0.6, qz - 0.45))


def _circuito():
    qx, qy, qz = CUADRO
    tx, ty, tz = TOMA
    bx = qx + 1.5
    p = [cubo((bx, qy + 0.02, qz + 0.2), (0.8, 0.34, 1.3), "azul", "aparecer", t=0.14),
         cubo((bx, qy + 0.22, qz + 0.3), (0.3, 0.12, 0.5), "naranja", "aparecer", t=0.16, mudo=True),
         cubo((qx + 0.95, qy, qz + 0.2), (0.4, 0.16, 0.16), "naranja", "aparecer", t=0.16, mudo=True)]
    ruta = [(bx, qy + 0.1, qz - 0.45), (bx, qy + 0.1, tz), (tx + 0.4, qy + 0.1, tz)]
    for i in range(2):
        p.append(segmento(ruta[i], ruta[i + 1], 0.16, "naranja", "crecer", t=0.22 + 0.12 * i))
    p += [cilindro((tx, ty + 0.05, tz), 0.6, 0.3, "rojo", "aparecer", (90, 0, 0), t=0.44),
          cilindro((tx, ty + 0.22, tz), 0.36, 0.1, "blanco", "aparecer", (90, 0, 0), t=0.44, mudo=True)]
    cable = [(ASIC[0] + 1.2, ASIC[1] - 0.2, ASIC[2] + 0.4), (0.6, -3.3, 2.4), (1.6, -3.7, 1.2), (tx, ty + 0.5, tz)]
    p += [segmento(cable[i], cable[i + 1], 0.11, "naranja", "aparecer", t=0.52 + 0.02 * i, mudo=i > 0)
          for i in range(3)]
    p.append(cilindro((tx, ty + 0.45, tz), 0.4, 0.5, "azul", "aparecer", (90, 0, 0), t=0.56, mudo=True))
    return p


# --- Escenario B: la colina y la red ---------------------------------------------------
def _colina():
    x0 = XB
    p = [cilindro((x0, 0, 0.4), 7.5, 0.8, "pasto_osc", "ninguna"),
         cilindro((x0, 0, 1.2), 5.4, 0.8, "pasto", "ninguna"),
         cilindro((x0, 0, 2.0), 3.4, 0.8, "pasto_osc", "ninguna")]
    for k in range(10):                       # gradas: el "horizonte" de la red
        y = -12 - 4.5 * k
        z = 0.5 + 0.12 * k * k
        w = 2 * 0.44 * (30 + 4.5 * k) + 8
        p.append(cubo((x0, y, z / 2), (w + 30, 4.5, z), "pasto" if k % 2 else "pasto_osc", "ninguna"))
    for dx, dy, r, h in ((-70, -75, 30, 34), (10, -85, 34, 44), (75, -70, 28, 30)):
        p.append(cono((x0 + dx, dy, h / 2), r, h, "roca", "ninguna"))
        p.append(cono((x0 + dx, dy, h * 0.86), r * 0.28, h * 0.28 + 0.1, "blanco", "ninguna"))
    for ax, ay, e in ((-10, 4, 1.8), (-13, -3, 2.2), (11, -4, 2.0), (13, 5, 1.7), (-8, 9, 1.5), (9, 10, 1.6)):
        p += arbol((x0 + ax, ay, 0), e)
    # calendario gigante (los años salen como etiquetas)
    cx, cy = CAL[0], CAL[1]
    p += [cubo((cx, cy, 1.0), (0.3, 0.3, 2.0), "madera", "ninguna"),
          cubo((cx, cy, 3.6), (3.4, 0.3, 3.6), "blanco", "ninguna"),
          cubo((cx, cy + 0.02, 5.0), (3.5, 0.34, 0.9), "rojo", "ninguna")]
    for dx in (-1.0, 1.0):
        p.append(cilindro((cx + dx, cy, 5.5), 0.14, 0.5, "negro", "ninguna"))
    for k in range(3):
        for j in range(4):
            p.append(cubo((cx - 1.05 + 0.7 * j, cy + 0.17, 4.0 - 0.75 * k), (0.42, 0.04, 0.42), "acero", "ninguna"))
    return p


def _red():
    """Las máquinas de toda la red: entran por filas, de lejos hacia ti, como una ola."""
    p = []
    for k in range(10):
        y = -12 - 4.5 * k
        z = 0.5 + 0.12 * k * k
        medio = 0.44 * (30 + 4.5 * k) + 3
        n = int(2 * medio / 3.3)
        fila = []
        for i in range(n):
            x = XB - medio + (i + 0.5) * 2 * medio / n
            t = 0.15 + 0.022 * (9 - k) + 0.02 * abs(x - XB) / medio
            color = ("acero", "azul_osc", "concreto")[(i + k) % 3]
            p += [cubo((x, y, z + 0.6), (2.1, 1.5, 1.2), color, "aparecer", t=t, mudo=i != n // 2),
                  cilindro((x, y + 0.78, z + 0.6), 0.42, 0.08, "negro", "aparecer", (90, 0, 0), t=t, mudo=True),
                  cubo((x + 0.8, y + 0.78, z + 1.0), (0.22, 0.06, 0.14), "verde", "aparecer", t=t, mudo=True)]
            fila.append((x, y, z))
        RED.append(fila)
    return p


def _hojas():
    """Hojas del calendario que salen volando."""
    cx, cy = CAL[0], CAL[1]
    p = []
    for k in range(3):
        p += grupo(f"hoja_{k}", [cubo((cx, cy + 0.2 + 0.03 * k, 3.4), (3.0, 0.04, 2.6), "blanco", "aparecer",
                                      t=0.66, mudo=True)], (cx, cy + 0.2, 4.7))
    return p


def _pool():
    p = []
    yo = (TU[0], TU[1], TU[2] + 1.3)
    socios = []
    for k in range(4):
        fila = RED[k]
        paso = max(1, len(fila) // (5 - k))
        socios += fila[paso // 2::paso]
    lineas, monedas = [], []
    for i, (x, y, z) in enumerate(socios):
        t = 0.06 + 0.3 * i / len(socios)
        lineas.append(segmento(yo, (x, y, z + 1.25), 0.07, "amarillo", "crecer", t=t, mudo=i % 3 != 0))
        monedas += _moneda((x, y + 0.2, z + 2.1), 0.55, t=0.68 + 0.2 * i / len(socios), mudo=i % 3 != 0)
    monedas += _moneda((yo[0], yo[1] + 0.2, yo[2] + 1.0), 0.75, t=0.9)
    p += lineas + monedas
    p += grupo("premio_b", [cubo((XB, -6.5, 1.3), (2.4, 2.4, 2.4), "amarillo", "caer", altura_caida=12, t=0.42),
                            cubo((XB, -5.28, 1.3), (1.4, 0.06, 1.4), "naranja", "caer", altura_caida=12,
                                 t=0.42, mudo=True)], (XB, -6.5, 1.3))
    return p


# --- Escenario C: el desierto ------------------------------------------------------------
def _contenedor_pos(f, c):
    return (CONT[0] - 3.6 + 1.03 * c, CONT[1] + 0.4, 0.4 + 1.0 * f)


def _desierto():
    x0 = XC
    p = [cubo((x0 + 40, 0, 0.02), (520, 500, 0.04), "arena", "ninguna"),
         cubo((x0, -16, 0.06), (400, 3.2, 0.04), "asfalto", "ninguna")]
    for dx, dy, w, d, h, c in ((-60, -70, 40, 16, 16, "naranja_osc"), (-10, -85, 50, 18, 22, "roca"),
                               (45, -72, 36, 16, 14, "naranja_osc"), (90, -90, 44, 18, 20, "roca"),
                               (-110, -95, 50, 18, 18, "roca")):
        p += [cubo((x0 + dx, dy, h / 2), (w, d, h), c, "ninguna"),
              cubo((x0 + dx + 3, dy + 1, h + 1.5), (w * 0.6, d * 0.7, 3), c, "ninguna")]
    for _ in range(14):                         # dunas
        dx, dy = rnd.uniform(-60, 80), rnd.uniform(-45, -20)
        e = rnd.uniform(6, 12)
        p.append(esfera((x0 + dx, dy, 0), (e * 1.6, e, e * 0.35), "arena", "ninguna"))
    for dx, dy, e in ((-18, 3, 1.0), (-9, 9, 0.8), (-3, -9, 1.1), (25, -9, 1.0),
                      (-22, -9, 1.2), (-14, 12, 0.9)):   # cactus
        p += [cilindro((x0 + dx, dy, 1.1 * e), 0.3 * e, 2.2 * e, "verde", "ninguna"),
              cubo((x0 + dx + 0.55 * e, dy, 1.3 * e), (0.8 * e, 0.3 * e, 0.3 * e), "verde", "ninguna"),
              cubo((x0 + dx + 0.85 * e, dy, 1.7 * e), (0.3 * e, 0.3 * e, 0.9 * e), "verde", "ninguna")]
    # pozo: balancín
    px, py = POZO
    p += [cubo((px, py, 0.25), (5.0, 1.8, 0.4), "negro", "ninguna"),
          segmento((px - 1.3, py, 0.4), (px, py, 4.2), 0.16, "acero", "ninguna", tipo="cubo"),
          segmento((px + 1.3, py, 0.4), (px, py, 4.2), 0.16, "acero", "ninguna", tipo="cubo"),
          cubo((px + 3.1, py, 0.5), (0.7, 0.7, 0.9), "acero", "ninguna"),
          cilindro((px + 3.1, py, 1.6), 0.07, 1.6, "acero", "ninguna")]
    p += grupo("balancin", [cubo((px + 0.2, py, 4.3), (6.4, 0.45, 0.5), "rojo", "ninguna"),
                            cubo((px + 3.3, py, 3.9), (0.8, 0.55, 1.7), "rojo", "ninguna"),
                            cubo((px - 2.8, py, 3.9), (1.1, 0.9, 1.3), "negro", "ninguna")], (px, py, 4.2))
    # antorcha y su tubo desde el pozo
    ax, ay = ANTORCHA
    p += [cilindro((ax, ay, 3.5), 0.22, 7.0, "acero", "ninguna"),
          cilindro((ax, ay, 7.0), 0.4, 0.5, "negro", "ninguna"),
          segmento((px + 3.4, py, 0.3), (ax, ay, 0.3), 0.14, "amarillo", "ninguna")]
    llama = [cono((ax, ay, 8.6), 1.0, 3.0, "naranja", "ninguna"),
             cono((ax + 0.1, ay + 0.5, 8.1), 0.6, 1.9, "amarillo", "ninguna"),
             cono((ax - 0.45, ay + 0.1, 8.0), 0.5, 1.6, "rojo", "ninguna")]
    p += grupo("llama", llama, (ax, ay, 7.2))
    # contenedor abierto hacia la cámara
    cx, cy = CONT
    p += [cubo((cx, cy, 0.3), (9.2, 3.2, 0.2), "azul", "ninguna"),
          cubo((cx, cy - 1.5, 1.9), (9.2, 0.2, 3.0), "azul_osc", "ninguna"),
          cubo((cx - 4.5, cy, 1.9), (0.2, 3.2, 3.0), "azul", "ninguna"),
          cubo((cx + 4.5, cy, 1.9), (0.2, 3.2, 3.0), "azul", "ninguna"),
          cubo((cx, cy, 3.5), (9.4, 3.4, 0.2), "azul", "ninguna")]
    for f in (1, 2):
        p.append(cubo((cx, cy + 0.3, 0.35 + 1.0 * f), (8.8, 2.2, 0.08), "acero", "ninguna"))
    # camiones en la carretera
    fila = []
    for k in range(9):
        fila += camion((x0 - 170 + 21 * k, -16, 0.08), ("blanco", "amarillo", "turquesa")[k % 3], 0, "ninguna", 2.2)
    p += grupo("trafico_c", fila, (0, 0, 0))
    return p


def _noche():
    """Telón, suelo, estrellas y luna que suben de golpe en el cierre."""
    h = -300.0
    p = [cubo((XC + 5, -48, 60 + h), (520, 1, 220), "azul_osc", "ninguna"),
         cubo((XC + 5, 10, 0.07 + h), (520, 116, 0.04), "asfalto", "ninguna"),
         esfera((XC - 8, -46, 31 + h), 6.0, "blanco", "ninguna")]
    for _ in range(46):
        e = rnd.uniform(0.25, 0.5)
        p.append(cubo((XC + rnd.uniform(-40, 50), -47, rnd.uniform(9, 50) + h), (e, 0.1, e),
                      rnd.choice(("blanco", "blanco", "amarillo")), "ninguna", (0, 45, 0)))
    # luces encendidas: el contenedor y un foco en el generador
    p += [cubo((CONT[0], CONT[1] + 1.55, 3.3 + h), (8.6, 0.1, 0.18), "amarillo", "ninguna"),
          esfera((GEN[0], GEN[1] + 1.3, 2.9 + h), 0.5, "amarillo", "ninguna"),
          esfera((RAD[0], RAD[1] + 0.5, 3.3 + h), 0.5, "amarillo", "ninguna")]
    return grupo("noche", p, (XC, 0, h))


def _nubes():
    p = []
    for x0 in (XA, XB, XC):
        p += (nube((x0 - 34, -34, 30), 2.2) + nube((x0 + 6, -44, 36), 2.6) + nube((x0 + 40, -30, 27), 1.8)
              + nube((x0 - 70, -40, 33), 2.4))
    return grupo("nubes", p, (0, 0, 0))


ESCENARIO = ([cubo((0, 0, -0.5), (3000, 3000, 1), "pasto", "ninguna")]
             + _cuarto() + _cadena_bloques() + _colina() + _desierto() + _noche() + _nubes())


# --- Escena 3B: generador -------------------------------------------------------------------
def _generador():
    gx, gy = GEN
    ax, ay = ANTORCHA
    cx, cy = CONT
    p = [cubo((gx, gy, 0.25), (4.0, 2.6, 0.3), "negro", "caer", t=0.36, mudo=True),
         cubo((gx, gy, 1.5), (3.6, 2.3, 2.2), "verde", "caer", t=0.36),
         cilindro((gx + 1.1, gy - 0.4, 3.2), 0.22, 1.3, "negro", "caer", t=0.36, mudo=True),
         cilindro((gx - 0.6, gy + 1.17, 1.5), 0.75, 0.1, "negro", "caer", (90, 0, 0), t=0.36, mudo=True),
         cubo((gx + 1.0, gy + 1.17, 1.6), (0.9, 0.06, 0.6), "amarillo", "caer", t=0.36, mudo=True)]
    c = (gx - 0.6, gy + 1.25, 1.5)
    p += grupo("gen_fan", [cubo(c, (1.3, 0.06, 0.22), "blanco", "aparecer", t=0.5, mudo=True),
                           cubo(c, (0.22, 0.06, 1.3), "blanco", "aparecer", t=0.5, mudo=True)], c)
    # el gas ya no se quema: va por un tubo al generador
    tubo = [(ax, ay + 0.5, 0.3), (ax + 2.0, ay + 0.9, 0.3), (gx - 1.8, gy + 0.9, 0.3), (gx - 1.8, gy + 0.9, 1.0)]
    p += [segmento(tubo[i], tubo[i + 1], 0.2, "amarillo", "aparecer", t=0.58 + 0.04 * i, mudo=i != 0)
          for i in range(3)]
    cable = [(gx + 1.8, gy + 0.8, 1.2), (gx + 2.8, gy + 1.0, 0.3), (cx - 5.4, cy + 1.0, 0.3), (cx - 4.6, cy + 1.0, 1.4)]
    p += [segmento(cable[i], cable[i + 1], 0.13, "negro", "aparecer", t=0.8 + 0.03 * i, mudo=i != 0)
          for i in range(3)]
    p.append(cubo((cx - 4.64, cy + 1.0, 1.6), (0.3, 0.7, 0.9), "amarillo", "aparecer", t=0.9))
    return p


# --- Escena 4A: contenedor lleno y ola de calor ------------------------------------------------
def _llenar():
    maqs, p = [], []
    k = 0
    for f in range(FILAS):
        rojo = []
        for c in range(COLS):
            x, y, z = _contenedor_pos(f, c)
            t = 0.03 + 0.2 * k / (FILAS * COLS)
            maqs += [cubo((x, y, z + 0.37), (0.82, 1.0, 0.7), "acero", "aparecer", t=t, mudo=k % 3 != 0),
                     cilindro((x, y + 0.52, z + 0.37), 0.28, 0.08, "negro", "aparecer", (90, 0, 0), t=t, mudo=True),
                     cubo((x + 0.28, y + 0.52, z + 0.62), (0.14, 0.05, 0.08), "verde", "aparecer", t=t, mudo=True)]
            q = (x, y + 0.59, z + 0.37)
            p += grupo(f"cf_{f}_{c}", [cubo(q, (0.5, 0.05, 0.11), "blanco", "aparecer", t=t, mudo=True),
                                       cubo(q, (0.11, 0.05, 0.5), "blanco", "aparecer", t=t, mudo=True)], q)
            rojo.append(cubo((x, y + 0.02, z + 0.37), (0.88, 1.04, 0.76), "rojo", "aparecer",
                             t=0.62 + 0.035 * (FILAS - 1 - f) + 0.004 * c, mudo=c != 3))
            k += 1
        p += grupo(f"rojo_{f}", rojo, (CONT[0], CONT[1], 0.4 + f))
    p += grupo("maqs", maqs, (CONT[0], CONT[1], 0.4))
    # sol enorme
    sol = [esfera((XC + 5.5, -24, 14.5), 7.0, "amarillo", "aparecer", t=0.34)]
    for k in range(10):
        a = math.radians(36 * k)
        b = (XC + 5.5 + 4.6 * math.cos(a), -24, 14.5 + 4.6 * math.sin(a))
        q = (XC + 5.5 + 6.2 * math.cos(a), -24, 14.5 + 6.2 * math.sin(a))
        r = segmento(b, q, 0.5, "naranja", "aparecer", t=0.36, mudo=True)
        r["tipo"] = "cono"
        sol.append(r)
    p += grupo("sol", sol, (XC + 5.5, -24, 14.5))
    # humo
    humo = []
    for k in range(10):
        d = rnd.uniform(1.0, 1.7)
        humo.append(esfera((CONT[0] + rnd.uniform(-3.8, 3.8), CONT[1] + 1.5 + rnd.uniform(-0.2, 0.5),
                            3.6 + rnd.uniform(0, 1.2)), (d * 1.3, d, d * 0.85),
                           rnd.choice(("negro", "acero", "acero")), "aparecer",
                           t=0.72 + 0.1 * k / 10, mudo=k % 4 != 0))
    return p + grupo("humo", humo, (CONT[0], CONT[1], 4))


def _acc_calor():
    a = [{"id": "sol", "t": 0.42, "durf": 0.22, "escala": 1.45},
         {"id": "humo", "t": 0.84, "durf": 0.16, "mover": (0, 0, 1.6), "suave": "lineal"}]
    k = 0
    for f in range(FILAS):
        for c in range(COLS):          # los ventiladores se paran uno a uno
            fin = 0.8 + 0.17 * k / (FILAS * COLS)
            a.append(_girar(f"cf_{f}_{c}", 0.24, fin - 0.24, round(14 * (fin - 0.24))))
            k += 1
    return a


LIMPIAR_CONT = ([{"id": g, "t": 0.0, "dur": 0.04, "quitar": True}
                 for g in ["sol", "humo", "maqs"] + [f"rojo_{f}" for f in range(FILAS)]]
                + [{"id": f"cf_{f}_{c}", "t": 0.0, "dur": 0.04, "quitar": True}
                   for f in range(FILAS) for c in range(COLS)])


# --- Escena 4B: tanques de inmersión -------------------------------------------------------------
SUBE = 4.2      # altura desde la que bajan las máquinas al tanque


def _placas(gid, x, n, ancho, color, t):
    g = []
    for i in range(n):
        dx = -1.1 + 2.2 * (i + 0.5) / n
        g += [cubo((x + dx, TY, 0.85 + SUBE), (ancho, 1.4, 0.95), "acero", "aparecer", t=t, mudo=i != 0),
              cubo((x + dx, TY, 1.36 + SUBE), (ancho, 1.4, 0.08), color, "aparecer", t=t, mudo=True)]
    return grupo(gid, g, (x, TY, 0.85 + SUBE))


def _inmersion():
    p = []
    burb = []
    for k, x in enumerate(TANQUES):
        t = 0.04 + 0.05 * k
        s = {"t": t, "desde_abajo": 2.2}
        p += [cubo((x, TY, 0.1), (3.0, 2.0, 0.1), "acero", "subir", **s),
              cubo((x, TY - 0.95, 0.8), (3.0, 0.1, 1.5), "acero", "subir", **s, mudo=True),
              cubo((x, TY + 0.95, 0.8), (3.0, 0.1, 1.5), "acero", "subir", **s, mudo=True),
              cubo((x - 1.45, TY, 0.8), (0.1, 2.0, 1.5), "acero", "subir", **s, mudo=True),
              cubo((x + 1.45, TY, 0.8), (0.1, 2.0, 1.5), "acero", "subir", **s, mudo=True),
              cubo((x, TY, 0.72), (2.8, 1.8, 1.16), "vidrio", "subir", **s, mudo=True)]
        p += _placas(f"inm_{k}", x, 4, 0.36, "naranja", 0.1 + 0.02 * k)
        for _ in range(7):
            burb.append(esfera((x + rnd.uniform(-1.2, 1.2), TY + rnd.uniform(-0.75, 0.75), 1.3),
                               rnd.uniform(0.14, 0.24), "blanco", "aparecer", t=0.42 + 0.05 * rnd.random(), mudo=True))
    p += grupo("burbujas", burb, (TANQUES[1], TY, 1.3))
    # radiador fuera, con sus dos ventiladores, y los tubos de ida y vuelta
    rx, ry = RAD
    p += [cubo((rx, ry, 0.25), (3.6, 1.2, 0.3), "negro", "subir", t=0.5, mudo=True),
          cubo((rx, ry, 1.75), (3.4, 0.8, 2.7), "acero", "subir", t=0.5)]
    for i, s in enumerate((-1, 1)):
        c = (rx + s * 0.82, ry + 0.42, 1.75)
        p.append(cilindro(c, 0.7, 0.08, "negro", "subir", (90, 0, 0), t=0.5, mudo=True))
        q = (c[0], c[1] + 0.07, c[2])
        p += grupo(f"rad_f{i}", [cubo(q, (1.2, 0.05, 0.2), "blanco", "aparecer", t=0.58, mudo=True),
                                 cubo(q, (0.2, 0.05, 1.2), "blanco", "aparecer", t=0.58, mudo=True)], q)
    x1 = TANQUES[-1] + 1.5
    p += [segmento((TANQUES[0] + 1.5, TY + 0.4, 1.0), (TANQUES[1] - 1.5, TY + 0.4, 1.0), 0.13, "rojo", "aparecer",
                   t=0.6, mudo=True),
          segmento((TANQUES[1] + 1.5, TY + 0.4, 1.0), (TANQUES[2] - 1.5, TY + 0.4, 1.0), 0.13, "rojo", "aparecer",
                   t=0.62, mudo=True),
          segmento((x1, TY + 0.4, 1.0), (rx - 1.7, ry + 0.2, 1.0), 0.15, "rojo", "aparecer", t=0.64),
          segmento((rx - 1.7, ry - 0.2, 0.5), (x1, TY - 0.4, 0.5), 0.15, "azul", "aparecer", t=0.7)]
    return p


def _acc_inmersion():
    a = list(LIMPIAR_CONT)
    for k in range(3):
        a.append({"id": f"inm_{k}", "t": 0.16 + 0.04 * k, "durf": 0.14, "mover": (0, 0, -SUBE),
                  "sonido": "splash", "sonido_en": 0.8})
    a += _bucle([("burbujas", (0, 0, 0.4))], 3, 0.55, 1.0)
    a += [{"id": f"rad_f{i}", "t": 0.6, "hasta_fin": True, "girar": (0, 360 * 60, 0)} for i in (0, 1)]
    return a


# --- Escena 5A: el halving ----------------------------------------------------------------------
ALTO_M = 10.0     # la moneda gigante aparece arriba y cae


def _halving():
    p = []
    px, py = PILA
    alta = []
    for k in range(8):
        c = cilindro((px, py, 0.2 + 0.3 * k), 0.95, 0.27, "dorado" if k % 2 == 0 else "amarillo", "caer",
                     altura_caida=4, t=0.01 + 0.012 * k, mudo=k % 3 != 0)
        if k >= 4:
            alta.append(c)
        else:
            p.append(c)
    p += grupo("pila_alta", alta, (px, py, 1.4))
    mx, my = MONEDA
    cz = RM + 0.08 + ALTO_M
    izq, der = [], []
    for radio, grosor, color, n in ((RM, 0.44, "dorado", 10), (RM * 0.66, 0.54, "amarillo", 7)):
        h = 2 * radio / n
        for j in range(n):
            z = -radio + (j + 0.5) * h
            w = math.sqrt(max(0.0, radio * radio - z * z)) * 1.04
            w = max(w, 0.35)
            for lado, s in ((izq, -1), (der, 1)):
                lado.append(cubo((mx + s * (w / 2 + 0.02), my, cz + z), (w, grosor, h + 0.01), color,
                                 "aparecer", t=0.17, mudo=True))
    p += grupo("mon_i", izq, (mx, my, 0.08 + ALTO_M)) + grupo("mon_d", der, (mx, my, 0.08 + ALTO_M))
    return p


def _acc_halving():
    a = _bucle([("burbujas", (0, 0, 0.4))], 6)
    for g, s in (("mon_i", -1), ("mon_d", 1)):
        a.append({"id": g, "t": 0.2, "durf": 0.09, "mover": (0, 0, -ALTO_M), "suave": "rebote",
                  **({"sonido": "golpe", "sonido_en": 0.35} if s < 0 else {})})
        a.append({"id": g, "t": 0.47, "durf": 0.07, "mover": (s * 0.35, 0, 0), "girar": (0, s * 13, 0),
                  "suave": "rebote", **({"sonido": "crash"} if s < 0 else {})})
    a += [{"id": "mon_d", "t": 0.58, "durf": 0.08, "girar": (0, 77, 0), "mover": (0.4, 0, 0),
           "suave": "acelera", "sonido": "golpe", "sonido_en": 1.0},
          {"id": "mon_d", "t": 0.67, "durf": 0.05, "quitar": True},
          {"id": "pila_alta", "t": 0.82, "durf": 0.05, "mover": (0, 0, 1.2), "suave": "frena"},
          {"id": "pila_alta", "t": 0.875, "durf": 0.04, "quitar": True, "sonido": "pop"}]
    return a


# --- Escena 5B: chips nuevos y medidor ------------------------------------------------------------
def _chips():
    p = []
    for k, x in enumerate(TANQUES):
        p += _placas(f"nuevo_{k}", x, 6, 0.2, "verde", 0.3 + 0.03 * k)
    mx, my = MEDIDOR
    c = (mx, my, 2.7)
    p += [cubo((mx, my, 0.8), (0.3, 0.3, 1.5), "negro", "aparecer", t=0.02, mudo=True),
          cilindro(c, 1.35, 0.24, "negro", "aparecer", (90, 0, 0), t=0.02),
          cilindro((mx, my + 0.1, 2.7), 1.15, 0.1, "blanco", "aparecer", (90, 0, 0), t=0.02, mudo=True)]
    for k in range(7):                       # marcas: verde a la izquierda, rojo a la derecha
        ang = math.radians(-75 + 25 * k)
        q = (mx - 0.9 * math.sin(ang), my + 0.17, 2.7 + 0.9 * math.cos(ang))
        p.append(cubo(q, (0.2, 0.05, 0.2), ("verde", "verde", "verde", "amarillo", "amarillo", "rojo", "rojo")[k],
                      "aparecer", t=0.03, mudo=True))
    p += grupo("aguja", [cubo((mx, my + 0.22, 3.1), (0.14, 0.06, 0.95), "rojo", "aparecer", t=0.03, mudo=True),
                         cilindro((mx, my + 0.22, 2.7), 0.16, 0.1, "negro", "aparecer", (90, 0, 0), t=0.03,
                                  mudo=True)], (mx, my + 0.22, 2.7))
    return p


def _acc_chips():
    a = [{"id": "aguja", "t": 0.0, "dur": 0.0, "girar": (0, -62, 0), "suave": "lineal"}]
    for k in range(3):
        a += [{"id": f"inm_{k}", "t": 0.05 + 0.04 * k, "durf": 0.14, "mover": (0, 0, SUBE), "sonido": "subida"},
              {"id": f"inm_{k}", "t": 0.2 + 0.04 * k, "durf": 0.04, "quitar": True},
              {"id": f"nuevo_{k}", "t": 0.38 + 0.04 * k, "durf": 0.14, "mover": (0, 0, -SUBE),
               "sonido": "splash", "sonido_en": 0.8}]
    a += _bucle([("burbujas", (0, 0, 0.4))], 4)
    a.append({"id": "aguja", "t": 0.62, "durf": 0.16, "girar": (0, 85, 0), "suave": "rebote"})
    return a


# --- Escena 6: prueba final -------------------------------------------------------------------------
LEJOS_C = 9.0


def _prueba():
    p = _balanza(BAL_C, "bal_c", anim="aparecer", n_monedas=9, t=0.0)
    p += _sobre(BAL_C, "sobre_c", LEJOS_C, anim="aparecer", t=0.02)
    # el precio se desploma
    x, y = PILA[0] + 6.0, PILA[1] + 0.4          # baja hacia -X: en pantalla, de izquierda a derecha
    pts = [(x, y, 6.6), (x - 1.3, y, 5.9), (x - 2.0, y, 6.4), (x - 3.2, y, 4.9), (x - 3.8, y, 5.3)]
    fl = [segmento(pts[i], pts[i + 1], 0.14, "rojo", "aparecer", t=0.63 + 0.025 * i, mudo=i % 2 == 1)
          for i in range(4)]
    fl += _flecha(pts[4], (x - 5.3, y, 3.2), "rojo", 0.14, t=0.73)
    return p + grupo("precio", fl, pts[2])


def _acc_prueba():
    a = [{"id": g, "t": 0.0, "dur": 0.04, "quitar": True} for g in ("mon_i",)]
    a += _inclinar("bal_c", "sobre_c", 0, -12, 0.0, 0.01, "lineal")
    a.append({"id": "sobre_c", "t": 0.1, "durf": 0.15, "mover": (-LEJOS_C, 0, 0), "suave": "frena",
              "sonido": "golpe", "sonido_en": 1.0})
    a += _inclinar("bal_c", "sobre_c", -12, -2, 0.255, 0.07)
    a += _inclinar("bal_c", "sobre_c", -2, -9, 0.33, 0.09, "rebote")
    ang = -9
    for k, nuevo in enumerate((-4, -11, -5, -10, -6, -9)):        # tiembla
        a += _inclinar("bal_c", "sobre_c", ang, nuevo, 0.76 + 0.036 * k, 0.034)
        ang = nuevo
    a += _bucle([("burbujas", (0, 0, 0.4))], 5)
    return a


# --- Escena 7: cierre -------------------------------------------------------------------------------
def _cierre():
    p = []
    cx, cy = CONT
    blo = []
    for k in range(7):
        x = cx - 2.4 + 0.8 * k + (0.6 if k % 2 else -0.6)
        blo += [cubo((x, cy, 5.0 + 2.6 * k), (1.5, 1.5, 1.5), "naranja" if k % 2 else "amarillo", "aparecer",
                     t=0.03 + 0.06 * k, mudo=k % 2 == 1),
                cubo((x, cy + 0.77, 5.0 + 2.6 * k), (0.9, 0.05, 0.9), "amarillo" if k % 2 else "naranja",
                     "aparecer", t=0.03 + 0.06 * k, mudo=True)]
    return grupo("suben", blo, (cx, cy, 5))


# --- Acciones de fondo -------------------------------------------------------------------------------
def _balancin(n):
    """El pozo bombea sin parar desde la escena 3B (t pasa de 1: sigue en las siguientes)."""
    a, ang = [], 0
    for k in range(n):
        nuevo = 9 if k % 2 == 0 else -9
        a.append({"id": "balancin", "t": 0.26 * k, "durf": 0.26, "girar": (0, nuevo - ang, 0)})
        ang = nuevo
    return a


def _calendario():
    a = []
    for k, t in ((2, 0.765), (1, 0.845)):
        a += [{"id": f"hoja_{k}", "t": t, "durf": 0.06, "mover": (0, 2.2, -3.4), "girar": (-80, 0, 0),
               "suave": "acelera", "sonido": "paso"},
              {"id": f"hoja_{k}", "t": t + 0.06, "dur": 0.05, "quitar": True}]
    return a


POS_SOBRE_A = (BAL_A[0] + _pos_sobre(0)[0], BAL_A[1], BAL_A[2] + 3.0 + _pos_sobre(0)[1])

ESCENAS = [
    {   # 0 — gancho: la cadena de bloques y, abajo, tu cuarto vacío
        "es": "Cada diez minutos, la red de bitcoin entrega tres coma uno dos cinco bitcoins a quien "
              "gane una carrera de cálculos. ¿Cómo construyes una máquina que la gane... sin arruinarte "
              "con la luz?",
        "camara": {"centro": (-1.4, CY, 13.6), "distancia": 13, "altura": 1.5, "angulo": 84},
        "camara_fin": {"centro": (0.8, -3.0, 2.4), "distancia": 12, "altura": 3.5, "angulo": 92},
        "piezas": _bloque_nuevo(),
        "acciones": [
            {"id": "nubes", "t": 0.0, "dur": 78.0, "velocidad": (0.6, 0, 0), "suave": "lineal"},
            {"id": "cadena", "t": 0.03, "durf": 0.12, "mover": (3.2, 0, 0), "sonido": "paso"},
        ] + [{"id": g, "t": 0.6, "durf": 0.03, "quitar": True} for g in ("cadena", "bloque_nuevo", "premio")],
        "etiquetas": [
            {"es": "CADA 10 MIN", "pos": (1.6, CY + 1.2, CZ + 1.1), "t": (0.03, 0.22), "alto": 1.6},
            {"es": "3,125 BTC", "pos": (-4.8, CY + 1.2, CZ - 1.0), "t": (0.27, 0.56), "alto": -2.0},
        ],
    },
    {   # 1A — lo enchufas en tu cuarto: salta el automático
        "es": "Compras un ASIC: doscientos setenta billones de cálculos por segundo. ¿Y si lo enchufas "
              "en tu cuarto? Tira como dos estufas: salta el automático.",
        "camara": {"centro": (0.6, -3.2, 2.6), "distancia": 10.5, "altura": 2, "angulo": 99},
        "camara_fin": {"centro": (1.0, -3.4, 2.6), "distancia": 10, "altura": 2, "angulo": 90},
        "piezas": _enchufar(),
        "acciones": _fans("asic", 0.55, 0.3, 6) + [
            {"id": "chispa", "t": 0.82, "durf": 0.05, "escala": 1.5, "suave": "frena", "sonido": "crash"},
            {"id": "automatico", "t": 0.82, "durf": 0.03, "mover": (0, 0, -0.5)},
            {"id": "bombilla", "t": 0.84, "dur": 0.05, "quitar": True},
            {"id": "asic_led", "t": 0.84, "dur": 0.05, "quitar": True},
            {"id": "chispa", "t": 0.88, "durf": 0.04, "quitar": True},
        ],
        "avisos": [{"es": "¡SALTA EL AUTOMÁTICO!", "t": (0.81, 0.99)}],
        "etiquetas": [
            {"es": "ASIC", "pos": (ASIC[0], ASIC[1], ASIC[2] + 1.3), "t": (0.08, 0.2), "alto": 1.5},
            {"es": "270 TH/s", "pos": (ASIC[0], ASIC[1], ASIC[2] + 1.3), "t": (0.2, 0.45), "alto": 1.5},
            {"es": "3.645 W", "pos": CABLE_1[2], "t": (0.62, 0.8), "alto": 2.5},
        ],
    },
    {   # 1B — circuito dedicado a 240 V
        "es": "Entonces le pones su propio circuito, a doscientos cuarenta voltios.",
        "camara": {"centro": (1.5, -3.4, 2.4), "distancia": 10.5, "altura": 2.5, "angulo": 84},
        "piezas": _circuito(),
        "acciones": [
            {"id": "cable_viejo", "t": 0.02, "dur": 0.1, "quitar": True},
            {"id": "cable_rojo", "t": 0.02, "dur": 0.1, "quitar": True},
            {"id": "automatico", "t": 0.1, "durf": 0.04, "mover": (0, 0, 0.5)},
            {"id": "bombilla", "t": 0.62, "durf": 0.03, "escala": 1000, "sonido": "pop"},
            {"id": "asic_led", "t": 0.62, "durf": 0.03, "escala": 1000},
        ] + _fans("asic", 0.63, 0.37, 4),
        "etiquetas": [
            {"es": "CIRCUITO DEDICADO", "pos": (CUADRO[0] + 1.5, CUADRO[1] + 0.3, CUADRO[2] + 0.9),
             "t": (0.28, 0.6), "alto": 1.4, "tam": 0.4},
            {"es": "240 V", "pos": (TOMA[0], TOMA[1] + 0.4, TOMA[2] + 0.5), "t": (0.62, 1.0), "alto": 2.2},
        ],
    },
    {   # 2A — tú solo contra toda la red: un bloque cada 70 años
        "es": "Minas tú solo. ¿Y si compite contigo toda la red? Es más de tres millones de veces más "
              "potente: un bloque cada setenta años.",
        "camara": {"centro": (XB, 0, 2.6), "distancia": 9, "altura": 2, "angulo": 82},
        "camara_fin": {"centro": (XB + 1.5, -4, 3.5), "distancia": 21, "altura": 6, "angulo": 92},
        "corte": True,
        "piezas": _maquina(*TU, "tu") + _red() + _hojas(),
        "acciones": _fans("tu", 0.0, 1.0, 16) + _calendario(),
        "avisos": [{"es": "¡70 AÑOS!", "t": (0.8, 0.99)}],
        "etiquetas": [
            {"es": "TÚ: 270 TH/s", "pos": (TU[0], TU[1], TU[2] + 1.3), "t": (0.03, 0.3), "alto": 1.4, "tam": 0.5},
            {"es": "RED: ~1.000 EH/s", "pos": (XB, -30, 4.4), "t": (0.4, 0.68), "alto": 4.0, "tam": 1.7},
            {"es": "2026", "pos": (CAL[0], CAL[1] + 0.2, 5.7), "t": (0.69, 0.77), "alto": 1.5, "tam": 1.0},
            {"es": "2060", "pos": (CAL[0], CAL[1] + 0.2, 5.7), "t": (0.775, 0.85), "alto": 1.5, "tam": 1.0},
            {"es": "2096", "pos": (CAL[0], CAL[1] + 0.2, 5.7), "t": (0.855, 1.0), "alto": 1.5, "tam": 1.0},
        ],
    },
    {   # 2B — pool de minería
        "es": "Entonces te unes a un pool: miles de mineros se reparten el premio.",
        "camara": {"centro": (XB, -7, -1), "distancia": 24, "altura": 17, "angulo": 97},
        "camara_fin": {"centro": (XB, -6, -1), "distancia": 22, "altura": 15, "angulo": 88},
        "corte": True,
        "piezas": _pool(),
        "acciones": _fans("tu", 0.0, 1.0, 10) + [
            {"id": "premio_b", "t": 0.62, "durf": 0.05, "escala": 1.25, "suave": "frena"},
            {"id": "premio_b", "t": 0.67, "durf": 0.04, "quitar": True, "sonido": "pop"},
        ],
        "etiquetas": [{"es": "POOL DE MINERÍA", "pos": (TU[0], TU[1], TU[2] + 1.35), "t": (0.26, 0.62), "alto": 2.4}],
    },
    {   # 3A — llega la factura de la luz: pierdes
        "es": "Ya cobras. ¿Y si llega la factura de la luz? Ganas ocho dólares al día y gastas "
              "dieciséis: pierdes.",
        "camara": {"centro": (3.4, -1.6, 2.0), "distancia": 11, "altura": 2.5, "angulo": 94},
        "camara_fin": {"centro": (4.0, -1.6, 2.0), "distancia": 10.5, "altura": 2.5, "angulo": 86},
        "corte": True,
        "piezas": _balanza(BAL_A, "bal_a", anim="aparecer", t=0.0) + _sobre(BAL_A, "sobre_a", 6.5, anim="aparecer", t=0.0),
        "acciones": _fans("asic", 0.0, 1.0, 12) + [
            {"id": "sobre_a", "t": 0.16, "durf": 0.17, "mover": (-6.5, 0, 0), "suave": "frena",
             "sonido": "golpe", "sonido_en": 1.0},
        ] + _inclinar("bal_a", "sobre_a", 0, 3, 0.335, 0.05)
          + _inclinar("bal_a", "sobre_a", 3, 15, 0.68, 0.1, "rebote", "golpe"),
        "avisos": [{"es": "¡PIERDES DINERO!", "t": (0.83, 0.99)}],
        "etiquetas": [
            {"es": "+8 $/DÍA", "pos": (BAL_A[0] - LB, BAL_A[1], BAL_A[2] + 2.3), "t": (0.44, 0.66), "alto": 2.6},
            {"es": "–16 $/DÍA", "pos": (POS_SOBRE_A[0], BAL_A[1], POS_SOBRE_A[2] + 0.2), "t": (0.67, 1.0),
             "alto": 1.3},
        ],
    },
    {   # 3B — te mudas al pozo: el gas que se quemaba mueve un generador
        "es": "Entonces te mudas a un pozo de petróleo que quemaba su gas sobrante.",
        "camara": {"centro": (XC - 9.5, -4, 2.5), "distancia": 17, "altura": 4, "angulo": 84},
        "camara_fin": {"centro": (XC + 4.5, -4, 0.5), "distancia": 27, "altura": 6, "angulo": 92},
        "corte": True,
        "piezas": _generador(),
        "acciones": _balancin(44) + [
            {"id": "trafico_c", "t": 0.0, "hasta_fin": True, "velocidad": (4, 0, 0)},
            {"id": "llama", "t": 0.05, "durf": 0.14, "escala": 1.2},
            {"id": "llama", "t": 0.2, "durf": 0.14, "escala": 0.8},
            {"id": "llama", "t": 0.35, "durf": 0.14, "escala": 1.2},
            {"id": "llama", "t": 0.6, "durf": 0.08, "quitar": True, "sonido": "subida"},
            {"id": "gen_fan", "t": 0.7, "hasta_fin": True, "girar": (0, 360 * 80, 0)},
        ],
        "etiquetas": [
            {"es": "GAS QUEMADO", "pos": (ANTORCHA[0], ANTORCHA[1] + 0.5, 9.4), "t": (0.24, 0.6), "alto": 1.6},
            {"es": "GENERADOR", "pos": (GEN[0], GEN[1] + 0.6, 2.7), "t": (0.66, 1.0), "alto": 3.2},
        ],
    },
    {   # 4A — ola de calor: se recalientan y se apagan
        "es": "Llenas un contenedor con cien máquinas. ¿Y si llega una ola de calor de cuarenta y cinco "
              "grados? Se recalientan y se apagan.",
        "camara": {"centro": (CONT[0], CONT[1], 1.0), "distancia": 12, "altura": 3, "angulo": 98},
        "camara_fin": {"centro": (CONT[0], CONT[1], 2.6), "distancia": 15.5, "altura": 2.5, "angulo": 88},
        "piezas": _llenar(),
        "acciones": _acc_calor(),
        "avisos": [{"es": "¡SE RECALIENTAN!", "t": (0.72, 0.99)}],
        "etiquetas": [
            {"es": "x100", "pos": (CONT[0], CONT[1] + 1.2, 3.7), "t": (0.17, 0.4), "alto": 1.6},
            {"es": "45 °C", "pos": (XC + 5.5, -23, 10.6), "t": (0.5, 0.71), "alto": -5.0, "tam": 2.2},
        ],
    },
    {   # 4B — inmersión en aceite dieléctrico
        "es": "Entonces las sumerges en aceite dieléctrico: no conduce y se lleva el calor.",
        "camara": {"centro": (TANQUES[1], TY, -0.6), "distancia": 13.5, "altura": 7, "angulo": 100},
        "camara_fin": {"centro": (TANQUES[1] + 4.6, TY, -0.6), "distancia": 16.5, "altura": 6.5, "angulo": 84},
        "piezas": _inmersion(),
        "acciones": _acc_inmersion(),
        "etiquetas": [
            {"es": "INMERSIÓN", "pos": (TANQUES[1], TY, 1.7), "t": (0.38, 0.58), "alto": 3.0},
            {"es": "ACEITE DIELÉCTRICO", "pos": (TANQUES[1] + 0.9, TY + 0.6, 1.35), "t": (0.6, 1.0), "alto": 3.0},
        ],
    },
    {   # 5A — halving de 2028: cobras la mitad
        "es": "Todo funciona. ¿Y si llega el halving de dos mil veintiocho? El premio baja a uno coma "
              "cincuenta y seis bitcoins: cobras la mitad.",
        "camara": {"centro": (XC + 6.2, 6.0, 0.6), "distancia": 12.5, "altura": 3.5, "angulo": 99},
        "camara_fin": {"centro": (XC + 6.4, 6.0, 0.8), "distancia": 11.5, "altura": 3.5, "angulo": 90},
        "corte": True,
        "piezas": _halving(),
        "acciones": _acc_halving(),
        "avisos": [{"es": "¡COBRAS LA MITAD!", "t": (0.8, 0.99)}],
        "etiquetas": [
            {"es": "2028", "pos": (MONEDA[0], MONEDA[1], 2 * RM + 0.1), "t": (0.26, 0.46), "alto": 1.3},
            {"es": "3,125 » 1,5625 BTC", "pos": (MONEDA[0] - 1.0, MONEDA[1] + 0.3, 2 * RM - 0.2),
             "t": (0.5, 0.79), "alto": 1.6},
        ],
    },
    {   # 5B — chips nuevos, 30 % menos de luz por cálculo
        "es": "Entonces cambias a chips nuevos que gastan un treinta por ciento menos de luz por cálculo.",
        "camara": {"centro": (TANQUES[1] + 1.6, TY + 0.2, 0.2), "distancia": 15.5, "altura": 6, "angulo": 99},
        "camara_fin": {"centro": (TANQUES[1] + 3.0, TY + 0.2, 0.4), "distancia": 14.5, "altura": 5, "angulo": 87},
        "corte": True,
        "piezas": _chips(),
        "acciones": _acc_chips(),
        "etiquetas": [
            {"es": "13,5 » 9,5 J/TH", "pos": (MEDIDOR[0], MEDIDOR[1] + 0.3, 4.0), "t": (0.3, 0.62), "alto": 1.5},
            {"es": "–30 %", "pos": (MEDIDOR[0], MEDIDOR[1] + 0.3, 4.0), "t": (0.63, 1.0), "alto": 1.5},
        ],
    },
    {   # 6 — prueba final: vuelve la factura y la balanza aguanta
        "es": "¿Y ahora? Llega la factura... y la luz cuesta menos de lo que minas. Eso sí: si el "
              "bitcoin se desploma, vuelves a perder.",
        "camara": {"centro": (MONEDA[0] - 0.5, MONEDA[1], 1.2), "distancia": 10.5, "altura": 3, "angulo": 84},
        "camara_fin": {"centro": (MONEDA[0] - 1.8, MONEDA[1], 1.8), "distancia": 12.5, "altura": 3, "angulo": 95},
        "corte": True,
        "piezas": _prueba(),
        "acciones": _acc_prueba(),
        "avisos": [{"es": "¡AGUANTA!", "t": (0.37, 0.6)}],
    },
    {   # 7 — cierre: la granja de noche y los bloques subiendo
        "es": "¡Bien! Has construido una granja de minería de bitcoin. ¿Qué construimos mañana?",
        "final": True,
        "camara": {"centro": (XC + 9, -1, 5), "distancia": 24, "altura": 6, "angulo": 102},
        "camara_fin": {"centro": (XC + 3.5, -2, 11), "distancia": 40, "altura": 9, "angulo": 88},
        "corte": True,
        "piezas": _cierre(),
        "acciones": [
            {"id": "noche", "t": 0.0, "dur": 0.0, "mover": (0, 0, 300), "suave": "lineal"},
            {"id": "precio", "t": 0.0, "dur": 0.04, "quitar": True},
            {"id": "nubes", "t": 0.0, "dur": 0.04, "quitar": True},
            {"id": "suben", "t": 0.03, "hasta_fin": True, "velocidad": (0, 0, 2.4)},
        ],
        "confeti": (XC + 5, 0, 9),
    },
]
