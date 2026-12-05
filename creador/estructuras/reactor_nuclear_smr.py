"""¿Cómo se hace una central nuclear? (un reactor modular pequeño, SMR) — video corto, ~60 s

Cadena de pruebas (haces algo -> ¿y si...? -> se ve el fallo -> arreglo con su nombre).
Dos decorados separados en el eje X; todas las cámaras miran hacia -Y (con la cámara en +Y,
+X queda a la IZQUIERDA de la pantalla; por eso casi todo se escribe con "sx" = derecha de
la pantalla, y las funciones _a() y _b() lo convierten a coordenadas del mundo):

  x = 0     la central: obra a la orilla de un lago, con las casitas en la otra orilla.
            El suelo está cortado en y = YC (se ve el pozo en sección) y delante hay un foso.
            Una "tapa" de césped (grupo tapa_f) cubre el foso en los planos generales
            (gancho, 3A y cierre) y se quita de golpe en los cortes a la sección (3B-5).
  x = 300   la olla: un diagrama gigante de la vasija cortada por la mitad, en la obra.

Guion aprobado por el usuario (voz exacta · aviso · etiquetas):

 0. Gancho. "¿Cómo construyes una central nuclear que da luz a trescientas mil casas? En
    sesenta segundos."  Título: ¿CÓMO SE HACE UNA CENTRAL NUCLEAR?
    Etiquetas: 300.000 CASAS, 60 SEGUNDOS.
 1A. "Metes uranio en una olla gigante de agua. ¿Y si se rompe la bomba que mueve el agua?
    El uranio se calienta de más."  Aviso: ¡SE CALIENTA DE MÁS!  Etiquetas: URANIO, BOMBA.
 1B. "Entonces la haces alta, como una chimenea: el agua caliente sube sola."
    Etiquetas: COMO UNA CHIMENEA, SIN BOMBA.
 2A. "Lo apagas, pero sigue caliente como una plancha. ¿Y si se va la luz? El agua se
    evapora."  Aviso: ¡SE VA LA LUZ!  Etiqueta: SIGUE CALIENTE.
 2B. "Entonces pones piscinas encima que lo enfrían solas siete días."
    Etiquetas: PISCINAS ENCIMA, 7 DÍAS SIN LUZ.
 3A. "Lo levantas sobre el suelo. ¿Y si hay un terremoto? Se balancea como un árbol."
    Aviso: ¡TERREMOTO!  Etiqueta: EN LA SUPERFICIE.
 3B. "Entonces lo entierras en un pozo de treinta y cinco metros."
    Etiquetas: POZO DE 35 M, BAJO TIERRA.
 4A. "¿Y si ocho pisos pesan demasiado? El suelo cede y se tuerce."
    Aviso: ¡SE HUNDE!  Etiqueta: 8 PISOS.
 4B. "Entonces pones una losa de novecientas cincuenta y tres toneladas que reparte el
    peso."  Etiquetas: LOSA DE 953 T, REPARTE EL PESO.
 5. Prueba final. "Tiembla, se va la luz... y aguanta una semana solo."  Aviso: ¡AGUANTA!
 6. Cierre. "¡Bien! Has construido un reactor nuclear. ¿Qué construimos mañana?"
    Etiqueta: 300.000 CASAS.

Trucos de esta escena:
 - La olla es un relieve plano de cara a la cámara (acero detrás, hueco oscuro, agua y, por
   delante, las barras). El agua es un grupo que baja escondiéndose tras el fondo de la olla
   y el pedestal, que sobresalen hacia la cámara: así "baja el nivel".
 - "La olla se estira": tramos nuevos con anim="crecer" y la tapa (con la turbina) que sube
   a la vez con la misma curva ("atras", 0,7 s).
 - Cambios de color de las barras: unas barras rojas / naranjas algo más gruesas aparecen
   encima de las amarillas y luego se quitan.
 - Flechas y vapor en bucle (_viajes): cada flecha es un grupo que crece, viaja, encoge y
   vuelve de golpe al punto de salida mientras no se ve. Empiezan escondidas (OCULTOS).
 - El calendario lleva los números del 1 al 7 hechos con cubos (como un reloj digital),
   guardados bajo tierra; cada uno sube de golpe cuando le toca y vuelve a bajar.
 - El pozo: el suelo va en bloques y el "tapón" (grupo tapon) se hunde dentro de la capa
   blanda de abajo. La losa, los cables de la grúa y los bultos de tierra esperan bajo tierra.
 - La "noche" del cierre es un telón y un suelo azul oscuro (grupo noche) que suben; el sol
   de Blender no cambia. La obra (grupo obra_a) se guarda bajo tierra y aparece la central
   terminada.
 - Colores propios: se añaden a COLORES al cargar este archivo, sin tocar piezas.py.
"""
import math
import random

from piezas import (COLORES, cadena, cilindro, cono, cubo, equis, esfera, grupo, modelo, nube, parabola, segmento,
                    texto3d)

COLORES.update({
    "tierra":    (0.56, 0.40, 0.22),    # el solar de la obra
    "suelo_c":   (0.40, 0.25, 0.13),    # tierra firme, en el corte
    "blanda":    (0.72, 0.56, 0.33),    # tierra blanda del fondo
    "veta":      (0.25, 0.14, 0.07),
    "camino":    (0.47, 0.33, 0.18),
    "hormigon":  (0.56, 0.55, 0.52),
    "acero_osc": (0.13, 0.15, 0.19),
    "hueco":     (0.20, 0.25, 0.33),    # interior de la olla sin agua (vapor)
    "agua_c":    (0.36, 0.70, 0.98),    # agua de la olla (clara, para que se lean las flechas)
    "agua_p":    (0.10, 0.42, 0.95),    # agua de la piscina
    "noche":     (0.015, 0.035, 0.13),
    "lago_n":    (0.03, 0.10, 0.30),
    "humo":      (0.34, 0.34, 0.36),
    "jardin":    (0.36, 0.66, 0.20),    # césped cuidado de las casas
    "acera":     (0.78, 0.76, 0.72),
})

TEMA = "energia"
TITULO = {"es": "¿CÓMO SE HACE\nUNA CENTRAL\nNUCLEAR?"}
CAMARA = {"lente": 24}

rnd = random.Random(953)

# --- Medidas -----------------------------------------------------------------------------
XA, XB = 0.0, 300.0
Y_CAMINO, Y_VALLA = -17.0, -21.0
Y_LAGO0, Y_LAGO1 = -26.0, -80.0          # orillas del lago
Y_CASAS = -95.0                          # fila de casas del pueblo
Y_CALLE = -85.5                          # su calle, junto al lago
L_CASA = 9.0
X_PUENTE, X_LINEA = 5.0, -6.0            # sx del puente y de la línea de alta tensión
LADO = 29.0                              # medio ancho del recinto
Y_FRENTE, Y_CARRETERA = 10.0, 14.6       # valla de entrada y carretera de acceso
OFF = 300.0                              # lo que sube el telón de noche

# La central (decorado A). 1 unidad = 2,5 m: el pozo mide 14 unidades (35 m).
YC = 8.0                                 # cara del corte del suelo
RP = 5.6                                 # medio ancho del pozo
YE = YC - RP                             # eje del edificio y del pozo
RE = 4.0                                 # radio del edificio
PROF = 14.0                              # hondo del pozo
PISO = PROF / 8                          # 8 pisos
Z_FOSO = -19.0
ALTO_E = PROF + 0.5 + RE + 0.4                      # hasta la punta de la cúpula
LOSA = 1.0                               # canto de la losa
YPAN = YE + RE + 0.15                    # cara de la "ventana" del edificio

# La olla (decorado B)
HW, WT = 2.6, 0.45                       # medio ancho interior y pared
Z0 = 1.8                                 # fondo interior
TOPE1 = 7.8                              # borde de la olla baja
EXT = 6.0                                # lo que se estira
NIVEL1, NIVEL2 = 7.0, 12.6               # nivel del agua (olla baja / alta)
BAJA = 4.4                               # lo que baja el agua al evaporarse
BARRAS = (-1.8, -0.9, 0.0, 0.9, 1.8)
BOMBA = (-5.6, 2.7)                      # (sx, z)
TURB = (5.2, 10.9)
Z_PISC = TOPE1 + EXT + 0.6 + 2.2         # base de la piscina (16,6)
CAL_B = (5.9, 2.8)                       # calendario junto a la olla
CAL_A = (15.2, 3.6)                      # calendario en la central
INTERR = (-6.0, 3.8)                     # interruptor
PLANCHA = (5.7, 2.6)                     # (sx, y)
POSTE_B = (-8.3, -1.0)

VAPOR = []                               # bolas de vapor de las torres (grupo vapor_t)
OCULTOS = []                             # grupos que empiezan escondidos (encogidos)
ENTERRADO = 40.0                         # lo que se entierran los números del calendario


def _a(sx, y, z):
    return (XA - sx, y, z)


def _b(sx, z, y=0.0):
    return (XB - sx, y, z)


# --- Ayudas -------------------------------------------------------------------------------
def _flecha(gid, c, s=1, color="rojo", e=1.0, anim="ninguna", **ex):
    """Flecha vertical centrada en c (s = 1 hacia arriba, -1 hacia abajo)."""
    x, y, z = c
    return grupo(gid, [cubo((x, y, z - s * 0.32 * e), (0.36 * e, 0.22 * e, 0.9 * e), color, anim, **ex),
                       cono((x, y, z + s * 0.45 * e), 0.5 * e, 0.8 * e, color, anim,
                            (0 if s > 0 else 180, 0, 0), **ex)], c)


def _viajes(gid, t0, t1, n, d, pop=0.028):
    """n viajes seguidos de un grupo escondido: crece, se mueve d, encoge y vuelve de golpe."""
    a, paso = [], (t1 - t0) / n
    for k in range(n):
        s = t0 + k * paso
        a += [{"id": gid, "t": s, "durf": pop, "escala": 1000.0, "suave": "frena"},
              {"id": gid, "t": s + pop, "durf": paso - 2 * pop - 0.012, "mover": d, "suave": "lineal"},
              {"id": gid, "t": s + paso - pop - 0.012, "durf": pop, "quitar": True},
              {"id": gid, "t": s + paso - 0.011, "durf": 0.006, "mover": [-c for c in d]}]
    return a


def _temblor(gid, t0, t1, amp, n, sonido=None):
    """El grupo se sacude de lado a lado y acaba donde empezó."""
    a, paso, pos = [], (t1 - t0) / n, 0.0
    for k in range(n):
        meta = 0.0 if k == n - 1 else amp * (1 if k % 2 == 0 else -1)
        acc = {"id": gid, "t": t0 + k * paso, "durf": paso * 0.92, "mover": (meta - pos, 0, 0)}
        if sonido and k % 2 == 0:
            acc["sonido"] = sonido
        a.append(acc)
        pos = meta
    return a


def _vaiven(gid, t0, t1, angulos, **extra):
    """El grupo se balancea alrededor de su pivote (grados en el eje Y) y acaba derecho."""
    a, paso, ang = [], (t1 - t0) / (len(angulos) + 1), 0.0
    for k, meta in enumerate(list(angulos) + [0.0]):
        a.append({"id": gid, "t": t0 + k * paso, "durf": paso * 0.94, "girar": (0, meta - ang, 0),
                  **(extra if k == 0 else {})})
        ang = meta
    return a


def _obrero(x, y, z=0.0, rumbo=0, alto=1.0):
    """Obrero con chaleco y casco. (Los modelos mini-characters salen con una esfera blanca
    gigante al importarlos, así que se hacen con primitivas.)"""
    k, r = alto, (0, 0, rumbo)
    return [cubo((x, y, z + 0.2 * k), (0.26 * k, 0.2 * k, 0.4 * k), "azul_osc", "ninguna", r),
            cubo((x, y, z + 0.58 * k), (0.36 * k, 0.24 * k, 0.38 * k), "naranja", "ninguna", r),
            esfera((x, y, z + 0.87 * k), 0.24 * k, "piel", "ninguna"),
            esfera((x, y, z + 0.96 * k), (0.3 * k, 0.3 * k, 0.16 * k), "amarillo", "ninguna")]


def _cono(x, y):
    return modelo("city-kit-roads/construction-cone", (x, y, 0), alto=0.55, anim="ninguna")


ARBOLES = ("tree-default", "tree-oak", "tree-detailed", "tree-fat", "tree-pineroundc", "tree-pinetalla",
           "tree-simple", "tree-tall", "tree-pinedefaulta", "tree-default-dark", "tree-oak-dark")


def _arbol(x, y, h=None, pino=False, z=0.0):
    nombre = rnd.choice(("tree-pineroundc", "tree-pinetalla", "tree-pinedefaulta")) if pino else rnd.choice(ARBOLES)
    return modelo("nature-kit/" + nombre, (x, y, z), alto=h or rnd.uniform(3.6, 6.2), rumbo=rnd.uniform(0, 360),
                  anim="ninguna")


