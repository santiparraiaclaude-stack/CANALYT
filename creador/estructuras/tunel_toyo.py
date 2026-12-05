"""¿Cómo se hace un túnel en la montaña? (inspirado en el Túnel del Toyo, Colombia)

Historia de problema -> solución. Maqueta estilizada con cuatro "decorados"
separados en el eje X (cada uno lejos del otro para que no se vean entre sí):

  x = 0     la montaña entera, cortada por la mitad (gancho y final)
  x = 250   bloque de roca A: el túnel sin soporte que se derrumba
  x = 500   bloque de roca B: perforación, ventilación, sostenimiento y agua
  x = 750   los dos tubos vistos desde arriba sin techo (incendio y rescate)

Todo lo cortado deja la roca en y <= 0 y la cara de corte mira a +Y, hacia la
cámara (el sol entra por ese lado y alumbra el interior del túnel).

Guion aprobado (voz · aviso · etiquetas):

 1. Gancho. "Perforas casi 10 kilómetros dentro de los Andes, con 900 metros de
    montaña encima. ¿Cómo evitas que la montaña te aplaste?"
    Título: ¿CÓMO SE HACE UN TÚNEL EN LA MONTAÑA? Etiquetas: 9,7 KM, 888 M.
 2. Intento ingenuo. "Fácil: excavas un hueco y sigues derecho. Pero la roca,
    apretada por todo ese peso, empuja hacia adentro... y el techo se viene
    abajo. Adiós." Aviso: ¡SE DERRUMBA! Etiqueta: PRESIÓN DE LA ROCA.
 3. Perforación y voladura. "Así que avanzas a golpes. Una máquina con brazos,
    el jumbo, abre decenas de agujeros en la roca. Los llenas de explosivo...
    ¡y bum! Avanzas unos metros." Aviso: ¡FUEGO! Etiquetas: JUMBO, 3–5 M.
 4. Gases. "Pero la explosión llena el túnel de polvo y gases tóxicos. Entonces
    cuelgas una manga gigante con un ventilador que sopla aire fresco hasta el
    frente." Aviso: ¡GASES! Etiqueta: MANGA DE VENTILACIÓN.
 5. Sostenimiento. "Y la roca recién abierta empieza a soltarse. Rápido: le
    lanzas concreto con fibras de acero y la coses con pernos largos. Ahora la
    roca se sostiene a sí misma." Aviso: ¡SE SUELTA!
    Etiquetas: CONCRETO LANZADO, PERNOS.
 6. Falla. "Pero cerca de una falla, la roca aprieta tanto que el túnel se
    cierra poco a poco. Le pones arcos de acero y mides cada día cuánto se
    mueve." Aviso: ¡SE CIERRA! Etiquetas: FALLA, ARCOS DE ACERO.
 7. Agua. "Y de las grietas brota agua. Cubres la roca con una lámina
    impermeable, pones tubos de drenaje abajo y encima vacías el revestimiento
    final de concreto." Aviso: ¡AGUA!
    Etiquetas: IMPERMEABILIZACIÓN, DRENAJE, REVESTIMIENTO.
 8. Seguridad. "Último problema: ¿y si hay un incendio en la mitad? Excavas un
    túnel paralelo de rescate, conectado cada 400 metros, y ventiladores que
    limpian el aire solos." Aviso: ¡INCENDIO!
    Etiquetas: GALERÍA DE RESCATE, CADA 400 M, VENTILADORES.
 9. Final. "¡Bien! Has construido el Túnel del Toyo. ¿Qué construimos mañana?"
    Etiqueta: TÚNEL DEL TOYO · 9,7 KM (en pantalla con «–»: la fuente del canal
    no tiene el punto medio y salía un cuadro vacío).

Datos (verificados por el investigador): túnel principal de unos 9,7 km bajo
la cordillera Occidental (Antioquia), hasta ~888 m de roca encima, avance por
perforación y voladura de 3 a 5 m por pega, galería de rescate paralela con
conexiones cada ~400 m y ventilación con ventiladores de chorro.

Trucos de esta escena:
 - El túnel cortado es una media herradura hecha de tablones a lo largo de X
   (función _arco); cada capa (roca, concreto lanzado, lámina, revestimiento)
   es otro anillo de tablones con otro radio.
 - El tramo que se vuela es un "tapón" de roca que se quita de golpe.
 - En el final el tapón que tapaba el túnel de la montaña desaparece y pasan
   los autos por dentro, a la vista.
"""
import math
import random

from piezas import (arbol, auto, camion, cilindro, con, cono, cubo, esfera, grupo,
                    nube, segmento, COLORES_AUTO)

TITULO = {"es": "¿CÓMO SE HACE UN\nTÚNEL EN LA\nMONTAÑA?"}
CAMARA = {"lente": 24}

rnd = random.Random(23)

# --- Medidas -----------------------------------------------------------------------
# Montaña (x = 0)
CAPAS = [  # ancho en x, fondo en y (desde y = 0 hacia -y)
    (52, 40), (46, 36), (40, 32), (34, 28), (28, 24), (22, 20), (15, 15), (8, 10)]
H_CAPA = 3.2
PORTAL = 26.0                # bocas del túnel en x = ±26
T_ALTO, T_FONDO = 2.4, 2.6   # túnel de la montaña: z 0..2.4, y -2.6..0
CUMBRE = H_CAPA * len(CAPAS)

# Bloques de roca (x = 250 y x = 500)
XA, XB, XC = 250.0, 500.0, 750.0
U0, U1 = -24.0, 14.0         # el bloque va de x0+U0 a x0+U1
ZP, ZS, R = 2.0, 4.0, 5.0    # piso, arranque del arco y radio del túnel
ZC = ZS + R                  # clave (techo) del túnel
TOPE = 17.0                  # parte de arriba del bloque
FONDO = 12.0                 # el bloque va de y = -12 a y = 0
FRENTE = 0.0                 # frente de excavación (u) antes de la voladura
AVANCE = 4.0                 # metros que avanza la voladura

# Dos tubos (x = 750)
PASOS = [-16, -8, 0, 8, 16]  # galerías de conexión (u)
YG = 5.8                     # eje de la galería de rescate


# --- Ayudas ----------------------------------------------------------------------
def _arco(x0, u0, u1, r_in, r_out, color, anim="ninguna", n=6, pared=True, **extra):
    """Media herradura (y <= 0) de tablones a lo largo de X, entre dos radios.

    Devuelve la lista de tablones de la pared al techo (pared primero)."""
    p = []
    L = u1 - u0
    xc = x0 + (u0 + u1) / 2
    if pared:
        p.append(cubo((xc, -(r_in + r_out) / 2, (ZP + ZS) / 2), (L, r_out - r_in, ZS - ZP + 0.05),
                      color, anim, **extra))
    rm = (r_in + r_out) / 2
    paso = 90.0 / n
    cuerda = 2 * r_out * math.sin(math.radians(paso / 2)) + 0.12
    for i in range(n):
        fm = math.radians(paso * (i + 0.5))
        p.append(cubo((xc, -rm * math.cos(fm), ZS + rm * math.sin(fm)), (L, cuerda, r_out - r_in),
                      color, anim, (90 - math.degrees(fm), 0, 0), **extra))
    return p


def _flecha(base, punta, color="rojo", grosor=0.18, **extra):
    """Flecha de base a punta (cilindro + cono)."""
    dx, dy, dz = (punta[i] - base[i] for i in range(3))
    largo = math.sqrt(dx * dx + dy * dy + dz * dz)
    k = max(0.0, (largo - grosor * 3.2) / largo)
    medio = tuple(base[i] + (punta[i] - base[i]) * k for i in range(3))
    cuerpo = segmento(base, medio, grosor, color, "aparecer", **extra)
    cab = segmento(medio, punta, grosor * 2.6, color, "aparecer", **extra)
    cab["tipo"] = "cono"
    return [cuerpo, cab]


def _persona(pos, color="azul", anim="aparecer", **extra):
    x, y, z = pos
    return [cilindro((x, y, z + 0.32), 0.14, 0.64, color, anim, **extra),
            esfera((x, y, z + 0.78), 0.3, "piel", anim, **extra)]


