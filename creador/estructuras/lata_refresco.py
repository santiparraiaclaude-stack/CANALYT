"""¿Cómo se hace una lata de refresco?

No es una cadena de "¿y si...?": son las PREGUNTAS que la gente se hace mirando una
lata, cada una con su respuesta enseñada en 3D (el fallo sale un momento, de apoyo).

ESCALA REAL: 1 unidad = 1 cm. La lata mide 12,2 de alto y 6,6 de ancho; la rueda del
coche, 68; un operario, 172; las máquinas, 2 a 4 metros. (No se usa 1 unidad = 1 m
porque los subtítulos van a 1 unidad de la cámara y los planos cortos de una lata los
taparían; en centímetros todo el sistema funciona igual y la proporción es la real.)

Lo pequeño (pared de 0,1 mm, fondo en corte, barniz, tapa x2, las 5 capas del cierre)
va SIEMPRE dentro de una LUPA: un círculo enmarcado con mango que flota sobre la
escena real. Dentro de la lupa hay un esquema en corte, dibujado en sus propias
unidades ("rig") y llevado a su sitio con escalar().

Cada escena tiene su zona, separadas 60 m en X. El sol viene de (-x, +y), así que la
cámara mira desde +Y (ángulo ~90): la derecha de la pantalla es -X. Todo se escribe en
coordenadas de pantalla con W(ox): p(u, v, z) -> u = derecha, v = fondo, z = arriba.

OJO: dos acciones del mismo grupo no pueden pisarse en el tiempo (el grupo salta).

Guion aprobado (el texto de voz no se toca; las escenas 1, 3 y 4 van partidas en dos
por el punto para poder cambiar de plano):
 0  Gancho     Esta pared es tan fina como un pelo… y aguanta más presión que la
               rueda de un coche. ¿Cómo se hace una lata de refresco?
 1a Disco      ¿Cómo se hace un vaso de metal sin una sola soldadura? Con un disco
               de aluminio. Si lo estiras de golpe, se rasga.
 1b Anillos    Por eso primero es una copa baja, y luego tres anillos la estiran
               poco a poco: tres veces más alta, tres veces más fina.
 2  Domo       ¿Por qué el fondo está hundido? Si fuera plano, el gas lo abombaría
               y la lata cojearía. Curvado hacia dentro, aguanta como un arco.
 3a Barniz     ¿Y por qué no sabe a metal? Por dentro lleva un barniz invisible.
 3b Ácido      Sin él, el ácido del refresco acabaría agujereando el aluminio.
 4a Tapa       ¿Por qué la tapa es más pequeña? Porque es el doble de gruesa para
               aguantar la presión.
 4b Cuello     La hacen pequeña para ahorrar metal… y por eso la lata tiene cuello.
 5  Cierre     ¿Y cómo se cierra sin pegamento? Llenas la lata, apoyas la tapa y dos
               rodillos enrollan los dos bordes juntos: cinco capas de metal
               apretadas.
 6  Prueba     ¿Y ahora? Coche al sol: el gas aprieta el triple que una rueda… y ni
               se mueve.
 7  Final      ¡Así se hace una lata de refresco! ¿Qué hacemos mañana?
"""
import math

from piezas import (cilindro, cono, cubo, equis, esfera, grupo, luz, modelo, nube,
                    segmento, texto3d)

TITULO = {"es": "¿CÓMO SE HACE UNA\nLATA DE REFRESCO?", "en": "HOW IS A\nSODA CAN MADE?"}
TEMA = "fabricacion"
CAMARA = {"lente": 24}
DURACION_MAXIMA = 95

SEP = 6000
OX = [SEP * i for i in range(11)]
(Z_GANCHO, Z_DISCO, Z_ANILLOS, Z_DOMO, Z_LINEA, Z_ACIDO, Z_TAPA, Z_CUELLO, Z_CIERRE,
 Z_COCHE, Z_FINAL) = range(11)
ALU = "acero"            # aluminio sin pintar y metal claro de las máquinas
MAQ = "azul_osc"         # carcasa oscura de las máquinas
RL, HL = 3.3, 12.2       # la lata, en centímetros


# --- Utilidades ---------------------------------------------------------------------
def W(ox):
    """Coordenadas de pantalla -> mundo, para una zona con centro en x = ox."""
    def p(u, v, z):
        return (ox - u, -v, z)
    return p


RIG = W(0)               # los esquemas de las lupas se dibujan aquí y luego se escalan


def mv(du=0.0, dv=0.0, dz=0.0):
    return (-du, -dv, dz)


def cam(zona, u, z, d, altura=3.0, ang=90, v=0.0):
    return {"centro": (OX[zona] - u, -v, z), "distancia": d, "altura": altura, "angulo": ang}


def _p(zona, u, v, z):
    return W(OX[zona])(u, v, z)


def texto(txt, pos, tam, color="blanco", **extra):
    return texto3d(txt, pos, tam, color, rot=(90, 0, 180), **extra)


def cartel(txt, pos, tam, fondo="azul", anim="aparecer", ancho=None, **extra):
    x, y, z = pos
    ancho = ancho or (0.66 * tam * len(txt) + tam)
    return [cubo((x, y, z), (ancho, 0.2 * tam, tam * 1.75), fondo, anim, **extra),
            texto(txt, (x, y + 0.16 * tam, z), tam, anim=anim, **dict(extra, mudo=True))]


def disco_y(pos, radio, fondo, color, anim="ninguna", **extra):
    return cilindro(pos, radio, fondo, color, anim, rot=(90, 0, 0), **extra)


def tubo_x(pos, radio, largo, color, anim="ninguna", **extra):
    """Cilindro tumbado a lo largo de la pantalla."""
    return cilindro(pos, radio, largo, color, anim, rot=(0, 90, 0), **extra)


def flecha(p1, p2, color="rojo", radio=0.16, punta=0.9, anim="aparecer", **extra):
    d = [p2[i] - p1[i] for i in range(3)]
    largo = math.sqrt(sum(c * c for c in d))
    u = [c / largo for c in d]
    cuello = [p2[i] - u[i] * punta for i in range(3)]
    return [segmento(p1, cuello, radio, color, anim, **extra),
            segmento(cuello, p2, radio * 2.6, color, anim, tipo="cono", **extra)]


def aro(c, radio, alto, color, anim="ninguna", a0=0, a1=360, grosor=0.2, **extra):
    """Pared curva hecha de paneles. Ángulos: 90 = hacia la cámara, 270 = el fondo."""
    n = max(3, round((a1 - a0) / 22.5))
    paso = (a1 - a0) / n
    ancho = 2 * radio * math.tan(math.radians(paso / 2)) * 1.05
    out = []
    for k in range(n):
        a = math.radians(a0 + paso * (k + 0.5))
        out.append(cubo((c[0] + radio * math.cos(a), c[1] + radio * math.sin(a), c[2]),
                        (ancho, grosor, alto), color, anim, rot=(0, 0, math.degrees(a) + 90), **extra))
    return out


def media_lata(c, R, H, color, interior, anim="ninguna", a0=180, a1=360, **extra):
    x, y, z = c
    return (aro((x, y, z + H / 2), R, H, color, anim, a0, a1, **extra),
            aro((x, y, z + H / 2), R - 0.2, H, interior, anim, a0, a1, **extra))


def todos(ids, **accion):
    return [dict(accion, id=i) for i in ids]


# --- Escalar un esquema para meterlo en una lupa ------------------------------------------
def escalar(piezas, O, C, k):
    """Lleva piezas dibujadas alrededor de O al punto C, k veces más grandes."""
    for q in piezas:
        q["pos"] = [C[i] + k * (q["pos"][i] - O[i]) for i in range(3)]
        q["dim"] = [k * d for d in q["dim"]]
        if "pivote" in q:
            q["pivote"] = [C[i] + k * (q["pivote"][i] - O[i]) for i in range(3)]
        if q["tipo"] == "texto":
            q["tam"] *= k
        if q["anim"] == "caer":
            q["altura_caida"] = k * q.get("altura_caida", 8.0)
    return piezas


def escalar_acc(acciones, k):
    out = []
    for a in acciones:
        a = dict(a)
        if "mover" in a:
            a["mover"] = tuple(k * c for c in a["mover"])
        out.append(a)
    return out


def lupa(nombre, c, R, t=None, mudo=True):
    """Lupa: aro oscuro, cristal blanco y mango. c = centro (mundo)."""
    anim = "ninguna" if t is None else "aparecer"
    x, y, z = c
    return grupo(nombre, [
        disco_y((x, y, z), R * 1.08, R * 0.08, MAQ, anim, t=t, mudo=mudo),
        disco_y((x, y + R * 0.03, z), R, R * 0.08, "blanco", anim, t=t, mudo=True),
        segmento((x - 0.74 * R, y - R * 0.02, z - 0.74 * R), (x - 1.32 * R, y - R * 0.02, z - 1.32 * R), R * 0.1, MAQ,
                 anim, t=t, mudo=True),
    ], c)


def en_lupa(nombre, c, R, t, rig, O_uz, k, prof=1.5):
    """Lupa con un esquema dentro. rig = piezas dibujadas con RIG; O_uz = su centro (u, z).
    Devuelve (piezas, T), con T(u, v, z) = punto del esquema ya en el mundo (para etiquetas)."""
    O = RIG(O_uz[0], 0, O_uz[1])
    C = (c[0], c[1] + R * 0.08 + k * prof, c[2])
    for q in rig:
        if t is not None and q["anim"] == "ninguna":
            q["anim"], q["t"], q["mudo"] = "aparecer", t + 0.01, True
    escalar(rig, O, C, k)

    def T(u, v, z):
        a = RIG(u, v, z)
        return tuple(C[i] + k * (a[i] - O[i]) for i in range(3))
    return lupa(nombre, c, R, t) + rig, T


# --- La lata, la mano y otras cosas a tamaño real --------------------------------------------
def tapa_lata(pos, R=2.6, anim="ninguna", anilla=True, **extra):
    x, y, z = pos
    f = R / 2.6
    P = [cilindro((x, y, z + 0.14 * f), R, 0.28 * f, ALU, anim, **extra),
         cilindro((x, y, z + 0.2 * f), R * 0.82, 0.3 * f, "blanco", anim, **extra)]
    if anilla:
        P += [cubo((x, y + R * 0.3, z + 0.42 * f), (R * 0.36, R * 0.8, 0.14 * f), ALU, anim, **extra),
              cilindro((x, y, z + 0.46 * f), R * 0.1, 0.22 * f, MAQ, anim, **extra)]
    return P