def _grua(x, y, h, brazo=8.0, rumbo=0):
    """Grúa torre amarilla."""
    ca, sa = math.cos(math.radians(rumbo)), math.sin(math.radians(rumbo))
    p = [cubo((x, y, h / 2), (0.6, 0.6, h), "amarillo", "ninguna"),
         cubo((x + ca * brazo * 0.3, y + sa * brazo * 0.3, h + 0.2), (brazo * 1.4, 0.4, 0.4), "amarillo",
              "ninguna", (0, 0, rumbo)),
         cubo((x - ca * brazo * 0.3, y - sa * brazo * 0.3, h - 0.25), (1.5, 0.9, 0.8), "concreto", "ninguna",
              (0, 0, rumbo)),
         cubo((x, y, h + 1.1), (0.36, 0.36, 1.6), "amarillo", "ninguna"),
         cubo((x + ca * 0.6, y + sa * 0.6, h - 0.6), (0.9, 0.9, 0.9), "blanco", "ninguna", (0, 0, rumbo)),
         cubo((x, y, 0.2), (1.8, 1.8, 0.4), "hormigon", "ninguna")]
    for z in range(2, int(h), 2):                       # bandas de la celosía
        p.append(cubo((x, y, z), (0.7, 0.7, 0.12), "negro", "ninguna"))
    return p


def _poste(gid, x, y, h=7.0):
    """Poste de luz con dos bombillas. Grupos: gid (poste, gira por la base) y gid_luz."""
    p = [cilindro((x, y, h / 2), 0.17, h, "madera", "ninguna"),
         cubo((x, y, h - 0.45), (3.0, 0.22, 0.22), "madera", "ninguna")]
    luz = []
    for dx in (-1.2, 1.2):
        p += [cilindro((x + dx, y, h - 0.85), 0.05, 0.6, "negro", "ninguna"),
              esfera((x + dx, y, h - 1.45), 0.66, "humo", "ninguna")]
        luz.append(esfera((x + dx, y, h - 1.45), 0.84, "amarillo", "ninguna"))
    return grupo(gid, p, (x, y, 0)) + grupo(gid + "_luz", luz, (x, y, h - 1.45))


# Casas de city-kit-suburban (fachada hacia +Y). Para un largo de 8: (dx de las ventanas de arriba, z, ancho, alto)
CASAS = {"e": ((2.6, 0.35, -2.0), 3.4, 1.5, 0.85), "t": ((2.15, 0.0, -2.15), 3.2, 0.9, 0.95)}


def _casa(x, y, k):
    """Casa con jardín, valla, árbol, entrada y coche. Devuelve (piezas, [(centro, ancho, alto) de sus ventanas])."""
    tipo = "et"[k % 2]
    f = L_CASA / 8
    dxs, z, w, h = CASAS[tipo]
    lado = 1 if k % 2 else -1
    p = [cubo((x, y + 1.0, 0.1), (L_CASA + 4.0, 11.0, 0.2), "jardin", "ninguna"),
         modelo("city-kit-suburban/building-type-" + tipo, (x, y, 0.2), largo=L_CASA, rumbo=0, anim="ninguna"),
         cubo((x + lado * 5.4, y + 4.6, 0.22), (2.0, 4.8, 0.06), "acera", "ninguna"),
         modelo("car-kit/" + ("sedan", "suv", "hatchback-sports", "van")[k % 4], (x + lado * 5.4, y + 4.2, 0.25),
                largo=2.7, rumbo=0, anim="ninguna"),
         modelo("city-kit-suburban/tree-small", (x - lado * 5.3, y + 4.4, 0.2), alto=3.6, anim="ninguna"),
         cubo((x - lado * 1.4, y + 6.45, 0.45), (10.4, 0.14, 0.66), "blanco", "ninguna")]      # valla del jardín
    ventanas = [((x + dx * f, y + 3.4 * f, 0.2 + z * f), w * f, h * f) for dx in dxs]
    return p, ventanas


def _torre_at(x, y, h=11.0):
    """Torre de alta tensión."""
    p = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.append(segmento((x + 1.4 * sx, y + 1.4 * sy, 0), (x + 0.3 * sx, y + 0.3 * sy, h * 0.72), 0.1, "acero",
                              "ninguna"))
    p.append(cubo((x, y, h * 0.86), (0.5, 0.5, h * 0.3), "acero", "ninguna"))
    for q, (z, a) in enumerate(((h * 0.76, 5.4), (h * 0.92, 3.6))):
        p.append(cubo((x, y, z), (a, 0.22, 0.22), "acero", "ninguna"))
        for sx in (-1, 1):
            p.append(cilindro((x + sx * (a / 2 - 0.15), y, z - 0.3), 0.09, 0.45, "blanco", "ninguna"))
    for z, a in ((h * 0.24, 2.1), (h * 0.48, 1.4)):
        p.append(cubo((x, y, z), (a, a, 0.12), "acero", "ninguna"))
    return p


def _valla(xa, ya, xb, yb, paso=3.2):
    """Valla del recinto: postes y tres barras, de (xa, ya) a (xb, yb)."""
    largo = math.hypot(xb - xa, yb - ya)
    ang = math.degrees(math.atan2(yb - ya, xb - xa))
    p = [cubo(((xa + xb) / 2, (ya + yb) / 2, z), (largo, 0.07, 0.07), "acero", "ninguna", (0, 0, ang))
         for z in (0.45, 0.95, 1.45)]
    n = max(1, round(largo / paso))
    for k in range(n + 1):
        p.append(cilindro((xa + (xb - xa) * k / n, ya + (yb - ya) * k / n, 0.8), 0.09, 1.6, "acero_osc", "ninguna"))
    return p


def _carretera(x0, y, ancho_x=300, ancho=3.6, z=0.16, raya=6.0):
    """Carretera recta a lo largo de X, con raya discontinua."""
    p = [cubo((x0, y, z), (ancho_x, ancho, 0.06), "asfalto", "ninguna")]
    n = int(ancho_x / raya)
    for k in range(n):
        p.append(cubo((x0 - ancho_x / 2 + raya * (k + 0.5), y, z + 0.035), (raya * 0.45, 0.16, 0.02), "blanco",
                      "ninguna"))
    return p


def _puente(x, y0, y1, h=4.0, rampa=11.0):
    """Puente de carretera sobre el lago, de la central (y0) al pueblo (y1), con rampas."""
    ancho = 3.6
    la = math.hypot(rampa, h)
    ang = math.degrees(math.atan2(h, rampa))
    p = [cubo((x, y0 - rampa / 2, h / 2), (ancho, la, 0.4), "asfalto", "ninguna", (-ang, 0, 0)),
         cubo((x, y1 + rampa / 2, h / 2), (ancho, la, 0.4), "asfalto", "ninguna", (ang, 0, 0)),
         cubo((x, (y0 + y1) / 2, h), (ancho, y0 - y1 - 2 * rampa + 0.3, 0.4), "asfalto", "ninguna")]
    for sx in (-1, 1):
        p.append(cubo((x + sx * (ancho / 2 + 0.1), (y0 + y1) / 2, h + 0.35), (0.2, y0 - y1 - 2 * rampa, 0.5), "blanco",
                      "ninguna"))
    y = y0 - rampa
    while y >= y1 + rampa - 0.1:
        p += [cubo((x, y, h / 2 - 0.2), (2.6, 1.0, h - 0.4), "concreto", "ninguna"),
              cubo((x, y, h - 0.35), (4.2, 1.3, 0.3), "concreto", "ninguna")]
        y -= (y0 - y1 - 2 * rampa) / 4
    for y, z, zr in ((y0 - rampa * 0.55, h * 0.27, 0.0), (y1 + rampa * 0.55, h * 0.27, 0.0)):
        p.append(cubo((x, y, z), (2.4, 0.9, 2 * z), "concreto", "ninguna"))
    for k, y in enumerate((y0 - rampa - 6, (y0 + y1) / 2 + 3, y1 + rampa + 5)):
        p.append(modelo("car-kit/" + ("taxi", "delivery", "sedan")[k], (x + (0.8 if k % 2 else -0.8), y, h + 0.2),
                        largo=2.5, rumbo=0 if k % 2 else 180, anim="ninguna"))
    return p


def _velero(x, y, e=1.0):
    return [cubo((x, y, 0.3 * e), (3.0 * e, 1.0 * e, 0.5 * e), "blanco", "ninguna"),
            cubo((x, y, 0.62 * e), (2.2 * e, 0.8 * e, 0.16 * e), "madera", "ninguna"),
            cilindro((x, y, 2.0 * e), 0.06 * e, 3.2 * e, "madera", "ninguna"),
            cono((x - 0.1 * e, y, 2.2 * e), 0.95 * e, 2.6 * e, rnd.choice(("blanco", "rojo", "amarillo")), "ninguna")]


# Números del 1 al 7 con siete segmentos (a = arriba, g = medio, d = abajo; b, c = derecha; f, e = izquierda)
SEGMENTOS = {1: "bc", 2: "abged", 3: "abgcd", 4: "fgbc", 5: "afgcd", 6: "afgecd", 7: "abc"}


def _numero(gid, x0, y, sx, z, n, ancho=1.5, alto=2.6, g=0.34, color="negro"):
    """Número de siete segmentos centrado en (sx, z), guardado bajo tierra."""
    w, h = ancho / 2, alto / 2
    sitio = {"a": (0, h, 1), "g": (0, 0, 1), "d": (0, -h, 1), "b": (w, h / 2, 0), "c": (w, -h / 2, 0),
             "f": (-w, h / 2, 0), "e": (-w, -h / 2, 0)}
    p = []
    for s in SEGMENTOS[n]:
        dx, dz, horizontal = sitio[s]
        dim = (ancho + g, 0.2, g) if horizontal else (g, 0.2, h + g)
        p.append(cubo((x0 - sx - dx, y, z + dz - ENTERRADO), dim, color, "ninguna"))
    return grupo(gid, p, (x0 - sx, y, z - ENTERRADO))


def _calendario(pref, x0, sx, y, z, t, e=1.0):
    """Hoja de calendario (aparece en t) y sus siete números enterrados. z = centro del número."""
    m = {"t": t, "mudo": True}
    hoja = [cubo((x0 - sx, y, z - 0.1 * e), (3.6 * e, 0.3, 4.4 * e), "blanco", "aparecer", t=t),
            cubo((x0 - sx, y + 0.02, z + 2.45 * e), (3.6 * e, 0.36, 0.9 * e), "rojo", "aparecer", **m),
            cubo((x0 - sx, y - 0.1, z - 2.8 * e), (0.3 * e, 0.3, 1.2 * e), "acero_osc", "aparecer", **m)]
    for dx in (-1.0, 1.0):
        hoja.append(cilindro((x0 - sx - dx * e, y + 0.1, z + 3.0 * e), 0.12 * e, 0.7 * e, "acero_osc", "aparecer", **m))
    p = grupo(pref + "_hoja", hoja, (x0 - sx, y, z))
    for n in range(1, 8):
        p += _numero(f"{pref}_{n}", x0, y + 0.22, sx, z - 0.2 * e, n, 1.5 * e, 2.6 * e, 0.36 * e)
    return p


def _acc_calendario(pref, tiempos):
    """tiempos = cuándo sale cada número (el último se queda)."""
    a = []
    for k, t in enumerate(tiempos):
        a.append({"id": f"{pref}_{k + 1}", "t": t, "dur": 0.0, "mover": (0, 0, ENTERRADO),
                  **({"sonido": "pop"} if k else {})})
        if k + 1 < len(tiempos):
            a.append({"id": f"{pref}_{k + 1}", "t": tiempos[k + 1], "dur": 0.0, "mover": (0, 0, -ENTERRADO)})
    return a