def _jumbo(x, y, z):
    """Jumbo de perforación con tres brazos, mirando a +X."""
    p = [cubo((x, y, z + 0.9), (4.6, 2.4, 1.1), "amarillo", "ninguna"),
         cubo((x - 1.4, y, z + 2.0), (1.4, 1.6, 1.2), "vidrio", "ninguna"),
         cubo((x - 1.4, y, z + 2.65), (1.6, 1.8, 0.12), "amarillo", "ninguna")]
    for dx in (-1.5, 1.5):
        for dy in (-1.0, 1.0):
            p.append(cilindro((x + dx, y + dy, z + 0.45), 0.45, 0.35, "negro", "ninguna", rot=(90, 0, 0)))
    brazos = []
    for (by, bz), (py, pz) in (((-0.6, 1.6), (-0.9, 2.2)), ((0.6, 1.6), (1.2, 3.0)), ((0.0, 1.8), (0.0, 4.4))):
        a = (x + 2.0, y + by, z + bz)
        b = (x + 4.6, y + py, z + pz)
        brazos.append(segmento(a, b, 0.17, "amarillo", "ninguna", tipo="cubo"))
        brazos.append(segmento(b, (b[0] + 1.1, b[1], b[2]), 0.07, "acero", "ninguna"))
    return p, brazos


def _cargadora(x, y, z, rumbo_x=1):
    s = rumbo_x
    return [cubo((x, y, z + 0.8), (3.0, 1.8, 1.0), "naranja", "ninguna"),
            cubo((x - s * 0.7, y, z + 1.8), (1.2, 1.4, 1.0), "vidrio", "ninguna"),
            cubo((x + s * 2.0, y, z + 0.55), (0.6, 2.2, 0.9), "acero", "ninguna"),
            cilindro((x - 0.9, y - 0.9, z + 0.5), 0.5, 0.3, "negro", "ninguna", rot=(90, 0, 0)),
            cilindro((x + 0.9, y - 0.9, z + 0.5), 0.5, 0.3, "negro", "ninguna", rot=(90, 0, 0)),
            cilindro((x - 0.9, y + 0.9, z + 0.5), 0.5, 0.3, "negro", "ninguna", rot=(90, 0, 0)),
            cilindro((x + 0.9, y + 0.9, z + 0.5), 0.5, 0.3, "negro", "ninguna", rot=(90, 0, 0))]


# --- Escenario: la montaña --------------------------------------------------------
def _montana():
    p = []
    cuerpo = ["roca", "arena", "roca", "madera", "roca", "arena", "roca", "roca"]
    tapa = ["pasto", "pasto", "pasto", "pasto_osc", "pasto_osc", "acero", "acero", "blanco"]
    for k, (w, d) in enumerate(CAPAS):
        z0 = k * H_CAPA
        if k == 0:   # la capa del túnel deja un hueco (tapado hasta el final)
            p.append(cubo((0, -(d + T_FONDO) / 2, z0 + H_CAPA / 2), (w, d - T_FONDO, H_CAPA),
                          cuerpo[k], "ninguna"))
            p.append(cubo((0, -T_FONDO / 2, (T_ALTO + H_CAPA) / 2), (w, T_FONDO, H_CAPA - T_ALTO),
                          cuerpo[k], "ninguna"))
        else:
            p.append(cubo((0, -d / 2, z0 + H_CAPA / 2), (w, d, H_CAPA), cuerpo[k], "ninguna"))
        p.append(cubo((0, -d / 2, z0 + H_CAPA + 0.08), (w, d, 0.16), tapa[k], "ninguna"))
    p.append(cono((0, -5, CUMBRE + 1.6), 4.6, 3.2, "blanco", "ninguna"))
    # Portales de concreto
    for s in (-1, 1):
        x = s * (PORTAL + 0.3)
        p += [cubo((x, -T_FONDO - 0.2, 1.0), (0.6, 0.4, 2.0), "concreto", "ninguna"),
              cubo((x, -T_FONDO / 2, T_ALTO + 0.3), (0.6, T_FONDO + 0.6, 0.6), "concreto", "ninguna")]
    # Cordillera de fondo
    for x, y, r, h, c in ((-70, -60, 26, 30, "pasto_osc"), (-30, -85, 30, 40, "roca"),
                          (20, -75, 28, 36, "pasto_osc"), (62, -62, 24, 28, "roca"),
                          (95, -90, 30, 38, "pasto_osc"), (-105, -95, 32, 34, "roca"),
                          (0, -120, 40, 52, "roca"), (-55, -130, 34, 44, "pasto_osc"),
                          (60, -130, 36, 46, "pasto_osc")):
        p.append(cono((x, y, h / 2), r, h, c, "ninguna"))
        p.append(cono((x, y, h * 0.86), r * 0.28, h * 0.28 + 0.1, "blanco", "ninguna"))
    # Carretera que llega a las bocas
    p.append(cubo((-PORTAL - 86, -1.3, 0.03), (172, 3.0, 0.06), "asfalto", "ninguna"))
    p.append(cubo((PORTAL + 86, -1.3, 0.03), (172, 3.0, 0.06), "asfalto", "ninguna"))
    x = PORTAL + 2
    while x < 120:
        for s in (-1, 1):
            p.append(cubo((s * x, -1.3, 0.07), (0.9, 0.12, 0.02), "amarillo", "ninguna"))
        x += 2.2
    # Carretera del valle, en primer plano
    p.append(cubo((0, 16, 0.03), (900, 3.0, 0.06), "asfalto", "ninguna"))
    for _ in range(40):
        ax, ay = rnd.uniform(-90, 90), rnd.uniform(3, 40)
        if 13 < ay < 19 or (abs(ax) < 40 and ay < 30):
            continue
        p += arbol((ax, ay, 0), rnd.uniform(1.0, 2.0))
    for _ in range(18):
        ax = rnd.choice((-1, 1)) * rnd.uniform(PORTAL + 3, 70)
        ay = rnd.uniform(-30, -3)
        p += arbol((ax, ay, 0), rnd.uniform(1.2, 2.2))
    return p


def _trafico_valle():
    p = []
    for gid, y, rumbo, x0, x1 in (("valle_a", 15.3, 0, -420, 60), ("valle_b", 16.7, 180, -60, 420)):
        fila, x, k = [], x0, 0
        while x < x1:
            if k % 4 == 2:
                fila += camion((x, y, 0.06), "blanco", rumbo, "ninguna", 1.1)
            else:
                fila += auto((x, y, 0.06), COLORES_AUTO[(k * 3 + rumbo) % 10], rumbo, "ninguna", 1.2)
            x += rnd.uniform(7, 15)
            k += 1
        p += grupo(gid, fila, (0, 0, 0))
    return p


def _tapon_montana():
    """Roca que tapa el túnel de la montaña hasta el final, con la ruta punteada."""
    p = grupo("tapon_m", [cubo((0, -T_FONDO / 2, T_ALTO / 2), (2 * PORTAL, T_FONDO, T_ALTO), "roca", "ninguna")],
              (0, -1, 0.8))
    return p