def lata(pos, R=RL, H=HL, color="rojo", anim="ninguna", tapa=True, cuello=True, **extra):
    """Lata con diseño de refresco: roja, franja blanca y logo. pos = centro de la base."""
    x, y, z = pos
    hb = H * (0.86 if cuello else 0.96)
    P = [cilindro((x, y, z + 0.02 * H), R * 0.8, 0.04 * H, ALU, anim, **extra),
         cilindro((x, y, z + 0.04 * H + hb / 2), R, hb, color, anim, **extra),
         cilindro((x, y, z + 0.45 * H), R * 1.012, 0.2 * H, "blanco", anim, **extra),
         esfera((x, y + R, z + 0.45 * H), (R * 0.95, R * 0.12, H * 0.13), "amarillo", anim, **extra)]
    if cuello:
        P += [cilindro((x, y, z + 0.915 * H), R * 0.93, 0.03 * H, color, anim, **extra),
              cilindro((x, y, z + 0.95 * H), R * 0.86, 0.04 * H, ALU, anim, **extra)]
    if tapa:
        P += tapa_lata((x, y, z + 0.97 * H), R * 0.88, anim, **extra)
    else:
        P.append(cilindro((x, y, z + 0.972 * H), R * (0.78 if cuello else 0.92), 0.02 * H, "negro", anim, **extra))
    return P


def lata_simple(pos, tipo, anim="ninguna", **extra):
    """Lata de pocas piezas para las filas: "cruda" (aluminio, abierta), "pintada" (abierta),
    "llena" (con refresco) o "cerrada"."""
    x, y, z = pos
    if tipo == "cruda":
        return [cilindro((x, y, z + HL / 2), RL, HL, ALU, anim, **extra),
                cilindro((x, y, z + HL), RL * 0.9, 0.3, "negro", anim, **extra)]
    arriba = {"pintada": (RL * 0.9, "negro"), "llena": (RL * 0.9, "naranja"), "cerrada": (RL * 0.86, ALU)}[tipo]
    return [cilindro((x, y, z + HL / 2), RL, HL, "rojo", anim, **extra),
            cilindro((x, y, z + HL * 0.45), RL * 1.015, HL * 0.2, "blanco", anim, **extra),
            cilindro((x, y, z + HL + (0.2 if tipo == "cerrada" else 0)), arriba[0], 0.5, arriba[1], anim, **extra)]


def mano(c, anim="ninguna", **extra):
    """Mano derecha que sostiene una lata cuya base está en c (mundo). El brazo sale abajo a la derecha."""
    def q(u, v, z):
        return (c[0] - u, c[1] - v, c[2] + z)
    P = [cubo(q(5.0, 0.6, 6.0), (3.4, 7.6, 8.6), "piel", anim, rot=(0, -8, 0), **extra),
         segmento(q(5.0, -2.8, 5.0), q(0.4, -3.9, 7.6), 1.0, "piel", anim, **extra),
         esfera(q(0.3, -3.9, 7.7), 2.1, "piel", anim, **extra),
         segmento(q(6.4, 1.0, 3.0), q(15.5, 5.0, -20.0), 3.0, "piel", anim, **extra),
         segmento(q(12.5, 3.6, -12.0), q(24.0, 8.0, -42.0), 3.7, "azul", anim, **extra)]
    for zf in (3.0, 5.2, 7.4, 9.6):
        P += [segmento(q(1.5, 3.6, zf), q(-3.4, 1.0, zf - 0.2), 0.9, "piel", anim, **extra),
              segmento(q(-3.4, 1.0, zf - 0.2), q(-3.3, -1.6, zf - 0.4), 0.9, "piel", anim, **extra),
              esfera(q(-3.3, -1.7, zf - 0.4), 1.9, "piel", anim, **extra)]
    return P


def rueda(pos, R, anim="ninguna", **extra):
    x, y, z = pos
    P = [disco_y((x, y, z), R, R * 0.62, "negro", anim, **extra),
         disco_y((x, y + R * 0.06, z), R * 0.6, R * 0.62, ALU, anim, **extra),
         disco_y((x, y + R * 0.1, z), R * 0.2, R * 0.62, MAQ, anim, **extra)]
    for k in range(5):
        a = math.radians(90 + 72 * k)
        P.append(disco_y((x + R * 0.4 * math.cos(a), y + R * 0.1, z + R * 0.4 * math.sin(a)), R * 0.09,
                         R * 0.62, "negro", anim, **extra))
    return P


def manometro(nombre, pos, R, t, bares=None, color_placa="azul"):
    """Manómetro de cara a la cámara. La aguja es el grupo nombre + "_aguja" (gira en Y)."""
    x, y, z = pos
    g = R * 0.2
    P = [disco_y((x, y, z), R, g, "negro", "aparecer", t=t),
         disco_y((x, y + g * 0.3, z), R * 0.86, g, "blanco", "aparecer", t=t, mudo=True)]
    for k in range(9):                       # marcas de 0 a 8 bar; rojas las tres últimas
        a = math.radians(225 - 270 * k / 8)
        P.append(cubo((x - R * 0.7 * math.cos(a), y + g * 0.85, z + R * 0.7 * math.sin(a)), (R * 0.12, g * 0.2, R * 0.12),
                      "rojo" if k >= 6 else MAQ, "aparecer", t=t, mudo=True))
    a = math.radians(225)
    aguja = [segmento((x, y + g * 1.1, z), (x - R * 0.72 * math.cos(a), y + g * 1.1, z + R * 0.72 * math.sin(a)),
                      R * 0.055, "rojo", "aparecer", tipo="cubo", t=t, mudo=True),
             disco_y((x, y + g * 1.1, z), R * 0.13, g * 0.5, "negro", "aparecer", t=t, mudo=True)]
    P += grupo(nombre + "_aguja", aguja, (x, y + g * 1.1, z))
    if bares:
        tam = R * 0.62
        P += cartel(bares, (x, y, z + R + tam * 1.25), tam, color_placa, t=t + 0.03, mudo=True)
    return P


def girar_aguja(nombre, valor, t, durf=0.1):
    """valor de 0 a 1 (0 a 8 bar). Sentido horario en pantalla = giro negativo en Y."""
    return [{"id": nombre + "_aguja", "t": t, "durf": durf, "girar": (0, -270 * valor, 0), "suave": "atras"}]