# --- El paisaje: lago, otra orilla con casitas, colinas, obra ----------------------------------
def _paisaje(x0, n_casas):
    """Lago, pueblo en la otra orilla, colinas, puente y línea eléctrica. Devuelve (piezas, ventanas por casa)."""
    ancho = 300
    p = [cubo((x0, (Y_LAGO0 + Y_LAGO1) / 2, 0.03), (ancho, Y_LAGO0 - Y_LAGO1, 0.06), "agua", "ninguna"),
         cubo((x0, Y_LAGO0 + 1.2, 0.02), (ancho, 3.0, 0.04), "arena", "ninguna"),
         cubo((x0, Y_LAGO1 - 1.2, 0.02), (ancho, 3.0, 0.04), "arena", "ninguna"),
         cubo((x0, Y_CALLE - 2.5, 0.1), (ancho, 1.2, 0.2), "acera", "ninguna")]
    p += _carretera(x0, Y_CALLE, ancho)
    for k in range(9):                                  # colinas al fondo
        p.append(esfera((x0 - 150 + 37 * k + rnd.uniform(-8, 8), rnd.uniform(-185, -150), -1.0),
                        (rnd.uniform(60, 95), rnd.uniform(30, 44), rnd.uniform(24, 46)),
                        "pasto_osc" if k % 2 else "pasto", "ninguna"))
    # el pueblo: casas con jardín, farolas en la calle y edificios comerciales detrás
    ventanas = []
    paso = 14.6
    for k in range(n_casas):
        x = x0 + (k - (n_casas - 1) / 2) * paso
        c, v = _casa(x, Y_CASAS, k)
        p += c
        ventanas.append(v)
        p.append(modelo("city-kit-roads/light-square", (x + paso / 2, Y_CALLE + 2.3, 0), alto=3.4, rumbo=180,
                        anim="ninguna"))
    for k, n in enumerate("aehcfbgd"):
        p.append(modelo("city-kit-commercial/building-" + n, (x0 + (k - 3.5) * 16.5, Y_CASAS - 16, 0.05),
                        largo=11.0, rumbo=0, anim="ninguna"))
    for sx, n in ((-74, "a"), (-86, "c"), (76, "b"), (90, "d")):
        p.append(modelo("city-kit-commercial/building-skyscraper-" + n, (x0 + sx, Y_CASAS - 20, 0.05), largo=6.5,
                        rumbo=0, anim="ninguna"))
    p += _carretera(x0, Y_CASAS - 8.6, ancho, 3.0)
    for k in range(18):                                 # bosque detrás del pueblo
        p.append(_arbol(x0 - 100 + 11.5 * k + rnd.uniform(-2, 2), rnd.uniform(Y_CASAS - 40, Y_CASAS - 29),
                        rnd.uniform(8, 12), pino=k % 3 != 0))
    for k in range(6):                                  # rocas en la orilla de acá
        p.append(modelo("nature-kit/rock-large" + "abc"[k % 3], (x0 + rnd.choice((-1, 1)) * rnd.uniform(34, 60),
                                                                 Y_LAGO0 - 0.3, 0),
                        largo=rnd.uniform(1.2, 2.2), rumbo=rnd.uniform(0, 360), anim="ninguna"))
    # puente de carretera entre la central y el pueblo
    p += _puente(x0 - X_PUENTE, Y_VALLA - 1.0, Y_CALLE + 1.6)
    p.append(cubo((x0 - X_PUENTE, (Y_VALLA + Y_CAMINO) / 2 - 0.4, 0.16), (3.6, Y_CAMINO - Y_VALLA + 0.6, 0.06), "asfalto",
                  "ninguna"))
    # línea de alta tensión que cruza el lago, con su subestación junto a la valla
    xl = x0 - X_LINEA
    ya, yb, h = Y_VALLA - 2.6, Y_LAGO1 - 2.2, 11.0
    p += _torre_at(xl, ya, h) + _torre_at(xl, yb, h)
    for z, dx in ((h * 0.76 - 0.5, 2.5), (h * 0.76 - 0.5, -2.5), (h * 0.92 - 0.5, 1.6), (h * 0.92 - 0.5, -1.6)):
        pts = [(xl + dx, y, zz) for y, zz in parabola(ya, z, yb, z, z - 3.4, 10)]
        p += cadena(pts, 0.045, "negro", "ninguna")
    for k in range(3):
        xt = xl - 2.2 + 2.2 * k
        p += [cubo((xt, Y_VALLA + 1.0, 0.6), (1.3, 1.0, 1.2), "acero", "ninguna"),
              cilindro((xt, Y_VALLA + 1.0, 1.5), 0.12, 0.6, "blanco", "ninguna")]
    # toma de agua y muelle
    p += [cubo((x0, Y_LAGO0 - 4.5, 0.45), (2.2, 10.5, 0.2), "madera", "ninguna"),
          cubo((x0, Y_VALLA - 2.3, 1.0), (3.4, 2.4, 2.0), "blanco", "ninguna"),
          cubo((x0, Y_VALLA - 2.3, 2.1), (3.8, 2.8, 0.25), "azul", "ninguna"),
          cilindro((x0, Y_LAGO0 - 1.0, 0.3), 0.3, 6.0, "acero_osc", "ninguna", (90, 0, 0)),
          modelo("nature-kit/canoe", (x0 + 2.0, Y_LAGO0 - 6.5, 0.05), largo=2.6, rumbo=0, anim="ninguna")]
    for y in (Y_LAGO0 - 1.0, Y_LAGO0 - 5.0, Y_LAGO0 - 9.0):
        for dx in (-1.0, 1.0):
            p.append(cilindro((x0 + dx, y, 0.1), 0.14, 1.0, "madera", "ninguna"))
    return p, ventanas


TORRES = (-15.5, 15.5)                   # sx de las dos torres de refrigeración
Y_TORRE, H_TORRE, R_TORRE = -8.5, 22.0, 6.5


def _torre_ref(x, y, h=H_TORRE, rb=R_TORRE, rw=4.5, zw=0.72, n=26):
    """Torre de refrigeración: hiperboloide hecho de rodajas (cintura estrecha, boca ensanchada)."""
    c = zw * h / math.sqrt((rb / rw) ** 2 - 1)
    p = []
    for k in range(n):
        zm = h * (k + 0.5) / n
        r = rw * math.sqrt(1 + ((zm - zw * h) / c) ** 2)
        color = "rojo" if k >= n - 2 else ("blanco" if k >= n - 4 else "concreto")
        p.append(cilindro((x, y, zm), r, h / n + 0.02, color, "ninguna"))
    r_boca = rw * math.sqrt(1 + ((h - zw * h) / c) ** 2)
    p += [cilindro((x, y, h + 0.1), r_boca + 0.15, 0.25, "blanco", "ninguna"),
          cilindro((x, y, h + 0.2), r_boca - 0.5, 0.3, "acero_osc", "ninguna"),
          cilindro((x, y, 0.35), rb + 0.4, 0.7, "hormigon", "ninguna")]
    return p


def _vapor_torre(x, y, h=H_TORRE):
    """Columna de bolas blancas: las de abajo esperan dentro de la torre y van saliendo."""
    p = []
    z = h + 11.0
    while z > h - 34:
        e = rnd.uniform(5.0, 6.8) * (1.25 if z > h + 4 else 1.0)
        p.append(esfera((x + rnd.uniform(-0.6, 0.6), y + rnd.uniform(-0.5, 0.5), z), (e, e, e * 0.85), "blanco",
                        "ninguna"))
        z -= rnd.uniform(2.6, 3.4)
    return p


def _torres(x0):
    p, v = [], []
    for sx in TORRES:
        p += _torre_ref(x0 - sx, Y_TORRE)
        v += _vapor_torre(x0 - sx, Y_TORRE)
    return p, v


def _cartel_atomo(x, y, e=1.0):
    """Cartel amarillo con el trébol de radiación."""
    p = [cubo((x, y, 1.0 * e), (0.2 * e, 0.2 * e, 2.0 * e), "acero_osc", "ninguna"),
         cubo((x, y, 2.9 * e), (2.8 * e, 0.2, 2.8 * e), "amarillo", "ninguna"),
         cilindro((x, y + 0.12, 2.9 * e), 0.3 * e, 0.1, "negro", "ninguna", (90, 0, 0))]
    for k in range(3):
        a = math.radians(90 + 120 * k)
        p.append(cubo((x + 0.78 * e * math.cos(a), y + 0.12, 2.9 * e + 0.78 * e * math.sin(a)),
                      (0.75 * e, 0.1, 0.62 * e), "negro", "ninguna", (0, -(90 + 120 * k), 0)))
    return p


def _obra(x0):
    """La obra, ordenada por zonas: casetas, acopio de materiales, aparcamiento de camiones, máquinas y depósitos."""
    def P(sx, y, z=0.0):
        return (x0 - sx, y, z)
    p = []
    # casetas de obra: contenedores en dos pilas alineadas
    for q, sx in enumerate((-26.0, -21.4)):
        for piso in range(2):
            p.append(modelo("city-kit-industrial/shipping-container-" + "abc"[(q + piso) % 3], P(sx, 5.7, 1.71 * piso),
                            largo=4.0, rumbo=0, anim="ninguna"))
    # acopio de materiales, dentro de un recuadro amarillo
    for cx, cy, lx, ly in ((-21.75, 0.25, 12.7, 0.16), (-21.75, 3.25, 12.7, 0.16), (-28.1, 1.75, 0.16, 3.16),
                           (-15.4, 1.75, 0.16, 3.16)):
        p.append(cubo(P(cx, cy, 0.07), (lx, ly, 0.04), "amarillo", "ninguna"))
    for k in range(4):
        sx = -27.0 + 1.6 * k
        p += [cubo(P(sx, 1.75, 0.12), (1.2, 1.2, 0.24), "madera", "ninguna"),
              cubo(P(sx, 1.75, 0.5), (1.0, 1.0, 0.5), "arena" if k % 2 else "concreto", "ninguna"),
              cubo(P(sx, 1.75, 0.98), (1.0, 1.0, 0.44), "concreto" if k % 2 else "arena", "ninguna")]
    for dx, dz in ((-0.34, 0.32), (0.34, 0.32), (0, 0.9)):
        p.append(cilindro(P(-19.6 + dx, 1.75, dz), 0.32, 2.6, "acero", "ninguna", (90, 0, 0)))
    for k in range(6):
        p.append(cilindro(P(-17.5 + 0.24 * k, 1.75, 0.1), 0.07, 2.7, "naranja_osc", "ninguna", (90, 0, 0)))
    # aparcamiento de camiones, con sus rayas
    p.append(cubo(P(23.75, 3.8, 0.07), (8.6, 7.0, 0.04), "asfalto", "ninguna"))
    for sx in (19.6, 22.4, 25.2, 27.9):
        p.append(cubo(P(sx, 3.8, 0.1), (0.14, 6.4, 0.02), "blanco", "ninguna"))
    for k, sx in enumerate((21.0, 23.8, 26.6)):
        p.append(modelo("car-kit/" + ("truck", "truck-flat", "truck")[k], P(sx, 3.9, 0.1), largo=3.9, rumbo=0,
                        anim="ninguna"))
    # máquinas aparcadas al fondo y una cuadrilla reunida
    for sx in (-5.4, -2.2):
        p.append(modelo("car-kit/tractor-shovel", P(sx, -11.8), largo=2.9, rumbo=180, anim="ninguna"))
    p.append(modelo("car-kit/truck", P(1.4, -11.8), largo=3.8, rumbo=180, anim="ninguna"))
    for sx, y, r in ((5.6, -10.6, 250), (7.2, -10.6, 110), (6.4, -9.3, 180)):
        p += _obrero(x0 - sx, y, rumbo=r)
    # depósitos
    for y in (-6.4, -11.0):
        p.append(modelo("city-kit-industrial/detail-tank-large", P(-26.2, y), largo=3.2, rumbo=0, anim="ninguna"))
    p.append(modelo("city-kit-industrial/water-tower", P(26.2, -9.0), alto=6.5, anim="ninguna"))
    return p


def _recinto(x0, y_delante):
    """Valla del recinto por detrás (con hueco para el puente) y por los lados, y la carretera interior."""
    xp = x0 - X_PUENTE
    p = _valla(x0 - LADO, Y_VALLA, xp - 2.4, Y_VALLA) + _valla(xp + 2.4, Y_VALLA, x0 + LADO, Y_VALLA)
    for s in (-1, 1):
        p += _valla(x0 + s * LADO, Y_VALLA, x0 + s * LADO, y_delante)
    return p


def _frente(x0, y0):
    """La entrada: valla, garita con barrera, cartel luminoso y carretera de acceso con farolas."""
    def P(sx, y, z=0.0):
        return (x0 - sx, y, z)
    p = _valla(x0 + LADO, Y_FRENTE, x0 + 9.0, Y_FRENTE) + _valla(x0 + 3.8, Y_FRENTE, x0 - LADO, Y_FRENTE)
    for s in (-1, 1):
        p += _valla(x0 + s * LADO, y0, x0 + s * LADO, Y_FRENTE, 2.0)
    p += _carretera(x0, Y_CARRETERA)
    p.append(cubo(P(-6.4, (y0 + Y_CARRETERA) / 2 - 0.9, 0.16), (4.4, Y_CARRETERA - y0 - 1.8, 0.06), "asfalto", "ninguna"))
    # garita y barrera
    p += [cubo(P(-10.2, Y_FRENTE + 0.3, 1.2), (2.0, 2.0, 2.4), "blanco", "ninguna"),
          cubo(P(-10.2, Y_FRENTE + 1.32, 1.6), (1.4, 0.06, 0.8), "vidrio", "ninguna"),
          cubo(P(-10.2, Y_FRENTE + 0.3, 2.52), (2.6, 2.6, 0.24), "azul", "ninguna"),
          cubo(P(-8.8, Y_FRENTE + 0.3, 0.65), (0.3, 0.3, 1.3), "amarillo", "ninguna")]
    for k in range(5):
        p.append(cubo(P(-8.25 + 0.9 * k, Y_FRENTE + 0.3, 1.15), (0.9, 0.16, 0.16), "rojo" if k % 2 == 0 else "blanco",
                      "ninguna"))
    # cartel de entrada
    cx = 4.8
    p += [cubo(P(cx, Y_FRENTE + 1.6, 0.3), (9.4, 0.9, 0.6), "hormigon", "ninguna"),
          cubo(P(cx, Y_FRENTE + 1.6, 1.55), (9.0, 0.4, 1.9), "azul_osc", "ninguna"),
          cubo(P(cx, Y_FRENTE + 1.6, 2.56), (9.2, 0.5, 0.14), "amarillo", "ninguna"),
          texto3d("CENTRAL NUCLEAR", P(cx, Y_FRENTE + 1.83, 1.55), 0.88, "amarillo", (90, 0, 180), 2.5,
                  anim="ninguna")]
    for sx in (-27, -14, 12, 25):
        p.append(modelo("city-kit-roads/light-square", P(sx, Y_CARRETERA - 2.5), alto=3.4, rumbo=180, anim="ninguna"))
    for k, sx in enumerate((-22.0, 4.0, 19.0)):
        p.append(modelo("car-kit/" + ("sedan", "van", "suv")[k], P(sx, Y_CARRETERA + (0.8 if k % 2 else -0.8), 0.19),
                        largo=2.5, rumbo=90 if k % 2 else -90, anim="ninguna"))
    return p