# --- Escenario: bloques de roca ---------------------------------------------------
def _bloque(x0, tapar_frente):
    """Bloque de roca cortado por la mitad con el túnel en media herradura."""
    L = U1 - U0
    xc = x0 + (U0 + U1) / 2
    p = [cubo((xc, -FONDO / 2, ZP / 2), (L, FONDO, ZP), "roca", "ninguna"),
         cubo((xc, -(FONDO + R) / 2, (ZP + TOPE) / 2), (L, FONDO - R, TOPE - ZP), "roca", "ninguna"),
         cubo((xc, -R / 2, (ZC + TOPE) / 2), (L, R, TOPE - ZC), "roca", "ninguna"),
         cubo((xc, -FONDO / 2, TOPE + 0.1), (L, FONDO, 0.2), "pasto", "ninguna")]
    p += _arco(x0, U0, U1, R, R + 3.5, "roca", pared=False)
    if tapar_frente:   # roca más allá del tramo que se volará
        u = FRENTE + AVANCE
        p.append(cubo((x0 + (u + U1) / 2, -R / 2, (ZP + ZC) / 2), (U1 - u, R, ZC - ZP), "roca", "ninguna"))
    # Vetas en la cara de corte
    for (u, z, ang, lar, c) in ((-18, 13.0, 8, 12, "madera"), (-4, 14.5, -6, 14, "arena"),
                                (8, 12.0, 10, 9, "madera"), (-10, 1.0, -3, 18, "arena"),
                                (6, 0.9, 4, 12, "madera")):
        p.append(cubo((x0 + u, 0.03, z), (lar, 0.06, 0.35), c, "ninguna", (0, ang, 0)))
    for k, (u, y) in enumerate(((-20, -6), (-8, -3), (6, -9), (11, -4))):
        p += arbol((x0 + u, y, TOPE + 0.2), 1.6 + 0.3 * (k % 2))
    # Montañas de fondo y nubes propias
    for dx, dy, r, h in ((-30, -60, 30, 40), (25, -70, 34, 48), (70, -55, 26, 30)):
        p.append(cono((x0 + dx, dy, h / 2), r, h, "pasto_osc", "ninguna"))
        p.append(cono((x0 + dx, dy, h * 0.86), r * 0.28, h * 0.28 + 0.1, "blanco", "ninguna"))
    return p


def _nubes():
    p = []
    for x0 in (0, XA, XB, XC):
        p += nube((x0 - 30, -30, 34), 2.2) + nube((x0 + 10, -45, 40), 2.6) + nube((x0 + 45, -25, 30), 1.8)
    return grupo("nubes", p, (0, 0, 0))


# --- Escenario: los dos tubos -----------------------------------------------------
def _tubos():
    x0 = XC
    h = 2.6
    L = 60
    p = [cubo((x0, -4.5, h / 2), (L, 5, h), "roca", "ninguna"),
         cubo((x0, 8.3, h / 2), (L, 3.4, h), "roca", "ninguna"),
         cubo((x0, 0, 0.05), (L, 4, 0.1), "asfalto", "ninguna"),
         cubo((x0, YG, 0.05), (L, 1.6, 0.1), "concreto", "ninguna")]
    # Pilar entre tubos, cortado por las galerías de conexión
    bordes = [-L / 2] + [b for u in PASOS for b in (u - 0.7, u + 0.7)] + [L / 2]
    for a, b in zip(bordes[::2], bordes[1::2]):
        p.append(cubo((x0 + (a + b) / 2, 3.5, h / 2), (b - a, 3.0, h), "roca", "ninguna"))
    for u in PASOS:
        p.append(cubo((x0 + u, 3.5, 0.05), (1.4, 3.0, 0.1), "concreto", "ninguna"))
    u = -L / 2 + 1
    while u < L / 2:
        p.append(cubo((x0 + u, 0, 0.11), (0.9, 0.12, 0.02), "amarillo", "ninguna"))
        u += 2.2
    # Vetas en el corte de arriba
    for (u, y, lar) in ((-20, -4, 10), (5, -5.5, 14), (18, 8.5, 9), (-10, 8, 12)):
        p.append(cubo((x0 + u, y, h + 0.01), (lar, 0.3, 0.04), "madera", "ninguna"))
    # Montañas alrededor
    for dx, dy, r, hh in ((-50, -60, 26, 30), (60, -65, 30, 36), (-70, 90, 28, 32), (65, 95, 24, 28)):
        p.append(cono((x0 + dx, dy, hh / 2), r, hh, "pasto_osc", "ninguna"))
        p.append(cono((x0 + dx, dy, hh * 0.86), r * 0.28, hh * 0.28 + 0.1, "blanco", "ninguna"))
    # Autos detenidos detrás del incendio
    for k, u in enumerate((-21, -17.5, -14, -10.5)):
        p += auto((x0 + u, -1, 0.1), COLORES_AUTO[(k * 3 + 1) % 10], 0, "ninguna", 1.3)
    p += auto((x0 - 4, 1, 0.1), "verde", 180, "ninguna", 1.3)
    return p


ESCENARIO = ([cubo((0, 0, -0.5), (3000, 3000, 1), "pasto", "ninguna")]
             + _montana() + _trafico_valle() + _tapon_montana()
             + _bloque(XA, tapar_frente=False) + _bloque(XB, tapar_frente=True)
             + _tubos() + _nubes())


# --- Escena 1: la ruta ------------------------------------------------------------
def _ruta():
    p = []
    x = -PORTAL + 0.4
    k = 0
    while x < PORTAL - 0.8:
        p.append(cubo((x + 0.6, 0.06, T_ALTO / 2), (1.2, 0.08, 0.4), "amarillo", "aparecer",
                      t=0.05 + 0.3 * k / 26, mudo=k % 4 != 0))
        x += 2.0
        k += 1
    # Cota vertical de la cumbre al túnel
    p += [segmento((0, 0.4, T_ALTO + 0.1), (0, 0.4, CUMBRE + 2.8), 0.1, "blanco", "crecer", t=0.58),
          cubo((0, 0.4, CUMBRE + 2.8), (1.6, 0.15, 0.15), "blanco", "aparecer", t=0.62, mudo=True),
          cubo((0, 0.4, T_ALTO + 0.1), (1.6, 0.15, 0.15), "blanco", "aparecer", t=0.62, mudo=True)]
    return grupo("ruta", p, (0, 0, 0.8))