def cinta(p, u0, u1, v, z, ancho):
    """Cinta transportadora: banda oscura a la altura z, barandillas y patas."""
    L, um = u1 - u0, (u0 + u1) / 2
    P = [cubo(p(um, v, z - 4), (L, ancho, 8), "asfalto", "ninguna"),
         cubo(p(um, v - ancho / 2 - 1, z - 2), (L, 2, 10), ALU, "ninguna"),
         cubo(p(um, v + ancho / 2 + 1, z - 2), (L, 2, 10), ALU, "ninguna")]
    n = max(2, int(L // 90))
    for k in range(n + 1):
        P.append(cubo(p(u0 + 6 + (L - 12) * k / n, v, (z - 8) / 2), (6, ancho - 4, z - 8), MAQ, "ninguna"))
    return P


def fila(nombre, p, tipo, u0, u1, paso, v_carriles, z):
    P = []
    u = u0
    while u <= u1:
        for v in v_carriles:
            P += lata_simple(p(u, v, z), tipo)
        u += paso
    return grupo(nombre, P, p(u0, 0, z))


def operario(p, u, v, rumbo=0):
    return [modelo("posed-background-characters/male-standing", p(u, v, 0), alto=175, rumbo=rumbo, anim="ninguna")]


# --- Escenario: naves de fábrica y exteriores ----------------------------------------------------
def _nave(i):
    ox, p = OX[i], W(OX[i])
    P = [cubo((ox, 0, -5), (3000, 3000, 10), "concreto", "ninguna"),
         cubo(p(0, 560, 400), (3000, 20, 800), "blanco", "ninguna"),
         cubo(p(0, 548, 70), (3000, 6, 140), MAQ, "ninguna"),
         cubo(p(0, 546, 144), (3000, 6, 10), "amarillo", "ninguna"),
         cubo(p(0, -260, 0.3), (3000, 10, 0.6), "amarillo", "ninguna")]
    for k in range(-4, 5):
        P += [cubo(p(k * 320, 548, 470), (220, 6, 170), "vidrio", "ninguna", brillo=0.4),
              cubo(p(k * 320 + 160, 544, 400), (26, 16, 800), ALU, "ninguna")]
    # Al fondo: depósitos, palés de latas envueltas y una tubería
    for u in ((-520, -330, 430) if i % 2 else (-430, 360, 560)):
        P += [cilindro(p(u, 440, 190), 75, 380, ALU, "ninguna"),
              esfera(p(u, 440, 380), (150, 150, 70), ALU, "ninguna"),
              cilindro(p(u, 440, 200), 76.5, 24, MAQ, "ninguna")]
    for k, u in enumerate((-190, -60, 70, 200) if i % 2 else (-250, -120, 130)):
        P += [cubo(p(u, 400, 7), (110, 110, 14), "madera", "ninguna"),
              cubo(p(u, 400, 14 + 55 * (1 + k % 2)), (104, 104, 110 * (1 + k % 2)), ALU, "ninguna")]
        for z in range(1, 2 * (1 + k % 2) * 4):
            P.append(cubo(p(u, 347.5, 14 + 13.5 * z), (104, 1, 2), "rojo", "ninguna"))
    P.append(cubo(p(0, 520, 640), (3000, 16, 16), ALU, "ninguna"))
    return P


def _exterior(i, casa=True):
    ox, p = OX[i], W(OX[i])
    P = [cubo((ox, 0, -5), (6000, 9000, 10), "pasto", "ninguna"),
         cubo(p(0, 60, 0.4), (1700, 620, 0.8), "asfalto", "ninguna"),
         cubo(p(0, 395, 6), (1700, 50, 12), "concreto", "ninguna")]
    for k in range(-4, 5):
        P.append(cubo(p(k * 200 + 100, -235, 1.0), (90, 10, 0.6), "blanco", "ninguna"))
    for u, v, a in ((-470, 440, 520), (-215, 520, 640), (50, 470, 480), (290, 540, 620), (520, 450, 540),
                    (-680, 540, 600), (740, 560, 560)):
        P.append(modelo("nature-kit/tree-default", p(u, v, 0), alto=a, anim="ninguna"))
    if casa:
        for k, (u, v) in enumerate(((-420, 800), (130, 860), (700, 800))):
            P.append(modelo("city-kit-suburban/building-type-" + "acf"[k], p(u, v, 0), alto=760, anim="ninguna"))
    P += grupo(f"nubes{i}", nube(p(-330, 560, 700), 24) + nube(p(160, 600, 780), 30) + nube(p(480, 540, 650), 20),
               p(0, 560, 700))
    return P


def _escenario():
    P = []
    for i in range(11):
        P += _exterior(i) if i in (Z_GANCHO, Z_COCHE, Z_FINAL) else _nave(i)
    return P


ESCENARIO = _escenario()


def coche(p, sufijo):
    """Descapotable de 3,4 m mirando a la izquierda. La rueda delantera de este lado: u=-107, v=-60, z=34."""
    q = RIG
    P = [cubo(q(0, 0, 2.8), (20, 8, 2.6), "turquesa", "ninguna"),
         cubo(q(-7, 0, 4.6), (6, 7.6, 1.2), "turquesa", "ninguna"),
         cubo(q(7.6, 0, 4.6), (4.8, 7.6, 1.2), "turquesa", "ninguna"),
         cubo(q(0.4, -3.8, 4.7), (9.2, 0.4, 1.4), "turquesa", "ninguna"),
         cubo(q(0.4, 3.8, 4.7), (9.2, 0.4, 1.4), "turquesa", "ninguna"),
         cubo(q(1.6, 0, 4.5), (3.4, 6.6, 0.9), "madera", "ninguna"),
         cubo(q(4.0, 0, 6.0), (1.2, 6.6, 3.6), "madera", "ninguna", rot=(0, 8, 0)),
         cubo(q(-3.9, 0, 6.6), (0.3, 7.4, 3.4), "vidrio", "ninguna", rot=(0, 18, 0)),
         cilindro(q(-2.4, 1.6, 6.2), 0.9, 0.3, "negro", "ninguna", rot=(0, 70, 0)),
         cubo(q(-10.1, 0, 2.4), (0.5, 8.2, 0.9), ALU, "ninguna"),
         cubo(q(10.1, 0, 2.4), (0.5, 8.2, 0.9), ALU, "ninguna"),
         esfera(q(-10.1, -2.6, 3.6), (0.5, 1.4, 1.0), "amarillo", "ninguna", brillo=1.5),
         esfera(q(-10.1, 2.6, 3.6), (0.5, 1.4, 1.0), "amarillo", "ninguna", brillo=1.5)]
    for u in (-6.3, 6.3):
        for v in (-3.5, 3.5):
            if (u, v) == (-6.3, -3.5):
                continue
            c = q(u, v, 2.0)
            P += [disco_y(c, 2.0, 1.8, "negro", "ninguna"),
                  disco_y((c[0], c[1] + (0.15 if v < 0 else -0.15), c[2]), 1.1, 1.8, ALU, "ninguna")]
    escalar(P, (0, 0, 0), p(0, 0, 0), 17)
    P += rueda(p(-107, -60, 34), 34)
    return P


# --- Esquemas de las lupas (dibujados con RIG, en unidades propias) --------------------------------
def rig_pelo():
    """La pared de la lata (casi una línea) junto a un pelo del mismo grosor. Centro (0, 0), radio 4,7."""
    q = RIG
    return ([cubo(q(-1.6, 0, 0.1), (0.14, 0.14, 4.6), ALU, "ninguna"),
             segmento(q(1.3, 0, -2.2), q(1.9, 0, 2.4), 0.07, "madera", "ninguna"),
             texto("PARED", q(-1.6, 0, -3.1), 0.62, MAQ, anim="ninguna"),
             texto("PELO", q(1.6, 0, -3.1), 0.62, MAQ, anim="ninguna")]
            + cartel("0,1 MM", q(0, 0, 3.2), 0.8, "rojo", "ninguna"))


def rig_rasgar(t_golpe):
    """Disco sobre la matriz y un punzón que baja de golpe: el vaso se rasga. Centro (4, 8), radio ~8."""
    q = RIG
    P = [cubo(q(1.3, 0, 3.5), (2, 2.4, 3), MAQ, "ninguna"),
         cubo(q(6.7, 0, 3.5), (2, 2.4, 3), MAQ, "ninguna"),
         cubo(q(4, 0, 1.6), (7.4, 2.4, 0.8), MAQ, "ninguna")]
    P += grupo("disco1", [cubo(q(4, 0, 5.15), (5.8, 2.2, 0.3), ALU, "ninguna")], q(4, 0, 5.15))
    P += grupo("golpe", [cubo(q(4, 0, 11.2), (2.6, 2.0, 5.2), "rojo", "ninguna"),
                         cubo(q(4, 0, 14.3), (4.6, 2.2, 1.2), ALU, "ninguna")], q(4, 0, 11.2))
    t = t_golpe + 0.02
    P += grupo("roto_i", [cubo(q(2.55, 0, 3.75), (0.25, 2.2, 2.5), ALU, "aparecer", t=t, mudo=True),
                          cubo(q(2.0, 0, 5.15), (1.0, 2.2, 0.25), ALU, "aparecer", t=t, mudo=True)], q(2.4, 0, 5.1))
    P += grupo("roto_d", [cubo(q(5.45, 0, 4.3), (0.25, 2.2, 1.2), ALU, "aparecer", t=t, mudo=True),
                          cubo(q(6.0, 0, 5.15), (1.0, 2.2, 0.25), ALU, "aparecer", t=t, mudo=True)], q(5.6, 0, 5.1))
    P += grupo("roto_b", [cubo(q(4.0, 0, 2.5), (2.9, 2.2, 0.3), ALU, "aparecer", t=t, mudo=True),
                          cubo(q(5.45, 0, 3.0), (0.25, 2.2, 1.0), ALU, "aparecer", t=t, mudo=True)], q(2.6, 0, 2.5))
    P += grupo("x1", equis(q(8.6, -1.5, 9.5), 2.6, t=t + 0.05, mudo=True), q(8.6, -1.5, 9.5))
    return P


def acc_rasgar(t):
    return [{"id": "golpe", "t": t - 0.02, "dur": 0.14, "mover": mv(dz=-5.9), "suave": "acelera", "sonido": "crash",
             "sonido_en": 1.0},
            {"id": "disco1", "t": t + 0.02, "dur": 0.1, "quitar": True},
            {"id": "roto_i", "t": t + 0.04, "durf": 0.05, "girar": (0, -16, 0), "suave": "rebote"},
            {"id": "roto_d", "t": t + 0.04, "durf": 0.05, "girar": (0, 24, 0), "mover": mv(0.3, 0, 0.2), "suave": "rebote"},
            {"id": "roto_b", "t": t + 0.04, "durf": 0.06, "girar": (0, 14, 0), "suave": "rebote"},
            {"id": "golpe", "t": t + 0.1, "durf": 0.05, "mover": mv(dz=5.9)}]


# Anillos (corte, en vertical): copa baja -> tres anillos -> pared tres veces más alta y más fina
Z0 = 26.8                       # punta del punzón al empezar
Z_RING = (21.0, 17.5, 14.0)
GROSOR = (0.9, 0.65, 0.45, 0.3)
ALTO = (3.0, 5.0, 7.0, 9.0)
FORMAR = 3.05
BAJAR = 15.0
T_FORMA = 0.07
T_BAJA = (0.34, 0.8)
T_ANILLO = [T_BAJA[0] + (T_BAJA[1] - T_BAJA[0]) * (Z0 - FORMAR - 0.25 - z) / BAJAR for z in Z_RING]
IDS_PUNZON = ["punzon", "pared0", "pared1", "pared2", "pared3"]


def rig_anillos():
    """Centro (0, 19), radio ~20."""
    q = RIG
    P = []
    for s in (-1, 1):
        P.append(cubo(q(s * 9, 1.2, 18.5), (1.2, 1.2, 14), ALU, "ninguna"))
        for k, z in enumerate(Z_RING):          # cada anillo, un poco más estrecho
            g = 2.4 + GROSOR[k + 1]
            P += [cubo(q(s * (g + 1.3), 0, z), (2.6, 3.2, 1.4), "amarillo", "ninguna"),
                  cubo(q(s * (g + 2.6 + 8.4) / 2, 1.0, z), (8.4 - g - 2.6, 1.2, 0.7), ALU, "ninguna")]
        P += grupo("matriz_i" if s < 0 else "matriz_d",
                   [cubo(q(s * 4.85, 0, 24.75), (3, 3.2, 3.3), MAQ, "ninguna")], q(s * 4.85, 0, 24.75))
    P += grupo("disco2", [cubo(q(0, 0, 26.6), (9, 3, 0.35), ALU, "ninguna")], q(0, 0, 26.6))
    P += grupo("punzon", [cilindro(q(0, 0, Z0 + 2.8), 2.4, 5.6, "azul", "ninguna"),
                          cubo(q(0, 0, Z0 - 0.25), (6.6, 3, 0.5), ALU, "aparecer", t=T_FORMA + 0.05, mudo=True)],
               q(0, 0, Z0))
    tiempos = [T_FORMA + 0.05] + [t + 0.01 for t in T_ANILLO]
    for k in range(4):
        th, h = GROSOR[k], ALTO[k]
        barras = [cubo(q(s * (2.4 + th / 2), 0, Z0 - 0.5 + h / 2), (th, 3, h), ALU, "crecer", t=tiempos[k],
                       mudo=(s > 0 or k == 0)) for s in (-1, 1)]
        P += grupo(f"pared{k}", barras, q(0, 0, Z0))
    return P


def acc_anillos():
    t = T_FORMA
    acc = [{"id": "punzon", "t": t, "durf": 0.06, "mover": mv(dz=-FORMAR), "suave": "acelera", "sonido": "golpe",
            "sonido_en": 1.0},
           {"id": "disco2", "t": t + 0.04, "durf": 0.02, "quitar": True},
           {"id": "matriz_i", "t": 0.26, "durf": 0.06, "mover": mv(-4.6)},
           {"id": "matriz_d", "t": 0.26, "durf": 0.06, "mover": mv(4.6)}]
    acc += todos(IDS_PUNZON[1:], t=t, durf=0.06, mover=mv(dz=-FORMAR), suave="acelera")
    dur = T_BAJA[1] - T_BAJA[0]
    fin = {f"pared{k}": T_ANILLO[k] + 0.01 for k in range(3)}
    for i in IDS_PUNZON:        # cada pared baja solo hasta que la cambia el anillo siguiente
        d = fin.get(i, T_BAJA[1]) - T_BAJA[0]
        acc.append({"id": i, "t": T_BAJA[0], "durf": d, "mover": mv(dz=-BAJAR * d / dur), "suave": "lineal"})
        if i in fin:
            acc.append({"id": i, "t": fin[i], "durf": 0.03, "quitar": True})
    return acc


# Domo (corte): el fondo plano se abomba y la lata cojea; curvado hacia dentro, aguanta
Z_MESA = 6.0
IDS_LATA2 = ["lata2", "f_bulto", "presion"]
T_BULTO, T_DOMO = 0.39, 0.64


def _arco(fz, color, t, n=10, ancho=3.0, **extra):
    pts = [RIG(-ancho + 2 * ancho * k / n, 0.1, fz(-ancho + 2 * ancho * k / n)) for k in range(n + 1)]
    return [segmento(a, b, 0.17, color, "aparecer", tipo="cubo", t=t, **extra) for a, b in zip(pts, pts[1:])]


def rig_domo():
    """Centro (0, 10.4), radio ~9,5."""
    q = RIG
    piv = q(0, 0, Z_MESA)
    P = []
    for s in (-1, 1):
        P += [cubo(q(s * 4.9, 0.6, Z_MESA - 1.6), (5.6, 3.6, 2.6), MAQ, "ninguna"),
              cubo(q(s * 4.9, 0.6, Z_MESA - 0.15), (5.8, 3.8, 0.3), "amarillo", "ninguna")]
    fuera, dentro = media_lata(piv, 3.0, 11, "rojo", ALU)
    P += grupo("lata2", fuera + dentro + [cubo(q(0, 0.15, Z_MESA + 11), (6.2, 0.4, 0.4), "blanco", "ninguna")], piv)
    zf = Z_MESA + 0.17
    P += grupo("f_plano", [segmento(q(-3, 0.1, zf), q(3, 0.1, zf), 0.17, "blanco", "ninguna", tipo="cubo")], piv)
    P += grupo("f_bulto", _arco(lambda u: zf - 0.95 * (1 - (u / 3) ** 2), "blanco", T_BULTO, mudo=True), piv)
    P += grupo("f_domo", _arco(lambda u: zf + 2.0 * max(0.0, 1 - (u / 2.45) ** 2), "blanco", T_DOMO + 0.035, n=12,
                               mudo=True), piv)
    pres = []
    for u in (-1.6, 0, 1.6):                # el gas empuja el fondo hacia abajo
        pres += flecha(q(u, 0.4, Z_MESA + 5.2), q(u, 0.4, Z_MESA + 1.0), t=0.3, mudo=(u != 0))
    P += grupo("presion", pres, piv)
    arco = []
    for s in (-1, 1):                       # con el domo, el empuje se va por el arco hasta el borde
        arco += flecha(q(s * 0.5, 0.5, Z_MESA + 6), q(s * 0.9, 0.5, Z_MESA + 2.9), t=0.77, mudo=True)
        arco += flecha(q(s * 1.2, -0.5, Z_MESA + 2.5), q(s * 2.6, -0.5, Z_MESA + 0.8), "amarillo", 0.14, 0.7,
                       t=0.82, mudo=True)
    P += grupo("arco2", arco, piv)
    P += grupo("domador", [cilindro(q(0, 0, 2.4), 1.3, 1.6, ALU, "ninguna"),
                           esfera(q(0, 0, 3.3), (3.4, 3.4, 2.4), ALU, "ninguna")], q(0, 0, 3))
    P += grupo("x2", equis(q(5.6, -1.5, Z_MESA + 8.5), 2.4, t=T_BULTO + 0.06, mudo=True), q(5.6, -1.5, Z_MESA + 8.5))
    return P


def acc_domo():
    a, d = T_BULTO, T_DOMO
    acc = [{"id": "f_plano", "t": a, "durf": 0.02, "quitar": True}]
    acc += todos(IDS_LATA2, t=a, durf=0.05, mover=mv(dz=0.95), suave="atras")
    for t, g, dur in ((a + 0.07, 7, 0.035), (a + 0.105, -14, 0.05), (a + 0.155, 14, 0.05), (a + 0.205, -7, 0.035)):
        acc += todos(IDS_LATA2, t=t, durf=dur, girar=(0, g, 0))
    acc += [{"id": "domador", "t": d, "durf": 0.04, "mover": mv(dz=3.4), "suave": "acelera", "sonido": "golpe",
             "sonido_en": 1.0},
            {"id": "presion", "t": d, "durf": 0.03, "quitar": True},
            {"id": "x2", "t": d, "durf": 0.03, "quitar": True},
            {"id": "f_bulto", "t": d + 0.035, "durf": 0.02, "quitar": True},
            {"id": "domador", "t": d + 0.08, "durf": 0.05, "mover": mv(dz=-3.4)},
            {"id": "lata2", "t": d + 0.005, "durf": 0.035, "mover": mv(dz=-0.95)}]
    return acc


def rig_acido():
    """Dos latas cortadas: sin barniz (se pica) y con barniz. Centro (0, 7.2), radio ~9,5."""
    q = RIG
    P = [cubo(q(0, 0.5, 3.0), (17.5, 5, 0.4), MAQ, "ninguna")]
    R, H, z = 2.8, 9.5, 3.2
    a0, a1 = 150, 390
    for u, interior in ((-4.4, ALU), (4.4, "dorado")):
        c = q(u, 0, z)
        fuera, dentro = media_lata(c, R, H, "rojo", interior, a0=a0, a1=a1)
        P += fuera + dentro
        P += aro((c[0], c[1], z + H * 0.45), R + 0.06, H * 0.2, "blanco", "ninguna", a0, a1, grosor=0.14)
        P += [cilindro((c[0], c[1], z + 0.15), R * 0.96, 0.3, ALU, "ninguna"),
              cilindro((c[0], c[1], z + 1.7), R - 0.45, 2.8, "naranja", "ninguna")]
    P += cartel("SIN BARNIZ", q(-4.4, -3.1, 1.7), 0.7, "rojo", "ninguna")
    P += cartel("CON BARNIZ", q(4.4, -3.1, 1.7), 0.7, "verde", "ninguna")
    c = q(-4.4, 0, z)
    r = R - 0.32
    for k, (ang, zz) in enumerate(((255, 6.9), (285, 8.6), (232, 9.6), (300, 6.6), (268, 10.4), (318, 8.9))):
        a = math.radians(ang)
        t = 0.44 + 0.07 * k
        P.append(esfera((c[0] + r * math.cos(a), c[1] + r * math.sin(a), zz), (0.75, 0.5, 0.75), "negro",
                        "aparecer", t=t))
        P.append(esfera((c[0] + (r - 0.15) * math.cos(a), c[1] + (r - 0.15) * math.sin(a), zz - 0.8),
                        (0.3, 0.3, 0.9), "naranja", "aparecer", t=t + 0.04, mudo=True))
    return P


def rig_tapa(t):
    """Pared fina junto a tapa el doble de gruesa. Centro (0, 0), radio 4,7."""
    q = RIG
    return [cubo(q(-1.7, 0, 0.5), (0.35, 0.2, 4.4), "rojo", "crecer", t=t + 0.03, mudo=True),
            cubo(q(1.5, 0, 0.5), (0.7, 0.2, 4.4), ALU, "crecer", t=t + 0.1),
            texto("PARED", q(-1.7, 0, -2.7), 0.62, MAQ, t=t + 0.03, mudo=True),
            texto("TAPA", q(1.5, 0, -2.7), 0.62, MAQ, t=t + 0.1, mudo=True)]


def rig_cierre(t):
    """El doble cierre en corte: cinco capas de metal. Centro (0.4, 0.75) en (a, b); radio ~4,4."""
    def q(a, b):
        return RIG(a, 0, b)
    P = []
    cuerpo = [(0, -2.3), (0, 2), (1.2, 2), (1.2, 0.3)]
    tapa = [(-3.0, -1), (-0.6, -1), (-0.6, 2.6), (1.8, 2.6), (1.8, -0.4), (0.6, -0.4), (0.6, 1.4)]
    for pts, col, tt in ((cuerpo, "rojo", t + 0.02), (tapa, ALU, t + 0.05)):
        for k, (a, b) in enumerate(zip(pts, pts[1:])):
            P.append(segmento(q(*a), q(*b), 0.14, col, "aparecer", tipo="cubo", t=tt + 0.008 * k, mudo=(k > 0)))
            P.append(cubo(q(*b), (0.28, 0.28, 0.28), col, "aparecer", t=tt + 0.008 * k, mudo=True))
    for k in range(5):
        P.append(texto(str(k + 1), q(-0.6 + 0.6 * k, 3.35), 0.5, MAQ, t=t + 0.1 + 0.02 * k))
    P += [texto("LATA", q(1.1, -1.7), 0.42, "rojo", t=t + 0.02, mudo=True),
          texto("TAPA", q(-2.0, -0.2), 0.42, MAQ, t=t + 0.05, mudo=True)]
    return P


# --- Escena 0: gancho. Una mano con la lata, la lupa y la rueda del coche ------------------------------
LATA0 = (-58, -98, 30)          # base de la lata (pantalla)
LUPA0 = (-56.5, -101, 57.0)


def _gancho():
    p = W(OX[Z_GANCHO])
    c = p(*LATA0)
    P = coche(p, "0")
    P += grupo("mano0", lata(c) + mano(c), c)
    L, _ = en_lupa("lupa0", p(*LUPA0), 10.5, None, rig_pelo(), (0, 0), 10.5 / 4.7, prof=0.3)
    L.append(segmento((c[0] + 2.6, c[1] + 2.2, c[2] + 9), p(LUPA0[0] - 4, LUPA0[1], LUPA0[2] - 10), 0.25, "azul", "ninguna"))
    P += grupo("lupa0", L, p(*LUPA0))
    P += manometro("man_lata", p(LATA0[0] + 1, LATA0[1] - 2, 59), 6.0, 0.4, "3 BAR", color_placa="rojo")
    P += manometro("man_rueda", p(-93, -86, 72), 6.0, 0.54, "2,2 BAR")
    return P


# --- Escena 1a: la prensa troquela discos de una chapa ----------------------------------------------------
GOLPES1 = (0.05, 0.19, 0.33, 0.47)
K1 = 5.0


def _prensa():
    p = W(OX[Z_DISCO])
    # Bobina de aluminio y chapa
    eje = p(-205, 0, 58)
    bob = [disco_y(eje, 54, 104, ALU, "ninguna"), disco_y(eje, 16, 112, MAQ, "ninguna")]
    for k in range(3):
        bob.append(cubo((eje[0], eje[1] + 52.5, eje[2]), (100, 1.5, 5), MAQ, "ninguna", rot=(0, 60 * k, 0)))
    P = grupo("bobina", bob, eje)
    P += [cubo(p(-205, 62, 34), (26, 12, 68), MAQ, "ninguna"),
          cubo(p(-205, -62, 34), (26, 12, 68), MAQ, "ninguna"),
          cubo(p(-205, 0, 4), (140, 150, 8), MAQ, "ninguna"),
          cubo(p(-100, 0, 113), (210, 100, 1.2), ALU, "ninguna"),          # la chapa entra
          cubo(p(112, 0, 113), (184, 100, 1.2), ALU, "ninguna")]           # y sale con los huecos
    for u in range(36, 200, 23):
        for v in (-36, -12, 12, 36):
            P.append(cilindro(p(u, v, 113.7), 7.4, 0.3, "negro", "ninguna"))
    P.append(cubo(p(232, 0, 62), (56, 116, 124), MAQ, "ninguna"))           # cajón de recortes
    # La prensa
    P += [cubo(p(0, 0, 50), (236, 116, 100), MAQ, "ninguna"),
          cubo(p(0, 0, 106), (176, 106, 12), ALU, "ninguna"),
          cubo(p(-100, 0, 215), (36, 80, 230), MAQ, "ninguna"),
          cubo(p(100, 0, 215), (36, 80, 230), MAQ, "ninguna"),
          cubo(p(0, 0, 368), (250, 96, 80), MAQ, "ninguna"),
          cubo(p(0, -49, 332), (250, 2, 8), "amarillo", "ninguna")]
    P += cartel("PRENSA", p(0, -49.5, 372), 20, MAQ, "ninguna")
    ram = [cubo(p(0, 0, 240), (156, 74, 70), ALU, "ninguna"),
           cilindro(p(-50, 0, 300), 7, 56, ALU, "ninguna"), cilindro(p(50, 0, 300), 7, 56, ALU, "ninguna"),
           cubo(p(0, -37.5, 240), (156, 1.5, 8), "amarillo", "ninguna")]
    for u in (-51, -17, 17, 51):
        for v in (-24, 24):
            ram.append(cilindro(p(u, v, 190), 7.4, 30, ALU, "ninguna"))
    P += grupo("prensa", ram, p(0, 0, 240))
    vol = [disco_y(p(100, -46, 368), 44, 10, ALU, "ninguna"), disco_y(p(100, -52, 368), 9, 4, MAQ, "ninguna"),
           cubo(p(100, -52, 368), (80, 2, 7), MAQ, "ninguna")]
    P += grupo("volante1", vol, p(100, -46, 368))
    # Los discos salen por delante en una cinta
    P += cinta(p, -110, 300, -98, 62, 40)
    P.append(cubo(p(-72, -86, 78), (96, 62, 44), MAQ, "ninguna"))
    discos = []
    for k in range(27):
        for v in (-107, -89):
            discos.append(cilindro(p(-140 + 16.5 * k, v, 62.6), 7.2, 1.2, ALU, "ninguna"))
    P += grupo("discos1", discos, p(0, -98, 62))
    P += operario(p, 196, -150, 180)
    # Lupa: si lo estiras de golpe, se rasga
    L, _ = en_lupa("lupa1", p(22, -110, 196), 44, 0.62, rig_rasgar(0.76), (4.4, 8.2), K1, prof=1.3)
    return P + L


def _acc_prensa():
    acc = [{"id": "bobina", "t": 0.0, "durf": 1.0, "girar": (0, 200, 0), "suave": "lineal"},
           {"id": "volante1", "t": 0.0, "durf": 1.0, "girar": (0, -1440, 0), "suave": "lineal"},
           {"id": "discos1", "t": 0.0, "durf": 1.0, "mover": mv(120), "suave": "lineal"}]
    for t in GOLPES1 + (0.61, 0.75, 0.89):
        acc += [{"id": "prensa", "t": t, "durf": 0.025, "mover": mv(dz=-60), "suave": "acelera", "sonido": "golpe",
                 "sonido_en": 1.0},
                {"id": "prensa", "t": t + 0.035, "durf": 0.07, "mover": mv(dz=60)}]
    return acc + escalar_acc(acc_rasgar(0.76), K1)


# --- Escena 1b: la máquina que estira la copa (y la lupa con los tres anillos) --------------------------------
K2 = 4.1
LUPA2 = (30, -120, 254)


def _estiradora():
    p = W(OX[Z_ANILLOS])
    P = [cubo(p(0, 0, 45), (290, 110, 90), MAQ, "ninguna"),
         cubo(p(0, -55.5, 82), (290, 1.5, 8), "amarillo", "ninguna"),
         cubo(p(-88, 8, 128), (104, 84, 76), MAQ, "ninguna"),
         cubo(p(-28, -18, 110), (16, 30, 40), ALU, "ninguna"),
         cubo(p(44, -18, 98), (96, 34, 16), ALU, "ninguna"),
         cubo(p(96, -18, 112), (30, 36, 44), MAQ, "ninguna")]
    P += cartel("ESTIRADORA", p(-88, -34.5, 144), 9, MAQ, "ninguna")
    vol = [disco_y(p(-100, -37, 118), 26, 8, ALU, "ninguna"), disco_y(p(-100, -42, 118), 6, 3, MAQ, "ninguna"),
           cubo(p(-100, -42, 118), (46, 2, 5), MAQ, "ninguna")]
    P += grupo("volante2", vol, p(-100, -37, 118))
    P += grupo("ariete", [tubo_x(p(-12, -18, 118), 3.2, 76, ALU), tubo_x(p(27, -18, 118), 3.4, 5, "azul")],
               p(-12, -18, 118))
    for k in range(3):                       # los tres anillos
        P += [cubo(p(44 + 13 * k, -18, 118), (5, 30, 26), "amarillo", "ninguna"),
              disco_y(p(44 + 13 * k, -33.2, 118), 3.6, 0.6, "negro", "ninguna")]
    # Las copas bajan por un tubo; las latas estiradas salen por la cinta
    copas = [cilindro(p(34, -18, 126 + 5.2 * k), 4.6, 3.6, ALU, "ninguna") for k in range(12)]
    P += grupo("copas2", copas, p(34, -18, 126))
    for v in (-23.5, -12.5):
        P.append(cilindro(p(34 + (5 if v < -18 else -5), v, 160), 0.7, 70, MAQ, "ninguna"))
    P += cinta(p, 110, 420, -18, 100, 14)
    P += fila("salida2", p, "cruda", -20, 400, 13, (-18,), 100)
    P.append(cubo(p(60, -18, 126), (132, 40, 60), MAQ, "ninguna"))        # tapa lo que aún no ha salido
    P += operario(p, -190, -70, 180)
    L, T = en_lupa("lupa2", p(*LUPA2), 62, None, rig_anillos(), (0, 20.6), K2, prof=1.8)
    L.append(segmento(p(LUPA2[0] + 16, LUPA2[1], LUPA2[2] - 62), p(58, -40, 124), 1.2, "azul", "ninguna"))
    return P + L, T


def _acc_estiradora():
    acc = [{"id": "volante2", "t": 0.0, "durf": 1.0, "girar": (0, -1800, 0), "suave": "lineal"},
           {"id": "salida2", "t": 0.0, "durf": 1.0, "mover": mv(130), "suave": "lineal"},
           {"id": "copas2", "t": 0.0, "durf": 1.0, "mover": mv(dz=-26), "suave": "lineal"}]
    for k in range(10):
        t = 0.02 + 0.098 * k
        acc += [{"id": "ariete", "t": t, "durf": 0.03, "mover": mv(46), "suave": "acelera"},
                {"id": "ariete", "t": t + 0.035, "durf": 0.05, "mover": mv(-46)}]
    return acc + escalar_acc(acc_anillos(), K2)


# --- Banco de control (escenas 2 y 4a) ---------------------------------------------------------------------
Z_BANCO = 86.0


def _banco(p):
    P = [cubo(p(0, 0, Z_BANCO - 3), (220, 84, 6), ALU, "ninguna"),
         cubo(p(0, 38, Z_BANCO + 12), (220, 6, 30), MAQ, "ninguna")]
    for u in (-100, 100):
        for v in (-34, 34):
            P.append(cubo(p(u, v, (Z_BANCO - 6) / 2), (8, 8, Z_BANCO - 6), MAQ, "ninguna"))
    # Una taza y una carpeta, para que se vea el tamaño
    P += [cilindro(p(36, -6, Z_BANCO + 4.8), 4.1, 9.6, "blanco", "ninguna"),
          cilindro(p(36, -6, Z_BANCO + 9.5), 3.6, 0.3, "madera", "ninguna"),
          cubo(p(41.3, -6, Z_BANCO + 5), (3.2, 1.2, 5), "blanco", "ninguna"),
          cubo(p(-44, -14, Z_BANCO + 0.4), (22, 30, 0.8), "madera", "ninguna", rot=(0, 0, 12)),
          cubo(p(-44, -14, Z_BANCO + 0.9), (19, 26, 0.3), "blanco", "ninguna", rot=(0, 0, 12))]
    P += operario(p, 78, 96, 180)
    return P


LUPA3 = (0, -34, 131.5)
K3 = 13.5 / 9.6


def _domo():
    p = W(OX[Z_DOMO])
    P = _banco(p)
    for k in range(9):                      # latas de pie al fondo del banco
        P += lata_simple(p(-36 + 8.4 * k, 22, Z_BANCO), "cerrada")
    # La lata tumbada, enseñando el fondo hundido
    c = p(0, -20, Z_BANCO + RL)
    P += [disco_y(c, RL, HL, "rojo"), disco_y((c[0], c[1] - 0.6, c[2]), RL * 1.012, HL * 0.2, "blanco"),
          disco_y((c[0], c[1] + HL / 2, c[2]), RL * 0.86, 0.5, ALU),
          disco_y((c[0], c[1] + HL / 2 + 0.2, c[2]), RL * 0.66, 0.5, MAQ),
          disco_y((c[0], c[1] + HL / 2 + 0.3, c[2]), RL * 0.3, 0.5, ALU)]
    L, T = en_lupa("lupa3", p(*LUPA3), 13.5, None, rig_domo(), (0, 10.4), K3, prof=3.4)
    L.append(segmento(p(LUPA3[0] + 3, LUPA3[1], LUPA3[2] - 13), (c[0] - 2, c[1] + HL / 2 + 0.4, c[2] + 2.6), 0.22, "azul",
                      "ninguna"))
    return P + L, T


# --- Escenas 3a y 3b: la línea (lavado, impresión, barniz interior, horno) -------------------------------------
Z_CINTA = 90.0
AVANCE = 130.0


def _linea(zona, s):
    p = W(OX[zona])
    z = Z_CINTA
    P = cinta(p, -440, 300, 0, z, 36)
    carriles = (-11, 0, 11)
    P += fila("crudas" + s, p, "cruda", -430, -152, 11.5, carriles, z)
    P += fila("pintadas" + s, p, "pintada", 22 - AVANCE, 296, 11.5, carriles, z)
    # 1) Lavado: túnel abierto con chorros
    P += [cubo(p(-225, 24, 150), (96, 6, 130), MAQ, "ninguna"),
          cubo(p(-225, 0, 214), (104, 60, 30), MAQ, "ninguna"),
          cubo(p(-272, 0, 150), (6, 54, 130), MAQ, "ninguna"), cubo(p(-178, 0, 150), (6, 54, 130), MAQ, "ninguna"),
          tubo_x(p(-225, -20, 190), 4, 92, "turquesa")]
    for k in range(7):
        P.append(cono(p(-261 + 12 * k, -6, 144), 7.5, 84, "vidrio", "ninguna", brillo=0.5))
    P += cartel("LAVADO", p(-225, -30.6, 214), 11, "azul", "ninguna")
    # 2) Impresión: carcasa cerrada con el tambor de colores
    P += [cubo(p(-65, 0, 160), (174, 64, 150), MAQ, "ninguna"),
          cubo(p(-65, -32.5, 92), (174, 1.5, 8), "amarillo", "ninguna")]
    tam = [disco_y(p(-65, -35, 150), 50, 6, ALU), disco_y(p(-65, -39, 150), 12, 4, MAQ)]
    for k in range(6):
        a = math.radians(60 * k)
        tam.append(disco_y(p(-65 + 33 * math.cos(a), -39, 150 + 33 * math.sin(a)), 10, 4, ("rojo", "amarillo", "blanco")[k % 3]))
    P += grupo("tambor" + s, tam, p(-65, -35, 150))
    P += cartel("IMPRESIÓN", p(-65, -33.2, 220), 11, "azul", "ninguna")
    # 3) Barniz interior: pistolas que rocían hacia dentro
    P += [cubo(p(45, 26, 135), (8, 8, 270), MAQ, "ninguna"), cubo(p(95, 26, 135), (8, 8, 270), MAQ, "ninguna"),
          cubo(p(70, 4, 172), (66, 56, 16), MAQ, "ninguna"),
          cilindro(p(70, 8, 198), 13, 36, "dorado", "ninguna"), cilindro(p(70, 8, 217), 13.6, 3, MAQ, "ninguna")]
    for u in (53, 64.5, 76, 87.5):
        for v in carriles:
            P += [cilindro(p(u, v, 139), 1.6, 50, ALU, "ninguna"),
                  cono(p(u, v, 108.5), 3.4, 11, "dorado", "ninguna", brillo=1.0)]
    P += cartel("BARNIZ", p(70, -24.6, 172), 9, "azul", "ninguna")
    # 4) Horno: túnel con resistencias al rojo
    P += [cubo(p(200, 26, 150), (164, 8, 124), MAQ, "ninguna"),
          cubo(p(200, 0, 216), (172, 64, 28), MAQ, "ninguna"),
          cubo(p(200, -28, 178), (164, 6, 50), MAQ, "ninguna"),
          cubo(p(121, 0, 180), (6, 60, 46), MAQ, "ninguna"), cubo(p(279, 0, 180), (6, 60, 46), MAQ, "ninguna"),
          cilindro(p(240, 10, 290), 13, 124, ALU, "ninguna"),
          luz(p(200, -6, 128), (1.0, 0.4, 0.08), 250000, 6, "ninguna")]
    for k in range(4):
        P.append(cubo(p(200, 21, 106 + 13 * k), (156, 2, 5), "naranja", "ninguna", brillo=4))
    P += cartel("HORNO", p(200, -31.6, 190), 11, "azul", "ninguna")
    P.append(cubo(p(372, 0, 170), (144, 70, 340), MAQ, "ninguna"))           # elevador hacia el llenado
    P += operario(p, -120, -130, 180) + operario(p, 250, -120, 180)
    return P


def _acc_linea(s, avance=AVANCE):
    return [{"id": "crudas" + s, "t": 0.0, "durf": 1.0, "mover": mv(avance), "suave": "lineal"},
            {"id": "pintadas" + s, "t": 0.0, "durf": 1.0, "mover": mv(avance), "suave": "lineal"},
            {"id": "tambor" + s, "t": 0.0, "durf": 1.0, "girar": (0, -400, 0), "suave": "lineal"}]


LUPA5 = (96, -70, 201)
K5 = 44 / 9.6


def _acido():
    p = W(OX[Z_ACIDO])
    L, T = en_lupa("lupa5", p(*LUPA5), 44, None, rig_acido(), (0, 7.2), K5, prof=3.2)
    return _linea(Z_ACIDO, "b") + L, T


# --- Escena 4a: la tapa, más pequeña y el doble de gruesa -----------------------------------------------------------
LUPA6 = (0, -30, 123.5)
K6 = 10.5 / 4.7
LATA6 = (0, -18, Z_BANCO)


def _tapa():
    p = W(OX[Z_TAPA])
    P = _banco(p)
    c = p(*LATA6)
    P += lata(c, tapa=False, cuello=False)
    # Mangas de tapas apiladas y tapas sueltas
    for k, v in enumerate((16, 24)):
        P += [tubo_x(p(-4, v, Z_BANCO + 2.8 + 0.01 * k), 2.7, 62, ALU)]
        for j in range(15):
            P.append(tubo_x(p(-33 + 4.2 * j, v, Z_BANCO + 2.8), 2.78, 0.5, MAQ))
    for u, v in ((-15, -24), (-22, -12), (17, -27)):
        P += tapa_lata(p(u, v, Z_BANCO), 2.6)
    P += grupo("tapa6", tapa_lata((c[0], c[1], c[2] + HL + 8), 2.6), (c[0], c[1], c[2] + HL + 8))
    hueco = []
    for s in (-1, 1):
        hueco += flecha(p(s * 7.5, -18.5, Z_BANCO + HL + 4.2), p(s * 3.0, -18.5, Z_BANCO + HL + 0.5), "amarillo", 0.22, 1.2,
                        t=0.17, mudo=(s > 0))
    P += grupo("hueco6", hueco, p(0, -18, Z_BANCO + HL))
    L, T = en_lupa("lupa6", p(*LUPA6), 10.5, 0.36, rig_tapa(0.36), (0, 0), K6, prof=0.3)
    return P + L, T


# --- Escena 4b: la máquina que hace el cuello ---------------------------------------------------------------------------
EST7 = (-16.5, -5.5, 5.5, 16.5)
PASOS7 = ((RL,), (3.0,), (3.0, 2.75), (3.0, 2.75, 2.5))
BAJA7 = 9.0


def _lata_cuello(pos, k):
    x, y, z = pos
    zh = z + 9.4
    P = [cilindro((x, y, z + 4.7), RL, 9.4, "rojo", "ninguna"),
         cilindro((x, y, z + HL * 0.45), RL * 1.015, HL * 0.2, "blanco", "ninguna")]
    radios = PASOS7[k]
    h = (HL - 9.4) / len(radios)
    P += [cilindro((x, y, zh + h * (j + 0.5)), r, h, "rojo", "ninguna") for j, r in enumerate(radios)]
    P.append(cilindro((x, y, z + HL), radios[-1] - 0.25, 0.3, "negro", "ninguna"))
    return P


def _cuello():
    p = W(OX[Z_CUELLO])
    z = Z_CINTA
    P = cinta(p, -260, 260, 0, z, 14)
    for k, u in enumerate(EST7):
        P += _lata_cuello(p(u, 0, z), k)
    for j in range(1, 20):
        P += _lata_cuello(p(EST7[0] - 11 * j, 0, z), 0)
        P += _lata_cuello(p(EST7[3] + 11 * j, 0, z), 3)
    # La máquina: carcasa grande y un cabezal con cuatro matrices que baja
    P += [cubo(p(0, 26, 225), (130, 56, 190), MAQ, "ninguna"),
          cubo(p(0, 2, 235), (130, 20, 170), MAQ, "ninguna"),
          cubo(p(0, -8.6, 152), (130, 1.2, 6), "amarillo", "ninguna"),
          cubo(p(-58, 26, 65), (12, 30, 130), MAQ, "ninguna"), cubo(p(58, 26, 65), (12, 30, 130), MAQ, "ninguna")]
    P += cartel("CUELLO", p(0, -8.8, 172), 6, MAQ, "ninguna")
    cab = [cubo(p(0, 0, 131), (52, 16, 10), ALU, "ninguna"),
           cilindro(p(-20, 0, 143), 2.2, 16, ALU, "ninguna"), cilindro(p(20, 0, 143), 2.2, 16, ALU, "ninguna")]
    for u in EST7:
        cab += [cilindro(p(u, 0, z + HL + 15), 4.4, 13, ALU, "ninguna"),
                cilindro(p(u, 0, z + HL + 9), 4.6, 1.4, "amarillo", "ninguna")]
    P += grupo("cabezal7", cab, p(0, 0, 131))
    P += grupo("tapa7", tapa_lata(p(EST7[3] + 11, 0, z + HL + 0.1), 2.6, "caer", t=0.6, mudo=True, altura_caida=14),
               p(EST7[3] + 11, 0, z + HL))
    P[-4].pop("mudo")
    return P


def _acc_cuello():
    acc = []
    for t in (0.06, 0.26, 0.44):
        acc += [{"id": "cabezal7", "t": t, "durf": 0.05, "mover": mv(dz=-BAJA7), "suave": "acelera", "sonido": "golpe",
                 "sonido_en": 1.0},
                {"id": "cabezal7", "t": t + 0.07, "durf": 0.07, "mover": mv(dz=BAJA7)}]
    return acc


# --- Escena 5: llenado y doble cierre ---------------------------------------------------------------------------------------
U8 = 62.0
LUPA8 = (U8, -22, 131.5)
K8 = 3.3
VALV8 = (-58, -47, -36, -25, -14)


def _cierre():
    p = W(OX[Z_CIERRE])
    z = Z_CINTA
    zt = z + HL
    P = cinta(p, -300, 300, 0, z, 14)
    for j in range(1, 20):
        P += lata_simple(p(VALV8[0] - 11 * j, 0, z), "pintada")
        P += lata_simple(p(U8 + 4 + 11 * j, 0, z), "cerrada")
    for u in VALV8:
        P += lata_simple(p(u, 0, z), "pintada")
        P.append(cilindro(p(u, 0, zt + 0.3), RL * 0.9, 0.5, "naranja", "aparecer", t=0.31, mudo=True))
    for u in (-3, 8, 19, 30, 41):
        P += lata_simple(p(u, 0, z), "llena")
    # Llenadora: depósito grande y una fila de válvulas
    P += [cilindro(p(-36, 34, 90), 11, 180, MAQ, "ninguna"),
          cilindro(p(-36, 30, 222), 42, 86, ALU, "ninguna"), esfera(p(-36, 30, 265), (84, 84, 36), ALU, "ninguna"),
          cilindro(p(-36, 30, 222), 42.8, 12, "naranja", "ninguna"),
          cubo(p(-36, 2, 172), (66, 22, 14), MAQ, "ninguna")]
    P += cartel("LLENADO", p(-36, -9.4, 172), 6, MAQ, "ninguna")
    for u in VALV8:
        P += [cilindro(p(u, 0, 136), 1.8, 58, ALU, "ninguna"),
              segmento(p(u, 0, 107), p(u, 0, zt), 0.9, "naranja", "crecer", t=0.24, mudo=(u != VALV8[0]), id="chorro8",
                       pivote=list(p(VALV8[2], 0, 107)))]
    # Cerradora: la lata sube a un plato, cae la tapa y dos rodillos giran alrededor
    eje = p(U8, 0, z)
    P += [cubo(p(U8, 26, 200), (70, 56, 150), MAQ, "ninguna"), cubo(p(U8, 4, 215), (70, 30, 120), MAQ, "ninguna"),
          cubo(p(U8, -11.6, 158), (70, 1.2, 6), "amarillo", "ninguna"),
          cilindro(p(U8, 0, 137), 2.2, 36, ALU, "ninguna")]
    P += cartel("CIERRE", p(U8, -11.8, 176), 6, MAQ, "ninguna")
    hero = lata(eje, tapa=False)
    hero.append(cilindro(p(U8, 0, z + 0.975 * HL), RL * 0.76, 0.3, "naranja", "ninguna"))
    P += grupo("lata8", hero, eje)
    P += grupo("tapa8", tapa_lata(p(U8, 0, zt - 0.3), RL * 0.9, "caer", t=0.38, mudo=True, altura_caida=12), eje)
    P[-4].pop("mudo")
    rod = [cilindro(p(U8, 0, zt + 9.5), 8.5, 2, ALU, "aparecer", t=0.46),
           cilindro(p(U8, 0, zt + 4.6), 2.6, 8, ALU, "aparecer", t=0.46, mudo=True)]
    for s, col in ((-1, "amarillo"), (1, "azul")):
        rod += [cilindro(p(U8 + s * 5.3, 0, zt + 0.2), 2.3, 1.8, col, "aparecer", t=0.46, mudo=True),
                cilindro(p(U8 + s * 5.3, 0, zt + 4.8), 0.7, 8, ALU, "aparecer", t=0.46, mudo=True)]
    P += grupo("rodillos8", rod, p(U8, 0, zt))
    L, T = en_lupa("lupa8", p(*LUPA8), 12.5, 0.72, rig_cierre(0.72), (0.4, 0.75), K8, prof=0.3)
    return P + L, T


# --- Escena 6: prueba final, el coche al sol ---------------------------------------------------------------------------------
LATA9 = (-86, -36, 88.6)


def _coche_sol():
    p = W(OX[Z_COCHE])
    P = coche(p, "9")
    P += lata(p(*LATA9))
    sol = p(-150, 400, 560)
    P.append(esfera(sol, 64, "amarillo", "ninguna", brillo=4))
    for k in range(8):
        a = math.radians(45 * k)
        P.append(segmento((sol[0] + 46 * math.cos(a), sol[1], sol[2] + 46 * math.sin(a)),
                          (sol[0] + 66 * math.cos(a), sol[1], sol[2] + 66 * math.sin(a)), 3.5, "amarillo", "ninguna",
                          brillo=4))
    P += manometro("man_lata9", p(-86, -78, 124), 6.5, 0.4, "7,6 BAR", color_placa="rojo")
    P += manometro("man_rueda9", p(-124, -84, 86), 6.5, 0.58, "2,4 BAR")
    P += [segmento(p(-86, -78, 117.5), p(-86, -40, 102), 0.3, "rojo", "aparecer", t=0.42, mudo=True),
          segmento(p(-122, -84, 79.5), p(-112, -72, 62), 0.3, "azul", "aparecer", t=0.6, mudo=True)]
    for k, (du, dz, tam) in enumerate(((-4.6, 10.5, 5.0), (4.4, 4.5, 3.4))):
        c = p(LATA9[0] + du, LATA9[1] - 4, LATA9[2] + dz)
        for rot in (0, 90):
            P.append(cubo(c, (tam, 0.3, tam * 0.14), "blanco", "aparecer", rot=(0, rot, 0), brillo=3,
                          t=0.8 + 0.05 * k, mudo=(rot > 0)))
    return P


# --- Escena 7: final. La mano abre la lata -------------------------------------------------------------------------------------
LATA10 = (0, -34, 92)
Z_MESA10 = 74.0


def _final():
    p = W(OX[Z_FINAL])
    z = Z_MESA10
    P = [cubo(p(0, 0, z - 2.5), (150, 84, 5), "madera", "ninguna")]
    for u in (-66, 66):
        for v in (-34, 34):
            P.append(cubo(p(u, v, (z - 5) / 2), (7, 7, z - 5), "madera", "ninguna"))
    P += lata(p(-20, 4, z)) + lata(p(-11, 12, z), color="azul")
    P += [cilindro(p(19, 6, z + 6.5), 3.6, 13, "vidrio", "ninguna"), cilindro(p(19, 6, z + 4.5), 3.3, 8.6, "naranja", "ninguna"),
          cilindro(p(34, -8, z + 0.6), 11, 1.2, "blanco", "ninguna")]
    c = p(*LATA10)
    P += lata(c, tapa=False) + mano(c)
    zt = c[2] + 0.97 * HL
    R = RL * 0.88
    P += [cilindro((c[0], c[1], zt + 0.15), R, 0.3, ALU, "ninguna"),
          cilindro((c[0], c[1], zt + 0.22), R * 0.82, 0.32, "blanco", "ninguna"),
          esfera((c[0], c[1] + R * 0.42, zt + 0.4), (R * 0.5, R * 0.66, 0.14), "negro", "aparecer", t=0.3, mudo=True)]
    piv = (c[0], c[1], zt + 0.46)
    P += grupo("anilla10", [cubo((piv[0], piv[1] + R * 0.34, piv[2]), (R * 0.36, R * 0.84, 0.16), ALU, "ninguna"),
                            cilindro(piv, R * 0.1, 0.24, MAQ, "ninguna")], piv)
    gas = []
    for k in range(9):
        a = math.radians(40 * k)
        gas.append(esfera((c[0] + 0.8 * math.cos(a), c[1] + R * 0.42 + 0.6 * math.sin(a), zt + 1.0 + 0.5 * k),
                          0.55 + 0.07 * (k % 3), "blanco", "aparecer", t=0.31 + 0.012 * k, mudo=True))
    P += grupo("gas10", gas, (c[0], c[1], zt + 1))
    return P


# --- Escenas -----------------------------------------------------------------------------------------------------------------------
P_ESTIRADORA, T2 = _estiradora()
P_DOMO, T3 = _domo()
P_ACIDO, T5 = _acido()
P_TAPA, T6 = _tapa()
P_CIERRE, T8 = _cierre()

ESCENAS = [
    {   # 0 — gancho: la lata en la mano, la lupa (pared = pelo) y luego la rueda
        "es": "Esta pared es tan fina como un pelo… y aguanta más presión que la rueda de un coche. ¿Cómo se hace una lata de refresco?",
        "en": "This wall is as thin as a hair… and it holds more pressure than a car tire. How is a soda can made?",
        "camara": cam(Z_GANCHO, LATA0[0] + 1.5, 49.5, 46, 2, 90, v=LATA0[1]),
        "camara_fin": cam(Z_GANCHO, -80, 47, 132, 6, 87, v=-78),
        "piezas": _gancho(),
        "acciones": ([{"id": f"nubes{Z_GANCHO}", "t": 0.0, "durf": 1.0, "mover": mv(-30), "suave": "lineal"},
                      {"id": "lupa0", "t": 0.33, "durf": 0.04, "quitar": True}]
                     + girar_aguja("man_lata", 0.375, 0.44) + girar_aguja("man_rueda", 0.275, 0.58)),
    },
    {   # 1a — la prensa troquela discos; de un golpe, el vaso se rasga (lupa)
        "es": "¿Cómo se hace un vaso de metal sin una sola soldadura? Con un disco de aluminio. Si lo estiras de golpe, se rasga.",
        "en": "How do you make a metal cup without a single weld? With an aluminum disc. Stretch it all at once, and it tears.",
        "corte": True,
        "camara": cam(Z_DISCO, -84, 196, 480, 70, 96, v=-20),
        "camara_fin": cam(Z_DISCO, 24, 150, 235, 40, 86, v=-70),
        "piezas": _prensa(),
        "acciones": _acc_prensa(),
        "avisos": [{"es": "¡SE RASGA!", "en": "IT TEARS!", "t": (0.8, 0.99)}],
        "etiquetas": [
            {"es": "BOBINA", "en": "COIL", "pos": _p(Z_DISCO, -205, -52, 112), "t": (0.05, 0.36), "alto": 60, "tam": 17},
            {"es": "DISCO", "en": "DISC", "pos": _p(Z_DISCO, 73.5, -107, 63.5), "t": (0.45, 0.62), "alto": 30, "tam": 12},
        ],
    },
    {   # 1b — copa baja y tres anillos
        "es": "Por eso primero es una copa baja, y luego tres anillos la estiran poco a poco: tres veces más alta, tres veces más fina.",
        "en": "So first it's a shallow cup, and then three rings stretch it little by little: three times taller, three times thinner.",
        "corte": True,
        "camara": cam(Z_ANILLOS, 30, 200, 292, 46, 95, v=-40),
        "camara_fin": cam(Z_ANILLOS, 34, 196, 268, 40, 87, v=-40),
        "piezas": P_ESTIRADORA,
        "acciones": _acc_estiradora(),
        "etiquetas": [
            {"es": "COPA", "en": "CUP", "pos": T2(-3.3, -2, 24.6), "t": (0.15, 0.31), "alto": 22, "tam": 7},
            {"es": "ANILLOS", "en": "RINGS", "pos": T2(5.4, -2, Z_RING[0] + 0.7), "t": (0.36, 0.6), "alto": 32, "tam": 7},
            {"es": "0,1 MM", "en": "0.1 MM", "pos": T2(-2.6, -2, 13), "t": (0.82, 1.0), "alto": 58, "tam": 7},
        ],
    },
    {   # 2 — el fondo hundido
        "es": "¿Por qué el fondo está hundido? Si fuera plano, el gas lo abombaría y la lata cojearía. Curvado hacia dentro, aguanta como un arco.",
        "en": "Why is the bottom pushed in? If it were flat, the gas would bulge it out and the can would wobble. Curved inward, it holds like an arch.",
        "corte": True,
        "camara": cam(Z_DOMO, 0, 121, 80, 14, 96, v=-16),
        "camara_fin": cam(Z_DOMO, 0, 120, 72, 12, 86, v=-16),
        "piezas": P_DOMO,
        "acciones": escalar_acc(acc_domo(), K3),
        "avisos": [{"es": "¡SE ABOMBA!", "en": "IT BULGES!", "t": (0.39, 0.62)}],
        "etiquetas": [{"es": "DOMO", "en": "DOME", "pos": T3(0, -1, Z_MESA + 2.2), "t": (0.76, 1.0), "alto": 9}],
    },
    {   # 3a — la línea: lavado, impresión, barniz interior y horno
        "es": "¿Y por qué no sabe a metal? Por dentro lleva un barniz invisible.",
        "en": "And why doesn't it taste like metal? Inside there's an invisible coating.",
        "corte": True,
        "camara": cam(Z_LINEA, -30, 150, 520, 190, 124),
        "camara_fin": cam(Z_LINEA, 74, 122, 150, 46, 98, v=-6),
        "piezas": _linea(Z_LINEA, "a"),
        "acciones": _acc_linea("a"),
    },
    {   # 3b — sin barniz, el ácido lo agujerea
        "es": "Sin él, el ácido del refresco acabaría agujereando el aluminio.",
        "en": "Without it, the acid in the soda would end up eating holes in the aluminum.",
        "corte": True,
        "camara": cam(Z_ACIDO, 98, 178, 200, 46, 95, v=-20),
        "camara_fin": cam(Z_ACIDO, 100, 176, 184, 42, 87, v=-20),
        "piezas": P_ACIDO,
        "acciones": _acc_linea("b", 110),
        "avisos": [{"es": "¡SE AGUJEREA!", "en": "IT EATS HOLES!", "t": (0.55, 0.98)}],
        "etiquetas": [{"es": "BARNIZ INTERIOR", "en": "INNER COATING", "pos": T5(4.4, 2.3, 12.4), "t": (0.06, 0.5),
                       "alto": 12, "tam": 5.5}],
    },
    {   # 4a — la tapa: más pequeña y el doble de gruesa
        "es": "¿Por qué la tapa es más pequeña? Porque es el doble de gruesa para aguantar la presión.",
        "en": "Why is the lid smaller? Because it's twice as thick to hold the pressure.",
        "corte": True,
        "camara": cam(Z_TAPA, 0, 114, 62, 15, 96, v=-18),
        "camara_fin": cam(Z_TAPA, 0, 114, 57, 13, 86, v=-18),
        "piezas": P_TAPA,
        "acciones": [{"id": "tapa6", "t": 0.04, "durf": 0.1, "mover": mv(dz=-7.9), "suave": "frena"},
                     {"id": "hueco6", "t": 0.35, "durf": 0.04, "quitar": True}],
        "etiquetas": [
            {"es": "ANILLA", "en": "PULL TAB", "pos": _p(Z_TAPA, 0, -18.9, Z_BANCO + HL + 0.6), "t": (0.15, 0.35), "alto": 12},
            {"es": "TAPA x2", "en": "LID x2", "pos": T6(1.5, -0.5, 2.7), "t": (0.52, 1.0), "alto": 4},
        ],
    },
    {   # 4b — el cuello
        "es": "La hacen pequeña para ahorrar metal… y por eso la lata tiene cuello.",
        "en": "They make it small to save metal… and that's why the can has a neck.",
        "corte": True,
        "camara": cam(Z_CUELLO, 2, 110, 70, 16, 97),
        "camara_fin": cam(Z_CUELLO, 12, 107, 58, 14, 86),
        "piezas": _cuello(),
        "acciones": _acc_cuello(),
        "etiquetas": [{"es": "CUELLO", "en": "NECK", "pos": _p(Z_CUELLO, EST7[3] + 11 + 2.8, -1.5, Z_CINTA + 10.8),
                       "t": (0.7, 1.0), "alto": 12}],
    },
    {   # 5 — llenado y doble cierre
        "es": "¿Y cómo se cierra sin pegamento? Llenas la lata, apoyas la tapa y dos rodillos enrollan los dos bordes juntos: cinco capas de metal apretadas.",
        "en": "And how is it sealed without glue? You fill the can, set the lid on, and two rollers curl both edges together: five layers of metal pressed tight.",
        "corte": True,
        "camara": cam(Z_CIERRE, 6, 128, 165, 36, 97),
        "camara_fin": cam(Z_CIERRE, U8, 118, 70, 13, 86, v=-6),
        "piezas": P_CIERRE,
        "acciones": [
            {"id": "chorro8", "t": 0.34, "durf": 0.03, "quitar": True},
            {"id": "rodillos8", "t": 0.48, "durf": 0.26, "girar": (0, 0, 1260), "suave": "lineal", "sonido": "paso"},
        ],
        "etiquetas": [
            {"es": "DOBLE CIERRE", "en": "DOUBLE SEAM", "pos": _p(Z_CIERRE, U8 + 2.9, -14, Z_CINTA + HL),
             "t": (0.5, 0.68), "alto": 26, "tam": 5.0},
            {"es": "5 CAPAS", "en": "5 LAYERS", "pos": T8(0.6, -1, 4.0), "t": (0.84, 1.0), "alto": 3.5},
        ],
    },
    {   # 6 — prueba final: el coche al sol
        "es": "¿Y ahora? Coche al sol: el gas aprieta el triple que una rueda… y ni se mueve.",
        "en": "And now? A car in the sun: the gas pushes three times harder than a tire… and it doesn't budge.",
        "corte": True,
        "camara": cam(Z_COCHE, -20, 170, 370, 50, 99),
        "camara_fin": cam(Z_COCHE, -98, 80, 122, 16, 87, v=-50),
        "piezas": _coche_sol(),
        "acciones": ([{"id": f"nubes{Z_COCHE}", "t": 0.0, "durf": 1.0, "mover": mv(-30), "suave": "lineal"}]
                     + girar_aguja("man_lata9", 0.95, 0.45, 0.14) + girar_aguja("man_rueda9", 0.3, 0.63)),
    },
    {   # 7 — final: la mano abre la lata (sin confeti)
        "es": "¡Así se hace una lata de refresco! ¿Qué hacemos mañana?",
        "en": "That's how a soda can is made! What do we make tomorrow?",
        "final": True,
        "celebrar": False,
        "corte": True,
        "camara": cam(Z_FINAL, 2, 99, 50, 9, 80, v=LATA10[1]),
        "deriva": 18,
        "piezas": _final(),
        "acciones": [
            {"id": f"nubes{Z_FINAL}", "t": 0.0, "durf": 1.0, "mover": mv(-30), "suave": "lineal"},
            {"id": "anilla10", "t": 0.24, "durf": 0.08, "girar": (-55, 0, 0), "suave": "atras"},
            {"id": "gas10", "t": 0.32, "durf": 0.3, "mover": mv(dz=7), "suave": "frena"},
            {"id": "gas10", "t": 0.63, "durf": 0.08, "quitar": True},
        ],
        "sonidos": [{"tipo": "susurro", "t": 0.26}],
        "cierre": dict(TITULO),
    },
]