def _arboleda(x0):
    """Bosque a los lados del recinto, fuera de la valla."""
    p = []
    for k in range(22):
        s = 1 if k % 2 == 0 else -1
        p.append(_arbol(x0 + s * rnd.uniform(32, 62), rnd.uniform(-22, 7), pino=k % 4 == 0))
    for k in range(10):
        s = 1 if k % 2 == 0 else -1
        p.append(modelo("nature-kit/plant-bush" + ("", "large", "detailed")[k % 3],
                        (x0 + s * rnd.uniform(31.5, 40), rnd.uniform(-20, 6), 0), largo=rnd.uniform(1.2, 2.0),
                        rumbo=rnd.uniform(0, 360), anim="ninguna"))
    return p


def _camiones():
    """Camino de tierra por detrás de las obras, con camiones que no paran (grupo camiones)."""
    p = _carretera(150, Y_CAMINO, 700, 3.6)
    fila = []
    for k in range(18):
        x = -330 + 40 * k + rnd.uniform(-6, 6)
        fila.append(modelo("car-kit/" + ("truck", "truck-flat", "delivery", "tractor-shovel")[k % 4],
                           (x, Y_CAMINO + (0.7 if k % 2 else -0.7), 0.19), largo=3.4 if k % 4 != 3 else 2.6,
                           rumbo=90, anim="ninguna"))
    return p + grupo("camiones", fila, (0, 0, 0))


def _coches_pueblo():
    """Coches que pasan por la calle del pueblo (grupo coches_p)."""
    fila = []
    for k in range(20):
        fila.append(modelo("car-kit/" + ("sedan", "taxi", "suv", "van", "hatchback-sports")[k % 5],
                           (-300 + 34 * k + rnd.uniform(-5, 5), Y_CALLE + (0.8 if k % 2 else -0.8), 0.19), largo=2.6,
                           rumbo=90, anim="ninguna"))
    return grupo("coches_p", fila, (0, 0, 0))


def _veleros():
    fila = []
    for k in range(9):
        fila += _velero(-190 + 62 * k + rnd.uniform(-10, 10), rnd.uniform(Y_LAGO1 + 16, Y_LAGO0 - 18),
                        rnd.uniform(0.85, 1.05))
    return grupo("veleros", fila, (0, 0, 0))


def _nubes():
    p = []
    for x0 in (XA, XB):
        p += (nube((x0 - 40, -150, 58), 3.4) + nube((x0 + 18, -165, 72), 4.0) + nube((x0 + 62, -140, 50), 3.0)
              + nube((x0 - 95, -155, 46), 3.4) + nube((x0 + 115, -150, 64), 3.6) + nube((x0 - 8, -130, 96), 3.2))
    return grupo("nubes", p, (0, 0, 0))


def _andar(x0, hacia):
    """Los dos obreros que caminan en ese decorado, durante una escena."""
    return [{"id": f"and_{int(x0)}_{k}", "t": 0.02, "durf": 0.95,
             "mover": (hacia * (4.0 if k == 0 else -3.2), 0, 0), "suave": "lineal"} for k in range(2)]


def _noche(gid, x0, luna, y=-190.0):
    """Telón, suelo, lago oscuro, estrellas y luna que esperan bajo tierra."""
    yl = (Y_LAGO0 + Y_LAGO1) / 2
    p = [cubo((x0, y, 95 - OFF), (640, 1, 400), "noche", "ninguna"),
         cubo((x0, y + 250, 0.09 - OFF), (640, 500, 0.06), "noche", "ninguna"),
         cubo((x0, yl, 0.15 - OFF), (640, Y_LAGO0 - Y_LAGO1 - 1, 0.06), "lago_n", "ninguna"),
         cubo((x0 + luna[0], yl, 0.2 - OFF), (3.2, Y_LAGO0 - Y_LAGO1 - 8, 0.04), "vidrio", "ninguna"),
         esfera((x0 + luna[0], y + 1.5, luna[1] - OFF), (13, 1.2, 13), "blanco", "ninguna"),
         esfera((x0 + luna[0] - 2.2, y + 2.1, luna[1] + 1.9 - OFF), (3.0, 0.3, 3.0), "concreto", "ninguna"),
         esfera((x0 + luna[0] + 2.4, y + 2.1, luna[1] - 2.2 - OFF), (2.1, 0.3, 2.1), "concreto", "ninguna")]
    for _ in range(80):
        e = rnd.uniform(0.6, 1.3)
        p.append(cubo((x0 + rnd.uniform(-110, 110), y + 0.6, rnd.uniform(34, 150) - OFF), (e, 0.1, e),
                      rnd.choice(("blanco", "blanco", "amarillo")), "ninguna", (0, 45, 0)))
    return grupo(gid, p, (x0, 0, -OFF))


# --- Decorado A: la central -----------------------------------------------------------------
def _suelo_a():
    y_tras = YC - 2 * RP
    lado = (150 + RP) / 2
    p = [cubo((XA, (YC - 600) / 2, -22), (300, 600 + YC, 16), "blanda", "ninguna"),        # capa blanda
         cubo((XA, YC + 150, Z_FOSO - 0.5), (300, 300, 1), "suelo_c", "ninguna")]           # el foso
    for cx, cy, lx, ly in ((0, (y_tras - 600) / 2, 300, 600 + y_tras), (lado, YE, 150 - RP, 2 * RP),
                           (-lado, YE, 150 - RP, 2 * RP)):
        p += [cubo((XA + cx, cy, -PROF / 2 - 0.15), (lx, ly, PROF - 0.3), "suelo_c", "ninguna"),
              cubo((XA + cx, cy, -0.15), (lx, ly, 0.3), "pasto", "ninguna")]
    # el solar de tierra (con el hueco del pozo)
    for cx, cy, lx, ly in ((0, (y_tras - 23) / 2, 58, y_tras + 23), ((RP + 29) / 2, YE, 29 - RP, 2 * RP),
                           (-(RP + 29) / 2, YE, 29 - RP, 2 * RP)):
        p.append(cubo((XA + cx, cy, 0.025), (lx, ly, 0.05), "tierra", "ninguna"))
    # el tapón: la tierra que se saca para abrir el pozo (un pelo metido para que no se note)
    tapon = [cubo((XA, YE - 0.02, -PROF / 2 - 0.15), (2 * RP, 2 * RP - 0.04, PROF - 0.3), "suelo_c", "ninguna"),
             cubo((XA, YE - 0.02, -0.15), (2 * RP, 2 * RP - 0.04, 0.3), "pasto", "ninguna"),
             cubo((XA, YE - 0.02, 0.025), (2 * RP, 2 * RP - 0.04, 0.05), "tierra", "ninguna")]
    p += grupo("tapon", tapon, (XA, YE, 0))
    # paredes de hormigón del pozo (escondidas dentro del tapón hasta que baja)
    for sx in (-RP + 0.12, RP - 0.12):
        p.append(cubo(_a(sx, YE - 0.1, -PROF / 2 - 0.2), (0.24, 2 * RP - 0.3, PROF - 0.4), "hormigon", "ninguna"))
    p.append(cubo((XA, y_tras + 0.12, -PROF / 2 - 0.2), (2 * RP, 0.24, PROF - 0.4), "hormigon", "ninguna"))
    # vetas y piedras en el corte (fuera del pozo)
    for z, largo, sx in ((-2.6, 26, -27), (-4.4, 34, 28), (-6.6, 40, -30), (-9.0, 30, 26), (-11.6, 44, -31),
                         (-15.8, 60, -6), (-17.4, 46, 10)):
        p.append(cubo(_a(sx, YC + 0.02, z), (largo, 0.1, 0.12), "veta", "ninguna"))
    for _ in range(40):
        e = rnd.uniform(0.25, 0.6)
        sx = rnd.choice((-1, 1)) * rnd.uniform(RP + 1.0, 30)
        p.append(esfera(_a(sx, YC, rnd.uniform(-13.2, -0.9)), (e * 1.5, 0.3, e), "veta", "ninguna"))
    for _ in range(14):
        e = rnd.uniform(0.25, 0.5)
        p.append(esfera(_a(rnd.uniform(-30, 30), YC, rnd.uniform(Z_FOSO + 0.4, -PROF - 0.5)), (e * 1.5, 0.3, e),
                        "tierra", "ninguna"))
    for _ in range(12):
        e = rnd.uniform(0.8, 1.8)
        p.append(esfera(_a(rnd.uniform(-26, 26), YC + rnd.uniform(3, 16), Z_FOSO), (e * 1.4, e, e * 0.8),
                        "suelo_c", "ninguna"))
    # bultos de tierra blanda que saldrán a los lados del edificio (4A)
    for nombre, sx, e in (("bulto_i", -4.6, 1.0), ("bulto_d", 4.6, 0.6)):
        p += grupo(nombre, [esfera(_a(sx, YE + 2.2, -PROF - 1.2), (2.8 * e, 5.2, 2.0 * e), "blanda", "ninguna")],
                   _a(sx, YE + 2.2, -PROF - 1.2))
    return p


def _tapa_foso():
    """Césped que tapa el foso en los planos generales, con la entrada de la central encima."""
    p = [cubo((XA, YC + 75, -0.15), (300, 150, 0.3), "pasto", "ninguna")] + _frente(XA, YC)
    return grupo("tapa_f", p, (XA, YC, 0))


def _edificio():
    """El edificio del reactor: 8 pisos, cúpula y una "ventana" por la que se ve la olla con su piscina."""
    p = []
    for k in range(8):
        t = 0.03 + 0.024 * k
        p += [cilindro((XA, YE, PISO * (k + 0.5)), RE, PISO, "concreto", "crecer", t=t, mudo=k % 2 == 1),
              cilindro((XA, YE, PISO * (k + 1) - 0.09), RE + 0.12, 0.18, "blanco", "crecer", t=t, mudo=True)]
    t = 0.25
    m = {"t": t, "mudo": True}
    p += [cilindro((XA, YE, PROF + 0.25), RE + 0.3, 0.5, "acero", "crecer", t=t),
          esfera((XA, YE, PROF + 0.5), (2 * RE, 2 * RE, 2 * RE), "blanco", "aparecer", **m),
          cilindro((XA, YE, PROF + 0.5 + RE + 0.1), 0.4, 0.6, "acero", "aparecer", **m),
          cilindro((XA, YE, PROF - 0.75), RE + 0.14, 0.5, "rojo", "aparecer", **m)]
    # la ventana: se ve la olla alta, las barras y la piscina encima
    m = {"t": 0.3, "mudo": True}
    p += [cubo((XA, YPAN - 0.9, 7.1), (4.8, 1.8, 12.4), "acero_osc", "aparecer", t=0.3),
          cubo((XA, YPAN + 0.03, 7.1), (4.2, 0.1, 11.8), "hueco", "aparecer", **m),
          cubo((XA, YPAN + 0.1, 5.2), (2.5, 0.16, 7.0), "acero", "aparecer", **m),          # olla
          cubo((XA, YPAN + 0.18, 5.0), (1.9, 0.12, 6.0), "agua_c", "aparecer", **m),
          cubo((XA, YPAN + 0.1, 11.4), (3.6, 0.16, 2.2), "acero", "aparecer", **m),         # piscina
          cubo((XA, YPAN + 0.18, 11.4), (3.1, 0.12, 1.7), "agua_p", "aparecer", **m)]
    for dx in (-0.55, 0.0, 0.55):
        p.append(cilindro((XA + dx, YPAN + 0.34, 3.3), 0.16, 2.2, "amarillo", "aparecer", **m))
    for dx in (-0.9, 0.9):
        p.append(cilindro((XA + dx, YPAN + 0.2, 9.5), 0.13, 1.7, "acero", "aparecer", **m))
    return grupo("edif", p, (XA, YE, 0))