# --- Escena 2: el túnel sin soporte (bloque A) -------------------------------------
def _derrumbe():
    x0 = XA
    p = []
    # Excavadora que entra cavando
    exc = [cubo((x0 - 30, -2.5, ZP + 0.4), (3.2, 2.4, 0.8), "negro", "ninguna"),
           cubo((x0 - 30, -2.5, ZP + 1.25), (2.6, 2.0, 0.9), "amarillo", "ninguna"),
           cubo((x0 - 30.6, -2.0, ZP + 2.15), (1.1, 1.0, 0.9), "vidrio", "ninguna"),
           segmento((x0 - 29.2, -2.9, ZP + 1.6), (x0 - 27.2, -2.9, ZP + 3.6), 0.22, "amarillo", "ninguna", tipo="cubo"),
           segmento((x0 - 27.2, -2.9, ZP + 3.6), (x0 - 25.9, -2.9, ZP + 1.4), 0.18, "amarillo", "ninguna", tipo="cubo"),
           cubo((x0 - 25.8, -2.9, ZP + 0.9), (0.8, 1.0, 0.7), "acero", "ninguna")]
    p += grupo("excavadora", exc, (x0 - 30, -2.5, ZP))
    # Tierra que va sacando
    p += [cubo((x0 - 27 + rnd.uniform(-2, 2), -3 + rnd.uniform(-1, 1), ZP + 0.25), (0.7, 0.7, 0.5),
               "madera", "caer", (0, 0, rnd.uniform(0, 90)), altura_caida=2, mudo=True,
               t=0.1 + 0.2 * k / 6) for k in range(6)]
    # Flechas de presión: desde arriba, por detrás y desde abajo
    fl = []
    for u in (-18, -12, -6):
        fl += _flecha((x0 + u, 0.25, ZC + 4.6), (x0 + u, 0.25, ZC + 1.3), mudo=u != -12)
    for u in (-15, -9):
        fl += _flecha((x0 + u, 0.25, ZC + 2.8), (x0 + u + 0.01, -1.6, ZC + 0.4), mudo=True)
    fl += _flecha((x0 + U0 - 0.3, -R - 3.0, ZS + 4.5), (x0 + U0 - 0.3, -R + 0.6, ZS + 1.2), mudo=True)
    fl += _flecha((x0 + U0 - 0.3, -R - 3.2, ZP + 1.0), (x0 + U0 - 0.3, -R + 0.8, ZP + 1.0), mudo=True)
    p += grupo("presion", [dict(f, t=0.36 + 0.12 * (k // 2) / 7) for k, f in enumerate(fl)], (x0 - 10, 0, ZC))
    # Grietas en la cara de corte y en la boca
    grietas = []
    for (u, z, ang, lar) in ((-17, ZC + 0.8, 70, 1.8), (-13, ZC + 1.2, 110, 2.4), (-8, ZC + 0.7, 60, 1.6),
                             (-4, ZC + 1.0, 120, 2.0), (-15, ZC + 2.4, 20, 1.6), (-6, ZC + 2.2, 160, 1.4)):
        grietas.append(cubo((x0 + u, 0.08, z), (lar, 0.08, 0.14), "negro", "aparecer", (0, ang, 0),
                            t=0.6 + 0.08 * rnd.random(), mudo=True))
    p += grietas
    # El techo: un tramo de roca que se suelta
    techo = _arco(x0, -20, -2, R, R + 1.4, "roca", n=6, pared=False)[2:]
    techo += [cubo((x0 - 11, -R / 2, ZC + 0.7), (18, R, 1.4), "roca", "ninguna")]
    p += grupo("techo_a", techo, (x0 - 11, -2.5, ZC))
    # Bloques que caen y tapan el hueco
    p += [cubo((x0 - 20 + 2.3 * k + rnd.uniform(-0.4, 0.4), -2.5 + rnd.uniform(-1.5, 1.5),
                ZP + 0.8 + rnd.uniform(0, 0.6)), (1.6, 1.6, 1.5), "roca", "caer",
               (rnd.uniform(-20, 20), rnd.uniform(-20, 20), rnd.uniform(0, 90)),
               altura_caida=5, t=0.74 + 0.08 * k / 8, mudo=k % 3 != 0) for k in range(9)]
    return p


# --- Escena 3: perforación y voladura (bloque B) ------------------------------------
def _voladura():
    x0 = XB
    p = []
    cuerpo, brazos = _jumbo(x0 - 6.8, -2.6, ZP)
    p += grupo("jumbo", cuerpo, (x0 - 6.8, -2.6, ZP))
    p += grupo("brazos", brazos, (x0 - 6.8, -2.6, ZP))
    # Tapón: el tramo que se va a volar
    p += grupo("tapon_b", [cubo((x0 + FRENTE + AVANCE / 2, -R / 2, (ZP + ZC) / 2), (AVANCE, R, ZC - ZP),
                                "roca", "ninguna")], (x0 + FRENTE + 2, -2.5, ZS))
    # Agujeros en el frente (cuadrícula dentro de la media herradura)
    hoyos, cargas = [], []
    pts = []
    for z in (2.7, 3.7, 4.7, 5.7, 6.7, 7.7, 8.5):
        for y in (-4.3, -3.3, -2.3, -1.3, -0.4):
            if z > ZS and (y * y + (z - ZS) ** 2) > (R - 0.5) ** 2:
                continue
            pts.append((y, z))
    pts.sort(key=lambda q: (abs(q[0] + 2.4) + abs(q[1] - 5.5)))
    for k, (y, z) in enumerate(pts):
        hoyos.append(cilindro((x0 + FRENTE - 0.02, y, z), 0.12, 0.08, "negro", "aparecer", (0, 90, 0),
                              t=0.17 + 0.28 * k / len(pts), mudo=k % 5 != 0))
        cargas.append(cilindro((x0 + FRENTE - 0.06, y, z), 0.09, 0.12, "rojo", "aparecer", (0, 90, 0),
                               t=0.50 + 0.12 * k / len(pts), mudo=True))
    p += grupo("hoyos", hoyos + cargas, (x0 + FRENTE, -2.5, 5))
    # Fogonazo
    fog = []
    for k in range(9):
        d = rnd.uniform(1.8, 3.2)
        fog.append(esfera((x0 + FRENTE + rnd.uniform(-1.5, 2.5), -2.5 + rnd.uniform(-2, 1.5),
                           5 + rnd.uniform(-2, 2.5)), d, rnd.choice(("amarillo", "naranja", "blanco")),
                          "aparecer", t=0.71, mudo=True))
    p += grupo("fogonazo", fog, (x0 + FRENTE + 1, -2.5, 5))
    # Escombro en el piso
    esc = [cubo((x0 + FRENTE + rnd.uniform(-3.5, 3.8), -2.5 + rnd.uniform(-2.2, 2.0), ZP + 0.3),
                (rnd.uniform(0.6, 1.3),) * 2 + (rnd.uniform(0.5, 0.9),), "roca", "caer",
                (rnd.uniform(-20, 20), rnd.uniform(-20, 20), rnd.uniform(0, 90)),
                altura_caida=3, t=0.73 + 0.04 * rnd.random(), mudo=k % 6 != 0) for k in range(16)]
    p += grupo("escombro", esc, (x0, -2.5, ZP))
    # Cargadora que saca el escombro
    p += grupo("cargadora", _cargadora(x0 - 20, -2.6, ZP), (x0 - 20, -2.6, ZP))
    # Regla de avance
    p += [segmento((x0 + FRENTE, -0.3, ZP + 0.05), (x0 + FRENTE + AVANCE, -0.3, ZP + 0.05), 0.07, "blanco",
                   "aparecer", tipo="cubo", t=0.86),
          cubo((x0 + FRENTE, -0.3, ZP + 0.3), (0.1, 0.1, 0.6), "blanco", "aparecer", t=0.86, mudo=True),
          cubo((x0 + FRENTE + AVANCE, -0.3, ZP + 0.3), (0.1, 0.1, 0.6), "blanco", "aparecer", t=0.86, mudo=True)]
    return p


def _acc_voladura():
    a = []
    # Los brazos taladran: adelante y atrás
    for k in range(5):
        t = 0.17 + 0.055 * k
        a.append({"id": "brazos", "t": t, "durf": 0.025, "mover": (0.45, 0, 0), "sonido": "paso" if k % 2 == 0 else None})
        a.append({"id": "brazos", "t": t + 0.027, "durf": 0.025, "mover": (-0.45, 0, 0)})
    a += [
        {"id": "jumbo", "t": 0.48, "durf": 0.18, "mover": (-9, 0, 0)},
        {"id": "brazos", "t": 0.48, "durf": 0.18, "mover": (-9, 0, 0)},
        {"id": "tapon_b", "t": 0.71, "dur": 0.08, "quitar": True, "sonido": "crash"},
        {"id": "hoyos", "t": 0.71, "dur": 0.05, "quitar": True},
        {"id": "fogonazo", "t": 0.71, "durf": 0.06, "escala": 1.6, "suave": "frena"},
        {"id": "fogonazo", "t": 0.77, "durf": 0.06, "quitar": True},
        {"id": "cargadora", "t": 0.80, "durf": 0.1, "mover": (17.5, 0, 0), "suave": "frena"},
        {"id": "cargadora", "t": 0.92, "durf": 0.08, "mover": (-16, 0, 0)},
        {"id": "escombro", "t": 0.92, "durf": 0.08, "mover": (-16, 0, 0)},
    ]
    for x in a:
        if "sonido" in x and x["sonido"] is None:
            del x["sonido"]
    return a


# --- Escena 4: gases y ventilación ---------------------------------------------------
def _ventilacion():
    x0 = XB
    p = []
    gas = []
    for k in range(22):
        u = rnd.uniform(-20, 3.5)
        d = rnd.uniform(2.2, 3.4)
        gas.append(esfera((x0 + u, -2.4 + rnd.uniform(-1.6, 1.4), 4.5 + rnd.uniform(-1.6, 2.8)),
                          (d * 1.3, d, d * 0.9), rnd.choice(("acero", "acero", "concreto", "negro")),
                          "aparecer", t=0.02 + 0.12 * (u + 20) / 24, mudo=k % 7 != 0))
    p += grupo("gases", gas, (x0 - 8, -2.5, 5))
    # Ventilador en la boca y manga por el techo
    v = [cubo((x0 + U0 - 2.2, -2.6, ZP + 0.6), (1.6, 1.4, 1.2), "acero", "subir", t=0.36),
         cilindro((x0 + U0 - 2.2, -2.6, ZP + 2.2), 1.0, 2.4, "azul", "aparecer", (0, 90, 0), t=0.38)]
    p += grupo("aspas", [cubo((x0 + U0 - 3.45, -2.6, ZP + 2.2), (0.1, 1.8, 0.3), "blanco", "aparecer", t=0.4, mudo=True),
                         cubo((x0 + U0 - 3.45, -2.6, ZP + 2.2), (0.1, 0.3, 1.8), "blanco", "aparecer", t=0.4, mudo=True)],
               (x0 + U0 - 3.45, -2.6, ZP + 2.2))
    v.append(segmento((x0 + U0 - 1.0, -2.6, ZP + 2.2), (x0 + U0 + 0.5, -1.6, 7.9), 0.5, "amarillo", "aparecer", t=0.42))
    n = 12
    largo = (FRENTE + AVANCE - 1.5 - (U0 + 0.5)) / n
    for k in range(n):
        u = U0 + 0.5 + k * largo
        v.append(cilindro((x0 + u + largo / 2, -1.6, 7.9), 0.5, largo + 0.04, "amarillo", "aparecer", (0, 90, 0),
                          t=0.44 + 0.2 * k / n, mudo=k % 3 != 0))
    p += grupo("ventilador", v, (x0 - 10, -2, 6))
    # Aire fresco: flechas azules que salen de la manga hacia el frente
    aire = []
    for k, (u, y, z) in enumerate(((-18, -1.6, 6.9), (-11, -1.6, 6.9), (-4, -1.6, 6.9),
                                   (1.2, -2.0, 6.0), (1.2, -2.8, 4.2), (1.2, -2.0, 3.0))):
        aire += _flecha((x0 + u - 1.8, y, z), (x0 + u, y, z), "azul", 0.16, mudo=True)
    p += grupo("aire", [dict(f, t=0.66) for f in aire], (x0, -2, 6))
    return p


# --- Escena 5: concreto lanzado y pernos ---------------------------------------------
TRAMOS = [(-24, -20), (-20, -16), (-16, -12), (-12, -8), (-8, -4), (-4, 0), (0, 4)]
TRAMOS_REV = [(-24, -18), (-18, -12), (-12, -6), (-6, 0), (0, 4)]
LAD = 3      # los tres primeros tablones (pared + 2) forman el lado; el resto, la bóveda


def _sostenimiento():
    x0 = XB
    p = []
    # Piedras que se sueltan del techo
    pied = []
    for k in range(14):
        u = rnd.uniform(-23, -8)
        f = math.radians(rnd.uniform(35, 88))
        pied.append(cubo((x0 + u, -(R - 0.5) * math.cos(f), ZS + (R - 0.5) * math.sin(f)),
                         (0.8, 0.75, 0.65), rnd.choice(("roca", "madera")), "ninguna",
                         (rnd.uniform(0, 40), 20, rnd.uniform(0, 60))))
    p += grupo("piedras", con(pied, anim="aparecer", t=0.0, mudo=True), (x0 - 12, -2.5, ZC))
    grietas = []
    for k in range(7):
        u = rnd.uniform(-22, -3)
        f = math.radians(rnd.uniform(25, 80))
        grietas.append(cubo((x0 + u, -(R - 0.04) * math.cos(f), ZS + (R - 0.04) * math.sin(f)),
                            (rnd.uniform(1.2, 2.2), 0.1, 0.06), "negro", "aparecer",
                            (90 - math.degrees(f), 0, rnd.uniform(-30, 30)), t=0.02 + 0.03 * k, mudo=True))
    p += grupo("grietas", grietas, (x0 - 12, -2.5, ZC))
    # Robot que lanza el concreto
    rob = [cubo((x0 - 14, -2.6, ZP + 0.7), (3.6, 1.8, 1.0), "verde", "ninguna"),
           cubo((x0 - 15.3, -2.6, ZP + 1.7), (1.0, 1.4, 1.0), "vidrio", "ninguna"),
           segmento((x0 - 13, -2.6, ZP + 1.3), (x0 - 10.5, -3.0, ZP + 4.6), 0.2, "amarillo", "ninguna", tipo="cubo"),
           cubo((x0 - 10.5, -3.0, ZP + 4.7), (0.4, 0.4, 0.6), "acero", "ninguna")]
    p += grupo("robot", con(rob, anim="aparecer", t=0.0, mudo=True), (x0 - 14, -2.6, ZP))
    p += grupo("chorro", [cono((x0 - 10.4, -3.3, ZP + 5.6), 0.7, 1.4, "concreto", "aparecer", (25, 0, 0), t=0.36)],
               (x0 - 10.5, -3.0, ZP + 4.9))
    # Capa de concreto lanzado (r 4.7-5.0), por tramos
    capa = []
    orden = []
    for j, (a, b) in enumerate(TRAMOS):
        for i, pz in enumerate(_arco(x0, a, b, R - 0.32, R - 0.02, "concreto", "aparecer", mudo=True)):
            orden.append((j, i, pz))
    for k, (j, i, pz) in enumerate(orden):
        pz["t"] = 0.36 + 0.28 * k / len(orden)
        if i % 7 == 0 and j % 2 == 0:
            pz.pop("mudo", None)
        (capa if i < LAD else capa).append(pz)
    p += grupo("lanzado_lado", [pz for j, i, pz in orden if i < LAD], (x0, -R, ZS))
    p += grupo("lanzado_boveda", [pz for j, i, pz in orden if i >= LAD], (x0, -R, ZS))
    # Pernos: en abanico en la cara del bloque (se ven enteros) y cabezas dentro del túnel
    pernos, cabezas = [], []
    for k, fdeg in enumerate((8, 24, 40, 56, 72, 88)):
        f = math.radians(fdeg)
        a = (x0 + U0 - 0.04, -(R - 0.35) * math.cos(f), ZS + (R - 0.35) * math.sin(f))
        b = (x0 + U0 - 0.04, -(R + 3.0) * math.cos(f), ZS + (R + 3.0) * math.sin(f))
        pernos.append(segmento(a, b, 0.09, "acero", "crecer", t=0.7 + 0.12 * k / 6, mudo=k % 2 == 1))
        pernos.append(cubo(a, (0.12, 0.45, 0.45), "acero", "aparecer", (90 - fdeg, 0, 0), t=0.7 + 0.12 * k / 6, mudo=True))
    for j, u in enumerate((-21, -17, -13, -9, -5, -1, 2.5)):
        for fdeg in (20, 50, 80):
            f = math.radians(fdeg)
            cabezas.append(cubo((x0 + u, -(R - 0.36) * math.cos(f), ZS + (R - 0.36) * math.sin(f)),
                                (0.4, 0.4, 0.08), "acero", "aparecer", (90 - fdeg, 0, 0),
                                t=0.74 + 0.1 * j / 7, mudo=True))
    p += grupo("pernos_lado", [x for x in pernos if x["pos"][2] < ZS + R * 0.72] +
               [c for c in cabezas if c["pos"][2] < ZS + R * 0.72], (x0, -R, ZS))
    p += grupo("pernos_boveda", [x for x in pernos if x["pos"][2] >= ZS + R * 0.72] +
               [c for c in cabezas if c["pos"][2] >= ZS + R * 0.72], (x0, -R, ZS))
    return p


# --- Escena 6: la falla, arcos de acero y medición -----------------------------------
def _falla():
    x0 = XB
    p = []
    # Franja de roca rota que cruza el bloque en diagonal (cara de corte)
    rota = []
    for k in range(26):
        s = k / 25
        u = -21 + 9 * s + rnd.uniform(-0.8, 0.8)
        z = 0.4 + 16 * s + rnd.uniform(-0.3, 0.3)
        if ZP - 0.2 < z < ZC + 0.4:      # no tapar el hueco del túnel
            continue
        d = rnd.uniform(0.7, 1.3)
        rota.append(cubo((x0 + u, 0.12, z), (d, 0.3, d * 0.8), rnd.choice(("negro", "madera", "arena")),
                         "aparecer", (0, rnd.uniform(0, 90), 0), t=0.03 + 0.12 * s, mudo=k % 6 != 0))
    # y por el piso, cruzando el túnel
    for k in range(5):
        u = -16.2 + 1.0 * k + rnd.uniform(-0.2, 0.2)
        rota.append(cubo((x0 + u, -0.6 - 1.0 * k, ZP + 0.03), (1.2, 1.0, 0.06), "negro", "aparecer",
                         (0, 0, rnd.uniform(0, 60)), t=0.1, mudo=True))
    p += rota
    # Arcos de acero (dentro del concreto lanzado ya apretado)
    arcos = []
    for k, u in enumerate((-23.5, -20.5, -17.5, -14.5, -11.5, -8.5, -5.5, -2.5, 0.5, 3.4)):
        arcos += _arco(x0, u - 0.18, u + 0.18, R - 0.62, R - 0.36, "rojo", "aparecer", n=6,
                       t=0.52 + 0.2 * k / 10, mudo=k % 3 != 0)
    p += arcos
    # Estación de medida con láser hacia unos prismas
    med = [segmento((x0 - 8.5, -1.0, ZP), (x0 - 8.5, -1.3, ZP + 1.3), 0.05, "negro", "aparecer", t=0.8, mudo=True),
           segmento((x0 - 8.5, -1.0, ZP), (x0 - 8.2, -0.7, ZP + 1.3), 0.05, "negro", "aparecer", t=0.8, mudo=True),
           cubo((x0 - 8.4, -1.0, ZP + 1.45), (0.35, 0.35, 0.3), "amarillo", "aparecer", t=0.8)]
    prismas = [(-14.5, 30), (-11.5, 70), (-5.5, 50)]
    for k, (u, fdeg) in enumerate(prismas):
        f = math.radians(fdeg)
        q = (x0 + u + 0.4, -(R - 0.75) * math.cos(f), ZS + (R - 0.75) * math.sin(f))
        med.append(cubo(q, (0.3, 0.3, 0.3), "blanco", "aparecer", t=0.83 + 0.03 * k, mudo=True))
        med.append(segmento((x0 - 8.4, -1.0, ZP + 1.45), q, 0.035, "rojo", "aparecer", t=0.85 + 0.03 * k, mudo=True))
    return p + grupo("medida", med, (x0 - 8.4, -1.0, ZP))


# --- Escena 7: agua, lámina, drenaje y revestimiento ----------------------------------
def _agua():
    x0 = XB
    p = []
    chorros = []
    for k, (u, fdeg) in enumerate(((-21, 35), (-16, 60), (-11, 25), (-6, 70), (-2, 45), (2, 30))):
        f = math.radians(fdeg)
        a = (x0 + u, -(R - 1.0) * math.cos(f), ZS + (R - 1.0) * math.sin(f))
        b = (x0 + u + 0.2, a[1] + 0.6, ZP + 0.1)
        chorros.append(segmento(a, b, 0.06, "vidrio", "crecer", t=0.03 + 0.06 * k, mudo=k % 2 == 1))
        for j in range(3):
            q = 0.25 + 0.25 * j
            chorros.append(esfera(tuple(a[i] + (b[i] - a[i]) * q + (0.12 if i == 0 else 0) for i in range(3)),
                                  0.22, "vidrio", "aparecer", t=0.05 + 0.06 * k, mudo=True))
        chorros.append(cilindro((b[0], b[1], ZP + 0.04), 1.1, 0.06, "agua", "aparecer", t=0.08 + 0.06 * k, mudo=True))
    p += grupo("chorros", chorros, (x0 - 8, -2.5, ZP))
    # Lámina impermeable (sobre los arcos) y tubo de drenaje abajo
    lam = []
    for j, (a, b) in enumerate(TRAMOS):
        for i, pz in enumerate(_arco(x0, a, b, R - 0.78, R - 0.62, "verde", "aparecer", mudo=True)):
            pz["t"] = 0.36 + 0.14 * (j * 7 + i) / 49
            if i == 0 and j % 3 == 0:
                pz.pop("mudo")
            lam.append(pz)
    p += lam
    p.append(cilindro((x0 + (U0 + FRENTE + AVANCE) / 2, -(R - 1.25), ZP + 0.35), 0.32, U1 - U0 - 10,
                      "naranja", "aparecer", (0, 90, 0), t=0.54))
    for k in range(4):
        p.append(_flecha((x0 - 18 + 6 * k, -(R - 0.95), ZS + 1.4), (x0 - 18 + 6 * k, -(R - 1.0), ZP + 0.9),
                         "azul", 0.1, t=0.56, mudo=True)[1])
    # Encofrado móvil y revestimiento final
    enc = _arco(x0, 0.2, 3.8, R - 1.45, R - 1.3, "amarillo")
    for du in (0.4, 3.6):
        enc += [segmento((x0 + du, -0.5, ZP), (x0 + du, -0.5, ZS + R - 1.45), 0.12, "naranja", "ninguna", tipo="cubo"),
                segmento((x0 + du, -0.5, ZP + 2.2), (x0 + du, -(R - 1.45), ZP + 2.2), 0.1, "naranja", "ninguna",
                         tipo="cubo")]
    p += grupo("encofrado", con(enc, anim="aparecer", t=0.0, mudo=True), (x0 + 2, -2.5, ZP))
    rev = []
    for j, (a, b) in enumerate(reversed(TRAMOS_REV)):
        for i, pz in enumerate(_arco(x0, a, b, R - 1.3, R - 0.78, "blanco", "aparecer", mudo=True)):
            pz["t"] = 0.70 + 0.24 * (j + i / 7) / len(TRAMOS_REV)
            if i == 3:
                pz.pop("mudo")
            rev.append(pz)
    p += rev
    p.append(cubo((x0 + (U0 + FRENTE + AVANCE) / 2, -2.4, ZP + 0.06), (U1 - U0 - 10, 4.0, 0.12),
                  "asfalto", "aparecer", t=0.92, mudo=True))
    return p


# --- Escena 8: incendio y galería de rescate (x = 750) ---------------------------------
def _incendio():
    x0 = XC
    p = []
    p += auto((x0 + 3, -1, 0.1), "rojo", 0, "ninguna", 1.3)
    fuego = []
    for k, (dx, dy, r, h, c) in enumerate(((0, 0, 0.7, 1.8, "naranja"), (0.4, 0.2, 0.5, 1.4, "amarillo"),
                                           (-0.5, -0.1, 0.55, 1.5, "rojo"), (0.1, -0.3, 0.35, 2.2, "amarillo"))):
        fuego.append(cono((x0 + 3 + dx, -1 + dy, 0.6 + h / 2), r, h, c, "aparecer", t=0.08 + 0.02 * k, mudo=k > 0))
    p += grupo("fuego", fuego, (x0 + 3, -1, 0.6))
    humo = []
    for k in range(12):
        d = rnd.uniform(1.6, 2.6)
        humo.append(esfera((x0 + 3.5 + 1.1 * k + rnd.uniform(-0.5, 0.5), rnd.uniform(-1.4, 1.4),
                            1.6 + rnd.uniform(0, 1.2)), (d * 1.3, d, d * 0.8),
                           rnd.choice(("negro", "acero", "negro")), "aparecer", t=0.1 + 0.2 * k / 12, mudo=True))
    p += grupo("humo", humo, (x0 + 8, 0, 2))
    # Luces verdes en las galerías de conexión
    for k, u in enumerate(PASOS):
        for y in (2.05, 4.95):
            p.append(cubo((x0 + u, y, 2.2), (1.2, 0.12, 0.35), "verde", "aparecer", t=0.38 + 0.03 * k,
                          mudo=y > 3 or k % 2 == 1))
    # Gente que cruza al tubo seguro
    gente = []
    for k, (du, dy) in enumerate(((-0.3, -0.2), (0.3, 0.3), (-0.3, 0.8), (0.3, -0.7))):
        gente += _persona((x0 - 6 + du, dy, 0.1), ("azul", "amarillo", "rosa", "turquesa")[k], t=0.3, mudo=k > 0)
    p += grupo("gente", gente, (x0 - 6, 0, 0.1))
    # Ventiladores de chorro colgados del techo (que no se ve)
    for k, u in enumerate((-12, 9, 17)):
        for y in (-1.0, 1.0):
            fid = f"fan_{k}_{'a' if y < 0 else 'b'}"
            p.append(cilindro((x0 + u, y, 2.1), 0.38, 1.8, "acero", "aparecer", (0, 90, 0),
                              t=0.62 + 0.03 * k, mudo=y > 0))
            p += grupo(fid, [cubo((x0 + u + 0.95, y, 2.1), (0.08, 0.7, 0.14), "negro", "aparecer",
                                  t=0.62 + 0.03 * k, mudo=True),
                             cubo((x0 + u + 0.95, y, 2.1), (0.08, 0.14, 0.7), "negro", "aparecer",
                                  t=0.62 + 0.03 * k, mudo=True)], (x0 + u + 0.95, y, 2.1))
    # Regla "cada 400 m" sobre el pilar
    p += [segmento((x0, 3.5, 2.7), (x0 + 8, 3.5, 2.7), 0.08, "blanco", "aparecer", tipo="cubo", t=0.5),
          cubo((x0, 3.5, 2.85), (0.12, 0.6, 0.3), "blanco", "aparecer", t=0.5, mudo=True),
          cubo((x0 + 8, 3.5, 2.85), (0.12, 0.6, 0.3), "blanco", "aparecer", t=0.5, mudo=True)]
    return p


def _acc_incendio():
    a = [{"id": "gente", "t": 0.32, "durf": 0.12, "mover": (6, 0, 0)},
         {"id": "gente", "t": 0.45, "durf": 0.14, "mover": (0, YG, 0)},
         {"id": "humo", "t": 0.64, "durf": 0.16, "mover": (20, 0, 0.4), "suave": "acelera"},
         {"id": "humo", "t": 0.78, "durf": 0.05, "quitar": True},
         {"id": "fuego", "t": 0.25, "durf": 0.6, "escala": 1.15, "suave": "lineal"}]
    for k in range(3):
        for s in ("a", "b"):
            a.append({"id": f"fan_{k}_{s}", "t": 0.64, "durf": 0.35, "girar": (1440, 0, 0), "suave": "lineal"})
    return a


# --- Escena 9: final -----------------------------------------------------------------
def _final():
    p = []
    luces = [cubo((x, -T_FONDO + 0.25, T_ALTO - 0.15), (0.6, 0.12, 0.12), "amarillo", "aparecer",
                  t=0.02 + 0.1 * (x + PORTAL) / (2 * PORTAL), mudo=True)
             for x in [-PORTAL + 1 + 2.5 * k for k in range(21)]]
    p += luces
    p += [cubo((0, -T_FONDO + 0.05, T_ALTO / 2), (2 * PORTAL, 0.1, T_ALTO), "blanco", "aparecer", t=0.0, mudo=True),
          cubo((0, -T_FONDO / 2, T_ALTO - 0.05), (2 * PORTAL, T_FONDO, 0.1), "concreto", "aparecer", t=0.0, mudo=True)]
    fila = []
    for k in range(8):
        x = -PORTAL - 4 - k * 5.5
        if k % 3 == 1:
            fila += camion((x, -1.9, 0.06), "blanco", 0, "aparecer", 1.1, t=0.0, mudo=True)
        else:
            fila += auto((x, -1.9, 0.06), COLORES_AUTO[(k * 3) % 10], 0, "aparecer", 1.2, t=0.0, mudo=True)
    p += grupo("entran", fila, (0, 0, 0))
    fila = []
    for k in range(7):
        x = PORTAL - 6 - k * 7
        fila += auto((x, -0.7, 0.06), COLORES_AUTO[(k * 3 + 5) % 10], 180, "aparecer", 1.2, t=0.0, mudo=True)
    p += grupo("salen", fila, (0, 0, 0))
    return p


# --- Escenas ---------------------------------------------------------------------------
LIMPIAR_B = [{"id": g, "t": 0.0, "dur": 0.02, "quitar": True}
             for g in ("ventilador", "aspas", "jumbo", "brazos", "cargadora", "escombro")]

ESCENAS = [
    {   # 1 — gancho
        "es": "Perforas casi 10 kilómetros dentro de los Andes, con 900 metros de montaña encima. "
              "¿Cómo evitas que la montaña te aplaste?",
        "camara": {"centro": (0, -12, 14), "distancia": 60, "altura": 52, "angulo": 104},
        "camara_fin": {"centro": (0, 0, 2), "distancia": 70, "altura": 14, "angulo": 106},
        "piezas": _ruta(),
        "acciones": [
            {"id": "nubes", "t": 0.0, "hasta_fin": True, "velocidad": (0.6, 0, 0)},
            {"id": "valle_a", "t": 0.0, "hasta_fin": True, "velocidad": (5, 0, 0)},
            {"id": "valle_b", "t": 0.0, "hasta_fin": True, "velocidad": (-5, 0, 0)},
        ],
        "etiquetas": [
            {"es": "9,7 KM", "pos": (14, 2, T_ALTO / 2), "t": (0.4, 1.0), "alto": 5},
            {"es": "888 M", "pos": (0, 2, T_ALTO + 0.4), "t": (0.62, 1.0), "alto": CUMBRE * 0.55},
        ],
    },
    {   # 2 — intento ingenuo
        "es": "Fácil: excavas un hueco y sigues derecho. Pero la roca, apretada por todo ese peso, "
              "empuja hacia adentro... y el techo se viene abajo. Adiós.",
        "camara": {"centro": (XA - 13, -2.5, 5.2), "distancia": 20, "altura": 5, "angulo": 116},
        "camara_fin": {"centro": (XA - 12, -2.5, 5.2), "distancia": 18.5, "altura": 4, "angulo": 104},
        "corte": True,
        "piezas": _derrumbe(),
        "acciones": [
            {"id": "excavadora", "t": 0.0, "durf": 0.32, "mover": (20, 0, 0)},
            {"id": "presion", "t": 0.5, "durf": 0.08, "mover": (0, 0, -0.4)},
            {"id": "presion", "t": 0.58, "durf": 0.08, "mover": (0, 0, 0.4)},
            {"id": "techo_a", "t": 0.72, "durf": 0.12, "mover": (0, 0, -5.2), "girar": (6, 4, 0),
             "suave": "rebote", "sonido": "crash"},
            {"id": "presion", "t": 0.95, "durf": 0.04, "quitar": True},
        ],
        "avisos": [{"es": "¡SE DERRUMBA!", "t": (0.7, 0.98)}],
        "etiquetas": [{"es": "PRESIÓN DE LA ROCA", "pos": (XA - 12, 2.0, ZC + 3.5), "t": (0.4, 0.7), "alto": 2.2}],
    },
    {   # 3 — perforación y voladura
        "es": "Así que avanzas a golpes. Una máquina con brazos, el jumbo, abre decenas de agujeros "
              "en la roca. Los llenas de explosivo... ¡y bum! Avanzas unos metros.",
        "camara": {"centro": (XB - 1, -2.6, 3.6), "distancia": 15, "altura": 3.5, "angulo": 182},
        "camara_fin": {"centro": (XB + 0.5, -2.5, 2.8), "distancia": 14, "altura": 4, "angulo": 122},
        "corte": True,
        "piezas": _voladura(),
        "acciones": _acc_voladura(),
        "avisos": [{"es": "¡FUEGO!", "t": (0.6, 0.72)}],
        "etiquetas": [
            {"es": "JUMBO", "pos": (XB - 7.6, -2.6, ZP + 2.8), "t": (0.1, 0.46), "alto": 2.2},
            {"es": "3–5 M", "pos": (XB + FRENTE + AVANCE / 2, -0.3, ZP + 0.15), "t": (0.87, 1.0), "alto": 2.6},
        ],
    },
    {   # 4 — gases y ventilación
        "es": "Pero la explosión llena el túnel de polvo y gases tóxicos. Entonces cuelgas una manga "
              "gigante con un ventilador que sopla aire fresco hasta el frente.",
        "camara": {"centro": (XB - 5, -2.5, 3.2), "distancia": 17, "altura": 4, "angulo": 128},
        "camara_fin": {"centro": (XB - 17, -2.5, 3.2), "distancia": 18, "altura": 4, "angulo": 124},
        "piezas": _ventilacion(),
        "acciones": [
            {"id": "aspas", "t": 0.4, "durf": 0.58, "girar": (-2160, 0, 0), "suave": "lineal"},
            {"id": "aire", "t": 0.68, "durf": 0.3, "mover": (2.0, 0, 0), "suave": "lineal"},
            {"id": "gases", "t": 0.66, "durf": 0.26, "mover": (-30, 0, 0.5), "suave": "acelera"},
            {"id": "gases", "t": 0.9, "durf": 0.06, "quitar": True},
            {"id": "aire", "t": 0.97, "durf": 0.02, "quitar": True},
        ],
        "avisos": [{"es": "¡GASES!", "t": (0.06, 0.4)}],
        "etiquetas": [{"es": "MANGA DE VENTILACIÓN", "pos": (XB - 15, -1.6, 7.4), "t": (0.86, 1.0), "alto": -2.4}],
    },
    {   # 5 — concreto lanzado y pernos
        "es": "Y la roca recién abierta empieza a soltarse. Rápido: le lanzas concreto con fibras de "
              "acero y la coses con pernos largos. Ahora la roca se sostiene a sí misma.",
        "camara": {"centro": (XB - 16, -2.5, 3.0), "distancia": 14, "altura": 3.5, "angulo": 140},
        "camara_fin": {"centro": (XB - 23, -4, 4.0), "distancia": 15, "altura": 4, "angulo": 150},
        "corte": True,
        "piezas": _sostenimiento(),
        "acciones": LIMPIAR_B + [
            {"id": "piedras", "t": 0.08, "durf": 0.12, "mover": (0, 0, -6.0), "suave": "acelera", "sonido": "golpe",
             "sonido_en": 1.0},
            {"id": "piedras", "t": 0.21, "durf": 0.04, "quitar": True},
            {"id": "robot", "t": 0.3, "durf": 0.08, "mover": (2, 0, 0)},
            {"id": "robot", "t": 0.38, "durf": 0.26, "mover": (-8, 0, 0), "suave": "lineal"},
            {"id": "chorro", "t": 0.38, "durf": 0.26, "mover": (-8, 0, 0), "suave": "lineal"},
            {"id": "chorro", "t": 0.65, "durf": 0.04, "quitar": True},
            {"id": "robot", "t": 0.66, "durf": 0.05, "quitar": True},
        ],
        "avisos": [{"es": "¡SE SUELTA!", "t": (0.06, 0.32)}],
        "etiquetas": [
            {"es": "CONCRETO LANZADO", "pos": (XB + U0 + 0.4, -(R - 0.32) * 0.17, ZS + (R - 0.32) * 0.98),
             "t": (0.56, 0.78), "alto": -2.6},
            {"es": "PERNOS", "pos": (XB + U0 - 1.6, -6.0 * 0.91, ZS + 6.0 * 0.41), "t": (0.74, 1.0),
             "alto": -2.2},
        ],
    },
    {   # 6 — falla, arcos y medición
        "es": "Pero cerca de una falla, la roca aprieta tanto que el túnel se cierra poco a poco. "
              "Le pones arcos de acero y mides cada día cuánto se mueve.",
        "camara": {"centro": (XB - 15, -2, 5.0), "distancia": 21, "altura": 5, "angulo": 110},
        "camara_fin": {"centro": (XB - 13, -2.5, 3.2), "distancia": 15, "altura": 3.5, "angulo": 134},
        "piezas": _falla(),
        "acciones": [
            {"id": "lanzado_lado", "t": 0.22, "durf": 0.26, "mover": (0, 0.34, 0)},
            {"id": "pernos_lado", "t": 0.22, "durf": 0.26, "mover": (0, 0.34, 0)},
            {"id": "lanzado_boveda", "t": 0.22, "durf": 0.26, "mover": (0, 0.12, -0.3)},
            {"id": "pernos_boveda", "t": 0.22, "durf": 0.26, "mover": (0, 0.12, -0.3)},
        ],
        "avisos": [{"es": "¡SE CIERRA!", "t": (0.32, 0.58)}],
        "etiquetas": [
            {"es": "FALLA", "pos": (XB - 13, 1.8, 13.0), "t": (0.08, 0.31), "alto": 2.2},
            {"es": "ARCOS DE ACERO", "pos": (XB - 14.5, -(R - 0.6) * 0.5, ZS + (R - 0.6) * 0.87),
             "t": (0.64, 1.0), "alto": -2.4},
        ],
    },
    {   # 7 — agua, lámina, drenaje, revestimiento
        "es": "Y de las grietas brota agua. Cubres la roca con una lámina impermeable, pones tubos de "
              "drenaje abajo y encima vacías el revestimiento final de concreto.",
        "camara": {"centro": (XB - 9, -2.5, 3.0), "distancia": 16, "altura": 3.5, "angulo": 110},
        "camara_fin": {"centro": (XB - 10, -2.5, 3.0), "distancia": 16, "altura": 3.5, "angulo": 104},
        "corte": True,
        "piezas": _agua(),
        "acciones": [
            {"id": "medida", "t": 0.0, "dur": 0.02, "quitar": True},
            {"id": "chorros", "t": 0.52, "durf": 0.05, "quitar": True},
            {"id": "encofrado", "t": 0.68, "durf": 0.27, "mover": (-24, 0, 0), "suave": "lineal"},
        ],
        "avisos": [{"es": "¡AGUA!", "t": (0.05, 0.34)}],
        "etiquetas": [
            {"es": "IMPERMEABILIZACIÓN", "pos": (XB - 6, -(R - 0.7) * 0.26, ZS + (R - 0.7) * 0.966),
             "t": (0.38, 0.56), "alto": -2.4},
            {"es": "DRENAJE", "pos": (XB - 10, -(R - 1.25) + 0.3, ZP + 0.45), "t": (0.55, 0.72), "alto": 2.6},
            {"es": "REVESTIMIENTO", "pos": (XB - 5, -(R - 1.3) * 0.26, ZS + (R - 1.3) * 0.966),
             "t": (0.86, 1.0), "alto": -2.2},
        ],
    },
    {   # 8 — incendio y galería de rescate
        "es": "Último problema: ¿y si hay un incendio en la mitad? Excavas un túnel paralelo de rescate, "
              "conectado cada 400 metros, y ventiladores que limpian el aire solos.",
        "camara": {"centro": (XC + 9, 2.5, 0), "distancia": 17, "altura": 16, "angulo": 196},
        "camara_fin": {"centro": (XC + 10, 2.5, 0), "distancia": 17, "altura": 14, "angulo": 204},
        "corte": True,
        "piezas": _incendio(),
        "acciones": _acc_incendio(),
        "avisos": [{"es": "¡INCENDIO!", "t": (0.08, 0.32)}],
        "etiquetas": [
            {"es": "GALERÍA DE RESCATE", "pos": (XC + 12, YG, 2.0), "t": (0.34, 0.52), "alto": 2.2},
            {"es": "CADA 400 M", "pos": (XC + 4, 3.5, 2.8), "t": (0.53, 0.72), "alto": 4},
            {"es": "VENTILADORES", "pos": (XC + 17, -1, 2.5), "t": (0.8, 1.0), "alto": 2.5},
        ],
    },
    {   # 9 — final
        "es": "¡Bien! Has construido el Túnel del Toyo. ¿Qué construimos mañana?",
        "final": True,
        "camara": {"centro": (-PORTAL + 6, -1.3, 0.2), "distancia": 9, "altura": 1.6, "angulo": 112},
        "camara_fin": {"centro": (0, -3, 3), "distancia": 68, "altura": 14, "angulo": 94},
        "corte": True,
        "piezas": _final(),
        "acciones": [
            {"id": "tapon_m", "t": 0.0, "dur": 0.02, "quitar": True},
            {"id": "ruta", "t": 0.0, "dur": 0.02, "quitar": True},
            {"id": "entran", "t": 0.02, "hasta_fin": True, "velocidad": (6, 0, 0)},
            {"id": "salen", "t": 0.02, "hasta_fin": True, "velocidad": (-6, 0, 0)},
        ],
        "etiquetas": [{"es": "TÚNEL DEL TOYO – 9,7 KM", "pos": (-6, 6, T_ALTO), "t": (0.62, 1.0), "alto": 8,
                       "tam": 2.1}],
        "confeti": (0, -2, 10),
    },
]