def _decorado_a():
    paisaje, ventanas = _paisaje(XA, 9)
    p = _suelo_a() + paisaje + _arboleda(XA) + _tapa_foso() + _recinto(XA, YC - 0.1)
    torres, vapor = _torres(XA)
    VAPOR.extend(vapor)
    p += torres
    # la obra (un solo grupo, para que tiemble entera)
    obra = _obra(XA) + _cartel_atomo(XA - 7.6, -6.5, 1.1)
    obra += _grua(XA + 12.0, YE - 2.0, 25, 14, 180)                 # la grúa grande, con el brazo sobre el pozo
    for sx, y in ((-6.7, 5.0), (6.7, 5.0), (-6.7, 0.5), (6.7, 0.5), (-6.7, -4.0), (6.7, -4.0)):
        obra.append(_cono(XA - sx, y))
    for k in range(4):
        obra.append(modelo("city-kit-roads/construction-barrier", (XA - 4.5 + 3.0 * k, -5.6, 0), largo=2.2,
                           anim="ninguna"))
    # cuadrilla mirando los planos en una mesa
    obra += [cubo(_a(-9.6, 3.0, 0.45), (1.7, 1.0, 0.9), "madera", "ninguna"),
             cubo(_a(-9.6, 3.0, 0.93), (1.3, 0.8, 0.05), "blanco", "ninguna")]
    for sx, y, r in ((-10.9, 3.0, 270), (-8.3, 3.0, 90), (-9.6, 4.2, 180)):
        obra += _obrero(XA - sx, y, rumbo=r)
    p += grupo("obra_a", obra, (XA, 0, 0))
    for k, (sx, y) in enumerate(((2.0, -14.2), (-17.5, 4.1))):
        p += grupo(f"and_{int(XA)}_{k}", _obrero(XA - sx, y, rumbo=90), (XA - sx, y, 0))
    # postes de luz (caen en la prueba final)
    p += _poste("poste_a0", *_a(-8.8, 6.9, 0)[:2], h=8.5) + _poste("poste_a1", *_a(11.0, 6.9, 0)[:2], h=8.5)
    # el árbol que se balancea con el edificio
    p += grupo("arbol_q", [modelo("nature-kit/tree-tall", _a(8.4, 2.6, 0), alto=9.5, rumbo=40, anim="ninguna")],
               _a(8.4, 2.6, 0))
    # el cronómetro del gancho
    c = (XA, YE, 4.3)
    crono = [cilindro((XA, YE - 0.2, c[2]), 3.3, 0.5, "rojo", "ninguna", (90, 0, 0)),
             cilindro(c, 2.85, 0.6, "blanco", "ninguna", (90, 0, 0)),
             cubo((XA, YE - 0.2, c[2] + 3.6), (0.9, 0.5, 0.9), "rojo", "ninguna"),
             cubo((XA + 1.6, YE - 0.2, 0.6), (0.5, 0.5, 1.6), "acero_osc", "ninguna", (0, 20, 0)),
             cubo((XA - 1.6, YE - 0.2, 0.6), (0.5, 0.5, 1.6), "acero_osc", "ninguna", (0, -20, 0))]
    for k in range(12):
        ang = math.radians(30 * k)
        crono.append(cubo((XA + 2.35 * math.sin(ang), YE + 0.32, c[2] + 2.35 * math.cos(ang)),
                          (0.2, 0.08, 0.55 if k % 3 == 0 else 0.3), "negro", "ninguna", (0, 30 * k, 0)))
    p += grupo("crono", crono, c)
    p += grupo("aguja", [cubo((XA, YE + 0.4, c[2] + 1.0), (0.24, 0.12, 2.3), "rojo", "ninguna"),
                         cilindro((XA, YE + 0.4, c[2]), 0.3, 0.2, "negro", "ninguna", (90, 0, 0))],
               (XA, YE + 0.4, c[2]))
    # cables de la grúa, la losa (bajo tierra) y la noche
    z_cable = ALTO_E + 35.0
    p += grupo("cable_e", [cilindro((XA, YE, z_cable - 200), 0.07, 70, "negro", "ninguna"),
                           cubo((XA, YE, ALTO_E + 0.25 - 200), (0.7, 0.7, 0.6), "amarillo", "ninguna")],
               (XA, YE, -200))
    zl = -PROF - 200
    losa = [cilindro((XA, YE, zl + LOSA / 2), RP - 0.5, LOSA, "hormigon", "ninguna"),
            cilindro((XA, YE, zl + LOSA - 0.06), RP - 0.42, 0.12, "blanco", "ninguna")]
    p += grupo("losa", losa, (XA, YE, zl))
    p += grupo("cable_l", [cilindro((XA, YE, zl + LOSA + 35.6), 0.07, 70, "negro", "ninguna"),
                           cubo((XA, YE, zl + LOSA + 0.4), (0.8, 0.8, 0.7), "amarillo", "ninguna")]
               + [segmento((XA, YE, zl + LOSA + 0.7), (XA + dx, YE + 0.6, zl + LOSA), 0.05, "negro", "ninguna")
                  for dx in (-3.6, 3.6)], (XA, YE, zl))
    p += _noche("noche", XA, (-34.0, 86.0))
    return p, ventanas


# --- Decorado B: la olla ----------------------------------------------------------------------
def _olla():
    ext = HW + WT
    p = [cubo(_b(0, 0.1, 0.4), (17, 9.5, 0.2), "hormigon", "ninguna"),                      # solera
         cubo(_b(0, 0.7, -0.2), (2 * ext + 1.6, 3.4, 1.0), "concreto", "ninguna"),          # pedestal
         cubo(_b(0, 1.5, -0.35), (2 * ext, 2.5, 0.6), "acero", "ninguna"),                  # fondo (sobresale)
         cubo(_b(0, (Z0 + TOPE1) / 2, -0.8), (2 * ext, 1.6, TOPE1 - Z0), "acero", "ninguna"),
         cubo(_b(0, (Z0 + TOPE1) / 2, 0.01), (2 * HW, 0.1, TOPE1 - Z0), "hueco", "ninguna")]
    for s in (-1, 1):                                                                       # asas
        p.append(cubo(_b(s * (ext + 0.4), 6.3, -0.6), (0.9, 0.8, 0.5), "negro", "ninguna"))
    p += grupo("agua", [cubo(_b(0, (Z0 + NIVEL1) / 2, 0.08), (2 * HW, 0.1, NIVEL1 - Z0), "agua_c", "ninguna")],
               _b(0, Z0))
    # tapa, tubo de vapor y turbina (suben juntas cuando la olla se estira)
    tx, tz = TURB
    tapa = [cubo(_b(0, TOPE1 + 0.3, -0.8), (2 * ext + 0.9, 1.9, 0.6), "acero_osc", "ninguna"),
            segmento(_b(2.0, TOPE1 + 0.5, -0.7), _b(tx - 0.6, tz - 0.9, -0.7), 0.3, "acero_osc", "ninguna"),
            cilindro(_b(tx, tz, -0.6), 1.4, 0.9, "azul_osc", "ninguna", (90, 0, 0)),
            cilindro(_b(tx, tz, -0.65), 1.6, 0.7, "acero", "ninguna", (90, 0, 0)),
            cubo(_b(tx, (tz - 1.4 - 8) / 2, -0.9), (0.5, 0.5, tz - 1.4 + 8), "acero_osc", "ninguna")]
    p += grupo("tapa", tapa, _b(0, TOPE1))
    rueda = [cilindro(_b(tx, tz, -0.05), 0.3, 0.3, "negro", "ninguna", (90, 0, 0))]
    for k in range(6):
        ang = math.radians(60 * k)
        rueda.append(cubo((XB - tx + 0.68 * math.sin(ang), -0.08, tz + 0.68 * math.cos(ang)), (0.36, 0.14, 1.1),
                          "blanco", "ninguna", (0, 60 * k, 0)))
    p += grupo("rueda", rueda, _b(tx, tz, -0.08))
    # vapor que va de la tapa a la turbina (tres bolitas en bucle)
    for k in range(3):
        gid = f"vap_{k}"
        p += grupo(gid, [esfera(_b(1.4, TOPE1 + 0.9, 0.4), 0.7, "blanco", "ninguna")], _b(1.4, TOPE1 + 0.9, 0.4))
        OCULTOS.append(gid)
    # la bomba, con sus tubos, el rotor y las flechas que giran
    bx, bz = BOMBA
    bomba = [cubo(_b(bx, 0.75, -0.2), (2.8, 1.8, 1.1), "hormigon", "ninguna"),
             cilindro(_b(bx, bz, -0.3), 1.3, 1.3, "naranja", "ninguna", (90, 0, 0)),
             cilindro(_b(bx, bz, 0.3), 0.9, 0.16, "acero_osc", "ninguna", (90, 0, 0))]
    for z in (bz - 0.6, bz + 0.6):
        bomba.append(cilindro(_b((bx - ext) / 2 + 0.55, z, -0.6), 0.24, -bx - ext - 1.1, "acero_osc", "ninguna",
                              (0, 90, 0)))
    p += grupo("bomba", bomba, _b(bx, 0.2))
    rotor = [cubo(_b(bx, bz, 0.45), (1.6, 0.12, 0.34), "blanco", "ninguna", (0, g, 0)) for g in (0, 90)]
    p += grupo("rotor", rotor, _b(bx, bz, 0.45))
    anillo = []
    for k in range(4):
        fi = 45 + 90 * k
        c, s = math.cos(math.radians(fi)), math.sin(math.radians(fi))
        px, pz = XB - bx + 1.95 * c, bz + 1.95 * s
        tx_, tz_ = -s, c                                                   # tangente (sentido del giro)
        anillo += [cubo((px - 0.35 * tx_, 0.6, pz - 0.35 * tz_), (0.34, 0.2, 0.9), "azul", "ninguna", (0, -fi, 0)),
                   cono((px + 0.4 * tx_, 0.6, pz + 0.4 * tz_), 0.46, 0.75, "azul", "ninguna", (0, -fi, 0))]
    p += grupo("anillo", anillo, _b(bx, bz, 0.6))
    # flechas del agua que sube sola (1B) y de la piscina (2B): escondidas hasta que hacen falta
    for k in range(2):
        p += _flecha(f"sube_{k}", _b(0.0, 5.9, 0.9), 1, "rojo", 1.25)
        p += _flecha(f"baja_i{k}", _b(-HW + 0.62, 12.0, 0.9), -1, "azul", 1.0)
        p += _flecha(f"baja_d{k}", _b(HW - 0.62, 12.0, 0.9), -1, "azul", 1.0)
        p += _flecha(f"pis_s{k}", _b(-1.5, 13.3, 1.0), 1, "blanco", 1.0)
        p += _flecha(f"pis_b{k}", _b(1.5, Z_PISC + 0.6, 1.0), -1, "azul", 1.0)
        OCULTOS.extend([f"sube_{k}", f"baja_i{k}", f"baja_d{k}", f"pis_s{k}", f"pis_b{k}"])
    return p


def _decorado_b():
    paisaje, _ = _paisaje(XB, 7)
    p = [cubo((XB + 300, 0, -0.5), (900, 1200, 1), "pasto", "ninguna"),          # el resto del mundo
         cubo((XA - 350, 0, -0.5), (400, 1200, 1), "pasto", "ninguna"),
         cubo((XB, -7.5, 0.025), (58, 31, 0.05), "tierra", "ninguna")]
    torres, vapor = _torres(XB)
    VAPOR.extend(vapor)
    p += paisaje + _arboleda(XB) + torres + _obra(XB) + _recinto(XB, Y_FRENTE) + _olla()
    p += _grua(XB - 26.0, -3.6, 22, 9, 150)
    for k, (sx, y) in enumerate(((12.5, 1.6), (-12.4, -0.6))):
        p += grupo(f"and_{int(XB)}_{k}", _obrero(XB - sx, y, rumbo=90), (XB - sx, y, 0))
    # primer plano limpio: dos cuadrillas mirando, una fila de conos y vallas a los lados
    for sx, y, r in ((-7.6, 6.9, 200), (-6.5, 7.3, 180), (-5.4, 6.9, 160), (6.2, 7.0, 200), (7.4, 7.0, 160)):
        p += _obrero(XB - sx, y, rumbo=r)
    for k in range(7):
        p.append(_cono(XB - 7.5 + 2.5 * k, 5.6))
    for k in range(3):
        p += [modelo("city-kit-roads/construction-barrier", _b(-11.0 - 2.3 * k, 0, 1.5), largo=2.1, anim="ninguna"),
              modelo("city-kit-roads/construction-barrier", _b(11.0 + 2.3 * k, 0, 1.5), largo=2.1, anim="ninguna")]
    return p


_A, VENTANAS = _decorado_a()
ESCENARIO = _A + _decorado_b() + _camiones() + _coches_pueblo() + _veleros() + _nubes()
ESCENARIO += grupo("vapor_t", VAPOR, (0, 0, 0))


# --- Escena 0: gancho ---------------------------------------------------------------------------
def _luces_casas(pref, t0, t1):
    """Las ventanas se encienden casa a casa (un grupo por casa)."""
    p, n = [], len(VENTANAS)
    for k, vs in enumerate(VENTANAS):
        t = t0 + (t1 - t0) * k / (n - 1)
        luz = [cubo(c, (w + 0.25, 0.12, h + 0.25), "amarillo", "aparecer", t=t, mudo=q > 0, brillo=3.0)
               for q, (c, w, h) in enumerate(vs)]
        p += grupo(f"{pref}{k}", luz, vs[0][0])
    return p


def _acc_gancho():
    a = [{"id": "nubes", "t": 0.0, "hasta_fin": True, "velocidad": (-0.9, 0, 0)},
         {"id": "camiones", "t": 0.0, "hasta_fin": True, "velocidad": (2.4, 0, 0)},
         {"id": "veleros", "t": 0.0, "hasta_fin": True, "velocidad": (-0.8, 0, 0)},
         {"id": "coches_p", "t": 0.0, "hasta_fin": True, "velocidad": (1.6, 0, 0)},
         {"id": "vapor_t", "t": 0.0, "hasta_fin": True, "velocidad": (0, 0, 0.42)},
         {"id": "aguja", "t": 0.0, "durf": 0.99, "girar": (0, -360, 0), "suave": "lineal"}]
    a += [{"id": g, "t": 0.0, "dur": 0.0, "quitar": True} for g in OCULTOS]
    return a


# --- Escena 1A: la olla y la bomba ------------------------------------------------------------------
def _barras(color, t, radio=0.26, gid="barras", paso=0.0, anim="aparecer", **e):
    p = []
    for k, sx in enumerate(BARRAS):
        p.append(cilindro(_b(sx, Z0 + 1.6, 0.45), radio, 3.2, color, anim, t=t + paso * k, **e))
        p.append(cilindro(_b(sx, Z0 + 3.26, 0.45), radio + 0.07, 0.14, "acero_osc" if color == "amarillo" else color,
                          anim, t=t + paso * k, mudo=True))
    return grupo(gid, p, _b(0, Z0))


def _olla_baja():
    p = _barras("amarillo", 0.04, paso=0.035, anim="caer", altura_caida=8.5)
    bx, bz = BOMBA
    chispas = equis(_b(bx, bz, 1.2), 3.4, t=0.62, mudo=True)
    for k, (dx, dz) in enumerate(((-1.7, 1.9), (1.5, 2.1), (-2.0, -0.6), (1.9, -0.9))):
        pts = [_b(bx + dx + 0.42 * q * (1 if dx > 0 else -1), bz + dz + (0.5 if q % 2 else -0.1) + 0.12 * q, 1.3)
               for q in range(4)]
        chispas += cadena(pts, 0.13, "amarillo", "aparecer", t=0.59 + 0.03 * k, mudo=k % 2 == 1)
    p += grupo("chispas", chispas, _b(bx, bz, 0.9))
    humo = []
    for q in range(5):
        e = rnd.uniform(0.8, 1.3)
        humo.append(esfera(_b(bx + rnd.uniform(-0.5, 0.5), bz + 1.4 + 0.8 * q, 0.2), e,
                           "humo" if q % 2 else "acero_osc", "aparecer", t=0.66 + 0.035 * q, mudo=True))
    p += grupo("humo_b", humo, _b(bx, bz + 1.4, 0.2))
    p += _barras("rojo", 0.78, 0.33, "rojas", mudo=True)
    return p


def _acc_olla_baja():
    a = [{"id": "rueda", "t": 0.0, "durf": 0.99, "girar": (0, -360 * 5, 0), "suave": "lineal"},
         {"id": "rotor", "t": 0.0, "durf": 0.6, "girar": (0, -360 * 4, 0), "suave": "frena"},
         {"id": "anillo", "t": 0.0, "durf": 0.6, "girar": (0, -360 * 2.5, 0), "suave": "frena"},
         {"id": "anillo", "t": 0.66, "durf": 0.05, "quitar": True},
         {"id": "humo_b", "t": 0.67, "durf": 0.32, "mover": (0, 0, 2.2)}]
    for q in range(8):                                  # la bomba se sacude al romperse
        s = 1 if q % 2 == 0 else -1
        a.append({"id": "bomba", "t": 0.585 + 0.03 * q, "durf": 0.027, "mover": (0.2 * s, 0, 0),
                  "girar": (0, 4 * s, 0), "suave": "lineal", **({"sonido": "crash"} if q == 0 else {})})
    for k in range(3):
        a += _viajes(f"vap_{k}", 0.1 + 0.07 * k, 0.94 + 0.02 * k, 4, (-(TURB[0] - 2.2), 0, TURB[1] - TOPE1 - 1.9))
    return a


# --- Escena 1B: la olla alta ----------------------------------------------------------------------------
def _olla_alta():
    ext = HW + WT
    t = 0.05
    z = TOPE1 + EXT / 2
    p = [cubo(_b(0, z, -0.8), (2 * ext, 1.6, EXT), "acero", "crecer", t=t),
         cubo(_b(0, z, 0.01), (2 * HW, 0.1, EXT), "hueco", "crecer", t=t, mudo=True)]
    p += grupo("agua", [cubo(_b(0, (NIVEL1 + NIVEL2) / 2, 0.08), (2 * HW, 0.1, NIVEL2 - NIVEL1), "agua_c", "crecer",
                             t=t, mudo=True)], _b(0, Z0))
    return p


def _acc_olla_alta():
    sube = (0, 0, EXT)
    a = [{"id": g, "t": 0.0, "dur": 0.0, "quitar": True} for g in ("chispas", "humo_b", "rotor")]
    a += [{"id": "bomba", "t": 0.0, "durf": 0.05, "quitar": True, "sonido": "pop"},
          {"id": "tapa", "t": 0.05, "dur": 0.7, "mover": sube, "suave": "atras"},
          {"id": "rueda", "t": 0.05, "dur": 0.7, "mover": sube, "suave": "atras"},
          {"id": "rueda", "t": 0.3, "durf": 0.69, "girar": (0, -360 * 3, 0), "suave": "lineal"},
          {"id": "rojas", "t": 0.72, "durf": 0.06, "quitar": True, "sonido": "pop"}]
    a += [{"id": f"vap_{k}", "t": 0.02, "dur": 0.0, "mover": sube} for k in range(3)]
    for k in range(3):
        a += _viajes(f"vap_{k}", 0.34 + 0.05 * k, 0.9 + 0.03 * k, 2, (-(TURB[0] - 2.2), 0, TURB[1] - TOPE1 - 1.9))
    for k in range(2):
        d = 0.14 * k
        a += _viajes(f"sube_{k}", 0.3 + d, 0.86 + d, 2, (0, 0, 5.6))
        a += _viajes(f"baja_i{k}", 0.34 + d, 0.86 + d, 2, (0, 0, -5.6))
        a += _viajes(f"baja_d{k}", 0.34 + d, 0.86 + d, 2, (0, 0, -5.6))
    return a


# --- Escena 2A: apagado, la plancha y el apagón ----------------------------------------------------------
def _letra(sx, z, letra, e, color, t):
    """O y F hechas con cubos (para el cartel OFF del interruptor)."""
    m = {"t": t, "mudo": True}
    g = 0.2
    if letra == "O":
        partes = ((0, 0.5, 0.7, g), (0, -0.5, 0.7, g), (-0.25, 0, g, 1.0), (0.25, 0, g, 1.0))
    else:
        partes = ((-0.25, 0, g, 1.2), (0.05, 0.5, 0.6, g), (0, 0.05, 0.5, g))
    return [cubo(_b(sx + dx * e, z + dz * e, 0.62), (w * e, 0.12, h * e), color, "aparecer", **m)
            for dx, dz, w, h in partes]


def _apagado():
    ix, iz = INTERR
    m = {"t": 0.0, "mudo": True}
    inter = [cubo(_b(ix, iz, 0.3), (3.4, 0.4, 5.8), "concreto", "aparecer", t=0.0),
             cubo(_b(ix, iz, 0.36), (3.0, 0.4, 5.4), "blanco", "aparecer", **m),
             cubo(_b(ix, 0.5, 0.2), (0.5, 0.4, 1.0), "acero_osc", "aparecer", **m),
             cilindro(_b(ix, iz + 1.1, 0.6), 0.46, 0.3, "acero_osc", "aparecer", (90, 0, 0), **m)]
    p = grupo("interr", inter, _b(ix, iz, 0.3))
    p += grupo("palanca", [cubo(_b(ix, iz + 1.75, 0.72), (0.42, 0.3, 1.3), "rojo", "aparecer", **m),
                           esfera(_b(ix, iz + 2.4, 0.72), 0.6, "negro", "aparecer", **m)], _b(ix, iz + 1.1, 0.72))
    off = []
    for k, letra in enumerate("OFF"):
        off += _letra(ix - 0.95 + 0.95 * k, iz - 1.7, letra, 1.15, "rojo", 0.13)
    p += grupo("off", off, _b(ix, iz - 1.7, 0.62))
    p += _barras("naranja", 0.13, 0.33, "tibias", mudo=True)
    # la plancha, sobre una mesita, echando humo
    px, py = PLANCHA
    m = {"t": 0.2, "mudo": True}
    k = 1.45
    pl = [cubo((XB - px, py, 0.55), (0.4, 0.4, 1.1), "acero_osc", "aparecer", **m),
          cubo((XB - px, py, 1.15), (3.2 * k, 1.7 * k, 0.16), "madera", "aparecer", **m),
          cubo((XB - px, py, 1.23 + 0.14 * k), (2.5 * k, 1.2 * k, 0.26 * k), "naranja", "aparecer", t=0.2),
          cubo((XB - px + 0.1 * k, py, 1.23 + 0.62 * k), (2.1 * k, 1.05 * k, 0.7 * k), "turquesa", "aparecer", **m),
          cono((XB - px - 1.3 * k, py, 1.23 + 0.49 * k), 0.62 * k, 1.0 * k, "turquesa", "aparecer", (0, -90, 0), **m),
          cubo((XB - px + 0.2 * k, py, 1.23 + 1.52 * k), (1.7 * k, 0.34 * k, 0.3 * k), "negro", "aparecer", **m),
          cubo((XB - px + 0.9 * k, py, 1.23 + 1.22 * k), (0.28 * k, 0.34 * k, 0.5 * k), "negro", "aparecer", **m),
          cubo((XB - px - 0.5 * k, py, 1.23 + 1.22 * k), (0.28 * k, 0.34 * k, 0.5 * k), "negro", "aparecer", **m)]
    p += grupo("plancha", pl, (XB - px, py, 0))
    humo = []
    for q in range(5):
        e = rnd.uniform(0.6, 1.0)
        humo.append(esfera((XB - px + rnd.uniform(-0.9, 0.9), py + 0.1, 4.2 + 0.8 * q), e * 1.3, "blanco", "aparecer",
                           t=0.24 + 0.035 * q, mudo=True))
    p += grupo("humo_p", humo, (XB - px, py, 3.3))
    # el poste de luz (ya en escena desde el principio de 2A) y las burbujas
    burb = []
    for q in range(12):
        e = rnd.uniform(0.34, 0.6)
        burb.append(esfera(_b(rnd.uniform(-HW + 0.5, HW - 0.5), rnd.uniform(5.6, 8.2), 0.5), e, "blanco", "aparecer",
                           t=0.74 + 0.016 * q, mudo=q % 3 != 0))
    p += grupo("burb", burb, _b(0, 6.5, 0.5))
    vap = []
    for q in range(6):
        e = rnd.uniform(0.9, 1.5)
        vap.append(esfera(_b(rnd.uniform(-2.2, 2.2), TOPE1 + EXT + 1.3 + 0.5 * q, 0.2), e, "blanco", "aparecer",
                          t=0.8 + 0.025 * q, mudo=True))
    p += grupo("vapor2", vap, _b(0, TOPE1 + EXT + 1.3, 0.2))
    return p


def _acc_apagado():
    a = [{"id": "palanca", "t": 0.075, "durf": 0.05, "girar": (0, 180, 0), "suave": "rebote", "sonido": "golpe"},
         {"id": "humo_p", "t": 0.26, "durf": 0.7, "mover": (0, 0, 1.6)},
         {"id": "poste_b", "t": 0.55, "durf": 0.11, "girar": (0, 84, 0), "suave": "acelera", "sonido": "crash",
          "sonido_en": 0.9},
         {"id": "poste_b_luz", "t": 0.55, "dur": 0.0, "quitar": True},
         {"id": "agua", "t": 0.74, "durf": 0.24, "mover": (0, 0, -BAJA), "suave": "suave", "sonido": "subida"},
         {"id": "burb", "t": 0.76, "durf": 0.22, "mover": (0, 0, 1.5)},
         {"id": "vapor2", "t": 0.82, "durf": 0.17, "mover": (0, 0, 2.2)}]
    return a


# --- Escena 2B: las piscinas ---------------------------------------------------------------------------------
def _piscina():
    zp = Z_PISC
    t = 0.04
    m = {"t": t, "mudo": True}
    z_tapa = TOPE1 + EXT + 0.6
    p = [cubo(_b(0, zp + 1.4, -0.7), (7.4, 1.9, 2.8), "acero_osc", "caer", t=t, altura_caida=7),
         cubo(_b(0, zp + 1.45, 0.3), (6.8, 0.12, 2.3), "agua_p", "caer", altura_caida=7, **m)]
    for sx in (-1.5, 1.5):                               # subida de vapor y bajada de agua
        p.append(cilindro(_b(sx, (z_tapa + zp) / 2, -0.3), 0.34, zp - z_tapa, "acero_osc", "crecer", **m))
    pts = [_b(sx, z, 0.5) for sx, z in ((-1.5, zp + 0.3), (-1.5, zp + 2.0), (-0.9, zp + 0.9), (-0.3, zp + 2.0),
                                        (0.3, zp + 0.9), (0.9, zp + 2.0), (1.5, zp + 0.9), (1.5, zp + 0.3))]
    p += cadena(pts, 0.14, "blanco", "aparecer", t=0.14, mudo=True)
    p = grupo("pisc", p, _b(0, zp))
    cx, cz = CAL_B
    p += _calendario("calb", XB, cx, 2.6, cz, 0.3)
    return p


def _acc_piscina():
    a = [{"id": g, "t": 0.0, "dur": 0.0, "quitar": True} for g in ("plancha", "humo_p", "burb", "vapor2")]
    a += [{"id": "agua", "t": 0.4, "durf": 0.4, "mover": (0, 0, BAJA), "suave": "suave"},
          {"id": "tibias", "t": 0.86, "durf": 0.06, "quitar": True}]
    for k in range(2):
        d = 0.11 * k
        a += _viajes(f"pis_s{k}", 0.2 + d, 0.76 + d, 3, (0, 0, Z_PISC + 0.5 - 13.3), pop=0.022)
        a += _viajes(f"pis_b{k}", 0.24 + d, 0.76 + d, 3, (0, 0, 13.4 - Z_PISC - 0.6), pop=0.022)
    a += _acc_calendario("calb", [0.3 + 0.092 * k for k in range(7)])
    return a


# --- Escena 3A: el edificio en la superficie y el terremoto -----------------------------------------------------
def _grietas(pref, t, lugares):
    p = []
    for q, (sx, y, largo) in enumerate(lugares):
        pts, d = [], -largo / 2
        while d < largo / 2:
            pts.append(_a(sx + d, y + rnd.uniform(-0.5, 0.5), 0.09))
            d += rnd.uniform(0.7, 1.2)
        p += cadena(pts, 0.09, "negro", "aparecer", t=t + 0.03 * q, mudo=True)
    return grupo(pref, p, (XA, 0, 0))


def _acc_terremoto():
    a = [{"id": g, "t": 0.0, "dur": 0.0, "mover": (0, 0, -80)} for g in ("crono", "aguja")]
    a += _temblor("obra_a", 0.5, 0.97, 0.3, 14, "golpe")
    a += _vaiven("edif", 0.5, 0.975, (3.5, -5, 6, -7, 7, -6.5, 5), sonido="crash")
    a += _vaiven("arbol_q", 0.5, 0.975, (6, -9, 11, -12, 12, -11, 8))
    return a


# --- Escena 3B: el pozo -------------------------------------------------------------------------------------------
def _regla():
    """Regla amarilla junto al pozo: mide los 35 m."""
    sx = -RP - 1.5
    m = {"t": 0.3, "mudo": True}
    p = [cubo(_a(sx, YC + 0.1, -PROF / 2), (0.3, 0.14, PROF), "amarillo", "aparecer", t=0.3)]
    for k in range(8):
        p.append(cubo(_a(sx, YC + 0.1, -PROF * k / 7), (1.1 if k in (0, 7) else 0.7, 0.16, 0.2), "amarillo",
                      "aparecer", **m))
    return grupo("regla", p, _a(sx, YC, -PROF / 2))


def _acc_pozo():
    a = [{"id": "tapa_f", "t": 0.0, "dur": 0.0, "mover": (0, 0, -100)},
         {"id": "cable_e", "t": 0.0, "dur": 0.0, "mover": (0, 0, 200)},
         {"id": "grietas3", "t": 0.0, "dur": 0.0, "quitar": True},
         {"id": "tapon", "t": 0.08, "durf": 0.32, "mover": (0, 0, -PROF - 0.3), "suave": "suave", "sonido": "subida"}]
    for g in ("edif", "cable_e"):
        a += [{"id": g, "t": 0.02, "durf": 0.16, "mover": (0, 0, 2.2)},
              {"id": g, "t": 0.4, "durf": 0.3, "mover": (0, 0, -PROF - 2.2), "suave": "suave",
               **({"sonido": "golpe", "sonido_en": 1.0} if g == "edif" else {})}]
    a.append({"id": "cable_e", "t": 0.72, "durf": 0.1, "mover": (0, 0, 60), "suave": "acelera"})
    a += _temblor("obra_a", 0.78, 0.97, 0.26, 6, "golpe")
    a += _vaiven("arbol_q", 0.78, 0.97, (7, -9, 8, -5))
    return a


# --- Escena 4A: el suelo cede ----------------------------------------------------------------------------------------
HUNDE, LADEA = 0.9, 5.0


def _peso():
    """Flecha roja grande que empuja el edificio hacia abajo."""
    c = _a(0, YE, 8.2)
    return grupo("peso", [cubo(_a(0, YE, 9.2), (1.5, 1.2, 3.0), "rojo", "aparecer", t=0.3),
                          cono(_a(0, YE, 6.6), 1.9, 2.4, "rojo", "aparecer", (180, 0, 0), t=0.3, mudo=True)], c)


def _acc_cede():
    a = [{"id": "edif", "t": 0.52, "durf": 0.16, "mover": (0, 0, -HUNDE), "girar": (0, LADEA, 0), "suave": "acelera",
          "sonido": "crash", "sonido_en": 0.7},
         {"id": "peso", "t": 0.52, "durf": 0.16, "mover": (0.5, 0, -HUNDE), "girar": (0, LADEA, 0), "suave": "acelera"},
         {"id": "bulto_i", "t": 0.54, "durf": 0.16, "mover": (0, 0, 1.5), "suave": "frena"},
         {"id": "bulto_d", "t": 0.54, "durf": 0.16, "mover": (0, 0, 0.9), "suave": "frena"}]
    for q, (t, d) in enumerate(((0.72, 0.5), (0.8, -0.4), (0.88, 0.5))):       # sigue cediendo un poco
        a.append({"id": "edif", "t": t, "durf": 0.07, "girar": (0, d, 0)})
        a.append({"id": "peso", "t": t, "durf": 0.07, "girar": (0, d, 0)})
    return a


# --- Escena 4B: la losa ------------------------------------------------------------------------------------------------
Z_ESPERA = 30.0                  # altura a la que esperan el edificio y la losa, colgados de la grúa


def _reparto():
    """Flechitas amarillas bajo la losa, dibujadas en el corte: el peso se reparte."""
    p = []
    for k, sx in enumerate((-4.2, -2.1, 0.0, 2.1, 4.2)):
        p += _flecha(f"rep_{k}", _a(sx, YC + 0.2, -PROF - 1.5), -1, "amarillo", 1.35, "aparecer",
                     t=0.7 + 0.025 * k, mudo=k % 2 == 1)
    return p


def _acc_losa():
    a = [{"id": "peso", "t": 0.0, "dur": 0.0, "quitar": True},
         {"id": "bulto_i", "t": 0.0, "dur": 0.0, "mover": (0, 0, -1.5)},
         {"id": "bulto_d", "t": 0.0, "dur": 0.0, "mover": (0, 0, -0.9)},
         # el edificio espera arriba, derecho, colgado de la grúa
         {"id": "edif", "t": 0.0, "dur": 0.0, "mover": (0, 0, HUNDE + LOSA + Z_ESPERA), "girar": (0, -LADEA - 0.6, 0)},
         {"id": "cable_e", "t": 0.0, "dur": 0.0, "mover": (0, 0, LOSA + Z_ESPERA - 60)}]
    for g in ("losa", "cable_l"):
        a += [{"id": g, "t": 0.0, "dur": 0.0, "mover": (0, 0, 200 + Z_ESPERA)},
              {"id": g, "t": 0.03, "durf": 0.27, "mover": (0, 0, -Z_ESPERA), "suave": "suave",
               **({"sonido": "golpe", "sonido_en": 1.0} if g == "losa" else {})}]
    a.append({"id": "cable_l", "t": 0.33, "durf": 0.1, "mover": (0, 0, 60), "suave": "acelera"})
    for g in ("edif", "cable_e"):
        a.append({"id": g, "t": 0.42, "durf": 0.24, "mover": (0, 0, -Z_ESPERA), "suave": "suave",
                  **({"sonido": "golpe", "sonido_en": 1.0} if g == "edif" else {})})
    a.append({"id": "cable_e", "t": 0.7, "durf": 0.1, "mover": (0, 0, 60), "suave": "acelera"})
    for k in range(5):                                   # las flechitas empujan un poco hacia abajo
        for q in range(2):
            a.append({"id": f"rep_{k}", "t": 0.82 + 0.08 * q, "durf": 0.035, "mover": (0, 0, -0.35)})
            a.append({"id": f"rep_{k}", "t": 0.858 + 0.08 * q, "durf": 0.035, "mover": (0, 0, 0.35)})
    return a


# --- Escena 5: prueba final ---------------------------------------------------------------------------------------------
Z_BASE = -PROF + LOSA            # donde queda apoyado el edificio


def _prueba():
    cx, cz = CAL_A
    p = _calendario("cala", XA, cx, 3.4, cz, 0.02, e=1.25)
    p += _grietas("grietas5", 0.08, ((-13, 6.6, 8), (13.5, 6.9, 9), (-17, 0.5, 7), (17, -1, 8)))
    return p


def _flechas_ventana():
    """Flechitas que dan vueltas entre la olla y la piscina, en la ventana del edificio enterrado."""
    p = []
    for k in range(2):
        p += _flecha(f"ven_s{k}", (XA + 0.9, YPAN + 0.5, Z_BASE + 8.9), 1, "blanco", 0.8)
        p += _flecha(f"ven_b{k}", (XA - 0.9, YPAN + 0.5, Z_BASE + 10.1), -1, "azul", 0.8)
        OCULTOS.extend([f"ven_s{k}", f"ven_b{k}"])
    return p


ESCENARIO += _flechas_ventana() + _poste("poste_b", XB - POSTE_B[0], POSTE_B[1], h=11.0)


def _acc_ventana(t0, t1, n):
    a = []
    for k in range(2):
        d = (t1 - t0) / n / 2 * k
        a += _viajes(f"ven_s{k}", t0 + d, t1 + d, n, (0, 0, 1.3))
        a += _viajes(f"ven_b{k}", t0 + d, t1 + d, n, (0, 0, -1.3))
    return a


def _acc_prueba():
    a = [{"id": g, "t": 0.0, "dur": 0.0, "quitar": True} for g in [f"rep_{k}" for k in range(5)]]
    a += _temblor("obra_a", 0.02, 0.42, 0.34, 12, "golpe")
    a += _vaiven("arbol_q", 0.02, 0.42, (8, -11, 12, -12, 10, -6))
    for g, s in (("poste_a0", 1), ("poste_a1", -1)):
        a += [{"id": g, "t": 0.2 + 0.05 * (s < 0), "durf": 0.1, "girar": (0, 84 * s, 0), "suave": "acelera",
               "sonido": "crash", "sonido_en": 0.9},
              {"id": g + "_luz", "t": 0.2 + 0.05 * (s < 0), "dur": 0.0, "quitar": True}]
    n = len(VENTANAS)
    for k in range(n):                                   # se apagan las casas... y vuelven a encenderse
        a.append({"id": f"luz{k}", "t": 0.27 + 0.004 * k, "dur": 0.0, "quitar": True})
        a.append({"id": f"luz{k}", "t": 0.8 + 0.018 * k, "durf": 0.03, "escala": 1000.0, "suave": "atras",
                  **({"sonido": "pop"} if k % 3 == 0 else {})})
    a += _acc_ventana(0.02, 0.96, 4)
    a += _acc_calendario("cala", [0.02] + [0.4 + 0.065 * k for k in range(6)])
    return a


# --- Escena 6: cierre, de noche ---------------------------------------------------------------------------------------------
def _central():
    """La central terminada: sala de turbinas, oficinas, aparcamiento y todo iluminado."""
    p = []
    m = {"mudo": True}
    # sala de turbinas (a la derecha)
    x, y = _a(15.5, 3.4, 0)[:2]
    p += [cubo((x, y, 2.6), (15, 7, 5.2), "blanco", "crecer", t=0.02),
          cubo((x, y, 5.35), (15.5, 7.5, 0.4), "azul", "crecer", t=0.02, **m),
          cubo((x, y + 3.53, 1.2), (15.04, 0.1, 0.6), "azul", "aparecer", t=0.1, **m),
          cilindro((x - 5.2, y - 2, 6.6), 0.7, 13.2, "concreto", "crecer", t=0.06, **m),
          cilindro((x - 5.2, y - 2, 12.6), 0.74, 0.9, "rojo", "aparecer", t=0.16, **m)]
    for k in range(6):
        p.append(cubo((x - 6.0 + 2.4 * k, y + 3.56, 3.4), (1.5, 0.12, 1.5), "amarillo", "aparecer",
                      t=0.14 + 0.02 * k, mudo=k % 2 == 1))
    # oficinas (a la izquierda)
    x, y = _a(-17.5, 3.0, 0)[:2]
    p += [cubo((x, y, 2.0), (10, 7, 4.0), "arena", "crecer", t=0.04, **m),
          cubo((x, y, 4.15), (10.5, 7.5, 0.3), "naranja_osc", "crecer", t=0.04, **m)]
    for k in range(4):
        for z in (1.3, 3.0):
            p.append(cubo((x - 3.3 + 2.2 * k, y + 3.56, z), (1.3, 0.12, 1.0), "amarillo", "aparecer",
                          t=0.18 + 0.02 * k, **m))
    # el edificio del reactor: anillo de luces y baliza roja
    for k in range(9):
        ang = math.radians(-20 + 27.5 * k)
        p.append(esfera((XA + (RE + 0.35) * math.cos(ang), YE + (RE + 0.35) * math.sin(ang), Z_BASE + PROF + 0.3), 0.5,
                        "amarillo", "aparecer", t=0.1 + 0.015 * k, **m))
    p.append(esfera((XA, YE, Z_BASE + PROF + 0.5 + RE + 0.7), 0.7, "rojo", "aparecer", t=0.25))
    for sx in TORRES:                                   # las torres, iluminadas: focos abajo y balizas arriba
        for k in range(8):
            ang = math.radians(45 * k)
            p.append(esfera((XA - sx + 5.6 * math.cos(ang), Y_TORRE + 5.6 * math.sin(ang), H_TORRE + 0.5), 0.7,
                            "rojo" if k % 2 else "amarillo", "aparecer", t=0.12 + 0.01 * k, **m))
        for k in range(5):
            ang = math.radians(30 + 30 * k)
            p += [esfera((XA - sx + (R_TORRE + 1.2) * math.cos(ang), Y_TORRE + (R_TORRE + 1.2) * math.sin(ang), 0.6),
                         0.9, "amarillo", "aparecer", t=0.16 + 0.01 * k, **m),
                  cubo((XA - sx + 4.75 * math.cos(ang), Y_TORRE + 4.75 * math.sin(ang), 12.0), (0.5, 0.5, 9.0),
                       "amarillo", "aparecer", (0, 0, 30 + 30 * k), t=0.2 + 0.01 * k, **m)]
    p.append(cilindro((XA, YE, 0.2), RP + 1.6, 0.16, "hormigon", "aparecer", t=0.0, **m))        # explanada
    # farolas con la luz encendida (las de la carretera de entrada ya estaban: solo se encienden)
    for sx, y in ((-7.2, 6.8), (6.9, 6.8), (-26, -13), (26, -13), (-8.5, -13.5), (8.5, -13.5)):
        p += [modelo("city-kit-roads/light-square", _a(sx, y, 0), alto=3.6, rumbo=180, anim="aparecer", t=0.08, **m),
              esfera(_a(sx, y + 0.5, 3.5), 0.6, "amarillo", "aparecer", t=0.2, **m)]
    for sx in (-27, -14, 12, 25):
        p.append(esfera(_a(sx, Y_CARRETERA - 2.0, 3.3), 0.6, "amarillo", "aparecer", t=0.2, **m))
    # aparcamiento con los coches en fila
    p.append(cubo(_a(0, -10.2, 0.14), (15.5, 5.0, 0.05), "asfalto", "aparecer", t=0.02, **m))
    for k in range(6):
        p.append(cubo(_a(-7.5 + 3.0 * k, -10.2, 0.18), (0.14, 4.4, 0.02), "blanco", "aparecer", t=0.06, **m))
    for k, sx in enumerate((-6.0, -3.0, 0.0, 3.0, 6.0)):
        p.append(modelo("car-kit/" + ("sedan", "suv", "taxi", "hatchback-sports", "van")[k], _a(sx, -10.2, 0.18),
                        largo=2.5, rumbo=0, anim="aparecer", t=0.12, **m))
    # árboles alineados junto a la valla
    for sx in (-26.3, 26.3):
        for y in (0.5, 5.5):
            p.append(modelo("city-kit-suburban/tree-small", _a(sx, y, 0), alto=4.2, anim="aparecer", t=0.1, **m))
    for q in p:                                         # todo lo amarillo y rojo es luz
        if q["tipo"] != "modelo" and q["color"] in ("amarillo", "rojo"):
            q["brillo"] = 3.0
    return p


def _acc_cierre():
    a = [{"id": "tapa_f", "t": 0.0, "dur": 0.0, "mover": (0, 0, 100)},
         {"id": "noche", "t": 0.0, "dur": 0.0, "mover": (0, 0, OFF)}]
    for g in ("obra_a", "poste_a0", "poste_a1", "cala_hoja", "cala_7", "arbol_q", f"and_{int(XA)}_0",
              f"and_{int(XA)}_1"):
        a.append({"id": g, "t": 0.0, "dur": 0.0, "mover": (0, 0, -120)})
    a.append({"id": "grietas5", "t": 0.0, "dur": 0.0, "quitar": True})
    a += _acc_ventana(0.02, 0.98, 4)
    return a


# --- Guion ---------------------------------------------------------------------------------------------------------------------
ESCENAS = [
    {   # 0 — gancho: la obra a la orilla del lago y las casitas que se encienden
        "es": "¿Cómo construyes una central nuclear que da luz a trescientas mil casas? En sesenta segundos.",
        "camara": {"centro": (XA, -16.5, 9.2), "distancia": 55, "altura": 14.0, "angulo": 85},
        "camara_fin": {"centro": (XA, -16.5, 9.2), "distancia": 52, "altura": 13.3, "angulo": 95},
        "piezas": _luces_casas("luz", 0.36, 0.72),
        "acciones": _acc_gancho(),
        "etiquetas": [
            {"es": "300.000 CASAS", "pos": (XA, Y_CASAS + 4, 10.0), "t": (0.4, 0.74), "tam": 5.8, "alto": 10},
            {"es": "60 SEGUNDOS", "pos": (XA, YE, 8.4), "t": (0.78, 1.0), "tam": 1.9, "alto": 6},
        ],
    },
    {   # 1A — uranio en una olla de agua; se rompe la bomba
        "es": "Metes uranio en una olla gigante de agua. ¿Y si se rompe la bomba que mueve el agua? El uranio "
              "se calienta de más.",
        "camara": {"centro": _b(-0.6, 6.8), "distancia": 20, "altura": 2, "angulo": 95},
        "camara_fin": {"centro": _b(-0.9, 6.6), "distancia": 19, "altura": 2, "angulo": 87},
        "corte": True,
        "piezas": _olla_baja(),
        "acciones": _acc_olla_baja(),
        "avisos": [{"es": "¡SE CALIENTA DE MÁS!", "t": (0.76, 0.97)}],
        "sonidos": [{"tipo": "splash", "t": 0.09}],
        "etiquetas": [
            {"es": "URANIO", "pos": _b(0.9, Z0 + 3.3, 0.5), "t": (0.12, 0.34), "alto": 5.2},
            {"es": "BOMBA", "pos": _b(BOMBA[0], BOMBA[1] + 1.4, 0.5), "t": (0.38, 0.58), "alto": 5.0},
        ],
    },
    {   # 1B — la olla alta: el agua caliente sube sola
        "es": "Entonces la haces alta, como una chimenea: el agua caliente sube sola.",
        "camara": {"centro": _b(0.5, 9.0), "distancia": 24, "altura": 2, "angulo": 86},
        "camara_fin": {"centro": _b(0.5, 9.2), "distancia": 23, "altura": 2, "angulo": 93},
        "piezas": _olla_alta(),
        "acciones": _acc_olla_alta(),
        "etiquetas": [
            {"es": "COMO UNA CHIMENEA", "pos": _b(-HW - WT, 11.5, 0.2), "t": (0.26, 0.6), "alto": 5.5},
            {"es": "SIN BOMBA", "pos": _b(BOMBA[0] + 0.6, 1.0, 0.6), "t": (0.64, 1.0), "alto": 9.5},
        ],
    },
    {   # 2A — apagado sigue caliente; se va la luz y el agua se evapora
        "es": "Lo apagas, pero sigue caliente como una plancha. ¿Y si se va la luz? El agua se evapora.",
        "camara": {"centro": _b(-0.7, 8.8), "distancia": 24, "altura": 2, "angulo": 94},
        "camara_fin": {"centro": _b(-0.7, 9.0), "distancia": 23, "altura": 2, "angulo": 87},
        "corte": True,
        "piezas": _apagado(),
        "acciones": _acc_apagado(),
        "avisos": [{"es": "¡SE VA LA LUZ!", "t": (0.56, 0.97)}],
        "etiquetas": [{"es": "SIGUE CALIENTE", "pos": _b(0.9, Z0 + 3.3, 0.5), "t": (0.2, 0.5), "alto": 5.6}],
    },
    {   # 2B — piscinas encima: enfrían solas siete días
        "es": "Entonces pones piscinas encima que lo enfrían solas siete días.",
        "camara": {"centro": _b(0.6, 10.0), "distancia": 26, "altura": 2, "angulo": 87},
        "camara_fin": {"centro": _b(0.8, 10.0), "distancia": 25, "altura": 2, "angulo": 93},
        "piezas": _piscina(),
        "acciones": _acc_piscina(),
        "etiquetas": [
            {"es": "PISCINAS ENCIMA", "pos": _b(-2.4, Z_PISC + 2.8, 0.3), "t": (0.12, 0.5), "alto": 3.2},
            {"es": "7 DÍAS SIN LUZ", "pos": _b(CAL_B[0], CAL_B[1] + 3.0, 2.8), "t": (0.6, 1.0), "alto": 4.0},
        ],
        "sonidos": [{"tipo": "splash", "t": 0.1}],
    },
    {   # 3A — el edificio sobre el suelo: con un terremoto se balancea
        "es": "Lo levantas sobre el suelo. ¿Y si hay un terremoto? Se balancea como un árbol.",
        "camara": {"centro": _a(1.5, YE, 11.0), "distancia": 33, "altura": 3, "angulo": 95},
        "camara_fin": {"centro": _a(1.5, YE, 10.5), "distancia": 31, "altura": 3, "angulo": 87},
        "corte": True,
        "piezas": _edificio() + _grietas("grietas3", 0.56, ((-8.5, 7.0, 7), (9, 7.2, 8), (-10, 0, 6), (10.5, -1, 7))),
        "acciones": _acc_terremoto(),
        "avisos": [{"es": "¡TERREMOTO!", "t": (0.5, 0.97)}],
        "etiquetas": [{"es": "EN LA SUPERFICIE", "pos": _a(-1.5, YC + 2.5, 0.1), "t": (0.2, 0.48), "alto": 3.5}],
    },
    {   # 3B — enterrado en un pozo de 35 m
        "es": "Entonces lo entierras en un pozo de treinta y cinco metros.",
        "camara": {"centro": _a(0, YC, 4.0), "distancia": 38, "altura": 3, "angulo": 87},
        "camara_fin": {"centro": _a(0, YC, 1.0), "distancia": 34, "altura": 2, "angulo": 93},
        "corte": True,
        "piezas": _regla(),
        "acciones": _acc_pozo(),
        "etiquetas": [
            {"es": "POZO DE 35 M", "pos": _a(-RP - 1.5, YC + 0.2, 0.2), "t": (0.3, 0.64), "alto": 5.5},
            {"es": "BAJO TIERRA", "pos": _a(1.5, YC + 0.3, -4.0), "t": (0.7, 1.0), "alto": 9.5},
        ],
    },
    {   # 4A — ocho pisos pesan demasiado: el suelo cede
        "es": "¿Y si ocho pisos pesan demasiado? El suelo cede y se tuerce.",
        "camara": {"centro": _a(0, YC, -0.5), "distancia": 31, "altura": 2, "angulo": 94},
        "camara_fin": {"centro": _a(0, YC, -1.5), "distancia": 28, "altura": 2, "angulo": 88},
        "piezas": _peso(),
        "acciones": _acc_cede(),
        "avisos": [{"es": "¡SE HUNDE!", "t": (0.56, 0.97)}],
        "etiquetas": [{"es": "8 PISOS", "pos": _a(RE - 0.3, YC + 0.3, -4.0), "t": (0.08, 0.48), "alto": 8.0}],
    },
    {   # 4B — una losa de 953 toneladas reparte el peso
        "es": "Entonces pones una losa de novecientas cincuenta y tres toneladas que reparte el peso.",
        "camara": {"centro": _a(0, YC, -1.0), "distancia": 31, "altura": 2, "angulo": 86},
        "camara_fin": {"centro": _a(0, YC, -2.5), "distancia": 28, "altura": 2, "angulo": 93},
        "corte": True,
        "piezas": _reparto(),
        "acciones": _acc_losa(),
        "etiquetas": [
            {"es": "LOSA DE 953 T", "pos": _a(-2.5, YC + 0.3, -PROF + LOSA / 2), "t": (0.3, 0.64), "alto": 5.0},
            {"es": "REPARTE EL PESO", "pos": _a(2.1, YC + 0.3, -PROF - 1.0), "t": (0.72, 1.0), "alto": 6.0},
        ],
    },
    {   # 5 — prueba final: tiembla, se va la luz y aguanta una semana solo
        "es": "Tiembla, se va la luz... y aguanta una semana solo.",
        "camara": {"centro": _a(1.5, YC - 4, 3.0), "distancia": 44, "altura": 7, "angulo": 85},
        "camara_fin": {"centro": _a(1.5, YC - 4, 4.0), "distancia": 46, "altura": 8, "angulo": 94},
        "corte": True,
        "piezas": _prueba(),
        "acciones": _acc_prueba(),
        "avisos": [{"es": "¡AGUANTA!", "t": (0.5, 0.97)}],
    },
    {   # 6 — cierre: la central de noche, con las casitas encendidas
        "es": "¡Bien! Has construido un reactor nuclear. ¿Qué construimos mañana?",
        "final": True,
        "camara": {"centro": (XA, -19, 9), "distancia": 54, "altura": 12, "angulo": 85},
        "camara_fin": {"centro": (XA, -19, 9), "distancia": 57, "altura": 12.5, "angulo": 95},
        "corte": True,
        "piezas": _central(),
        "acciones": _acc_cierre(),
        "etiquetas": [{"es": "300.000 CASAS", "pos": (XA, Y_CASAS + 4, 10.0), "t": (0.22, 1.0), "tam": 5.8,
                       "alto": 10}],
        "confeti": (XA, 0, 16),
    },
]

# Los obreros que caminan: ida en una escena y vuelta en la siguiente del mismo decorado
for _i, (_x0, _h) in enumerate(((XA, 1), (XB, 1), (XB, -1), (XB, 1), (XB, -1), (XA, -1), (XA, 1), (XA, -1), (XA, 1),
                                (XA, -1))):
    ESCENAS[_i]["acciones"] = list(ESCENAS[_i].get("acciones", [])) + _andar(_x0, _h)
