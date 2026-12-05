"""Historia interactiva de terror: «Desde tu número» (parte 1).

Son las 2:14. Te llega una foto tuya durmiendo, enviada desde tu propio número y tomada desde
el armario. Luego otra del pasillo de tu edificio, con la luz encendida. Hay huellas mojadas que
llegan hasta tu puerta y ninguna se va. Alguien sube por la escalera de incendios. Y un mensaje:
«Escóndete conmigo». Al final el espectador elige: A) te escondes en el armario, B) sales a la
escalera de incendios.

La amenaza NO se ve nunca: solo la rendija del armario, las huellas y el metal que tiembla.

Escenarios (escala real: 1 unidad = 1 metro; tu piso está a 18 m de la calle):
  - APARTAMENTO tipo loft en un sexto piso: paredes de ladrillo (Downtown MegaKit), ventanal
                industrial en la pared +Y, cama individual con la cabecera en la pared derecha,
                cocina, sofá, tele y el ARMARIO en la esquina izquierda, junto al ventanal.
  - PASILLO     del edificio: sale de tu puerta hacia -Y, con puertas a los lados, zócalo verde
                y una sola lámpara encendida que parpadea. Tu puerta queda al fondo.
  - ESCALERA DE INCENDIOS por fuera del ventanal, pegada a la fachada de ladrillo.
  - CIUDAD      enfrente: edificios de ladrillo del MegaKit con alguna ventana encendida, torres
                al fondo y la calle abajo con farolas.

El PROTAGONISTA («tú») está hecho con piezas propias (persona()): los modelos mini-characters
salen con una esfera blanca al importarlos y no se pueden poner en pose. Hay una copia por pose
(dormido, sentado en la cama, en la puerta, con el celular, en el centro); las que no tocan
esperan «aparcadas» 60 m más abajo y se traen o se llevan con una acción en cada corte.
"""
import math
import random

from piezas import cilindro, cubo, esfera, grupo, luz, modelo, segmento, texto3d

TITULO = {"es": "DESDE TU NÚMERO", "en": "FROM YOUR NUMBER"}
VOZ = "htFfPSZGJwjBv1CL0aMD"   # la misma voz de ElevenLabs que «12 minutos»
TEMA = "terror"
ESTILO = "terror"
AMBIENTE = "ambiente"
DURACION_MAXIMA = 90
CAMARA = {"lente": 28}

rnd = random.Random(214)


def mira(cam, objetivo):
    """Pose de cámara: la cámara en `cam` mirando hacia `objetivo` (puntos en metros)."""
    dx, dy, dz = (cam[i] - objetivo[i] for i in range(3))
    return {"centro": tuple(objetivo), "distancia": round(math.hypot(dx, dy), 3),
            "altura": round(dz, 3), "angulo": round(math.degrees(math.atan2(dy, dx)) % 360, 2)}


# =============================================================================
# Aparcar / traer / llevar: cambiar de pose o de pantalla en un corte
# =============================================================================
PARK = 60.0


def aparcar(piezas):
    """Deja las piezas 60 m bajo el suelo hasta que una acción traer() las suba."""
    for p in piezas:
        p["pos"] = [p["pos"][0], p["pos"][1], p["pos"][2] - PARK]
        if "pivote" in p:
            p["pivote"] = [p["pivote"][0], p["pivote"][1], p["pivote"][2] - PARK]
    return piezas


def traer(*ids, t=0.0):
    return [{"id": i, "t": t, "dur": 0.04, "mover": (0, 0, PARK), "suave": "lineal"} for i in ids]


def llevar(*ids, t=0.0):
    return [{"id": i, "t": t, "dur": 0.04, "mover": (0, 0, -PARK), "suave": "lineal"} for i in ids]


# =============================================================================
# Celular: como el prefabricado celular() de piezas.py, pero se puede inclinar y lleva miniaturas
# =============================================================================
ESC_CEL = 0.1                            # celular real: 9 x 17 cm


def pantalla(pos, rumbo, textos, id, color="noche", hora="2:14", brillo=1.2, rects=(), inclina=0.0):
    """Celular con hora, varias líneas de texto y una miniatura hecha de rectángulos.

    textos = [(texto, dy, tam, brillo)]; rects = [(dx, dy, ancho, alto, color, brillo, capa)].
    Todo en las medidas del celular a escala 1 (pantalla: ±0.4 de ancho, ±0.77 de alto).
    inclina: grados que se levanta el borde de arriba (celular en la mano, inclinado hacia ti).
    """
    e = ESC_CEL
    a, b = math.radians(rumbo), math.radians(inclina)
    rot = (inclina, 0, rumbo)

    def g(dx, dy, dz):
        dx, dy, dz = dx * e, dy * e, dz * e
        dy, dz = dy * math.cos(b) - dz * math.sin(b), dy * math.sin(b) + dz * math.cos(b)
        return (pos[0] + dx * math.cos(a) - dy * math.sin(a), pos[1] + dx * math.sin(a) + dy * math.cos(a),
                pos[2] + dz)

    p = [cubo(g(0, 0, 0.04), (0.9 * e, 1.7 * e, 0.08 * e), "negro", "ninguna", rot),
         cubo(g(0, 0, 0.085), (0.8 * e, 1.55 * e, 0.01 * e), color, "ninguna", rot, brillo=brillo),
         texto3d(hora, g(-0.27, 0.67, 0.095), 0.075 * e, "blanco", rot, 3.0, anim="ninguna")]
    for texto, dy, tam, fuerza in textos:
        p.append(texto3d(texto, g(0, dy, 0.095), tam * e, "blanco", rot, fuerza, anim="ninguna"))
    for dx, dy, w, h, col, fuerza, capa in rects:
        p.append(cubo(g(dx, dy, 0.093 + 0.004 * capa), (w * e, h * e, 0.004 * e), col, "ninguna", rot,
                      brillo=fuerza or None))
    return grupo(id, p, pos)


# =============================================================================
# El protagonista: un chico joven en pijama, hecho con piezas (1.68 m)
# =============================================================================
PIJAMA, PANTALON, PELO = "vidrio", "azul", "madera"
B_CUERPO = 0.05                          # un poco de luz propia para que se lea en la oscuridad


def local(pos, rumbo, p, tumbado=False):
    """Pasa un punto del cuerpo (x a su izquierda/derecha, -y hacia donde mira, z arriba) al mundo."""
    lx, ly, lz = p
    if tumbado:                          # boca arriba, con la cabeza hacia +Y
        ly, lz = lz, -ly
    a = math.radians(rumbo)
    return (pos[0] + lx * math.cos(a) - ly * math.sin(a), pos[1] + lx * math.sin(a) + ly * math.cos(a),
            pos[2] + lz)


def persona(pos, rumbo, id, pose="pie", brazo_a=None, brazo_b=None, ojos=True):
    """pose: "pie", "sentado" (en la cama, piernas estiradas hacia delante) o "tumbado".

    brazo_a (lado +x) y brazo_b (lado -x) = (codo, mano) en coordenadas del cuerpo; si no, cuelgan.
    Con rumbo 0 mira hacia -Y; con rumbo 180, hacia +Y.
    """
    tum = pose == "tumbado"
    rot = (-90 if tum else 0, 0, rumbo)
    H = 0.08 if pose == "sentado" else 0.80          # altura de la cadera

    def T(p):
        return local(pos, rumbo, p, tum)

    def caja(c, dim, color, b=B_CUERPO):
        return cubo(T(c), dim, color, "ninguna", rot, brillo=b)

    def bola(c, dim, color, b=B_CUERPO):
        return esfera(T(c), dim, color, "ninguna", rot, brillo=b)

    def tubo(p1, p2, r, color):
        return segmento(T(p1), T(p2), r, color, "ninguna", brillo=B_CUERPO)

    L = []
    for s in (-1, 1):                                # piernas y pies descalzos
        if pose == "sentado":
            L.append(tubo((s * 0.09, 0, H), (s * 0.09, -0.82, H), 0.075, PANTALON))
        else:
            L.append(tubo((s * 0.09, 0, H), (s * 0.09, 0, 0.06), 0.075, PANTALON))
            if not tum:                              # tumbado, los pies quedan bajo la manta
                L.append(caja((s * 0.09, -0.05, 0.035), (0.1, 0.23, 0.07), "piel"))
    L.append(caja((0, 0, H + 0.275), (0.37, 0.21, 0.55), PIJAMA))                 # camisa del pijama
    for k in range(3):                                                           # botones
        L.append(bola((0, -0.108, H + 0.12 + 0.14 * k), 0.03, "blanco"))
    L.append(caja((0, -0.005, H + 0.52), (0.2, 0.215, 0.05), "blanco"))            # cuello del pijama
    L.append(tubo((0, 0, H + 0.53), (0, 0, H + 0.64), 0.05, "piel"))
    L.append(bola((0, -0.01, H + 0.74), 0.27, "piel"))                           # cabeza
    L.append(bola((0, 0.02, H + 0.805), (0.29, 0.28, 0.2), PELO, 0.02))            # pelo
    L.append(bola((0, 0.075, H + 0.75), (0.27, 0.17, 0.27), PELO, 0.02))
    L.append(bola((0, -0.09, H + 0.84), (0.2, 0.12, 0.08), PELO, 0.02))            # flequillo
    for s in (-1, 1):
        if ojos:
            L.append(bola((s * 0.055, -0.137, H + 0.75), 0.036, "negro", 0.0))
        else:                                                                    # ojos cerrados
            L.append(caja((s * 0.055, -0.14, H + 0.745), (0.05, 0.012, 0.012), "negro", 0.0))
    for s, brazo in ((1, brazo_a), (-1, brazo_b)):                               # brazos
        hombro = (s * 0.225, 0, H + 0.5)
        codo, mano = brazo or ((s * 0.25, 0.0, H + 0.24), (s * 0.255, -0.04, H + 0.0))
        L.append(bola(hombro, 0.115, PIJAMA))
        L.append(tubo(hombro, codo, 0.05, PIJAMA))
        L.append(bola(codo, 0.1, PIJAMA))
        L.append(tubo(codo, mano, 0.045, PIJAMA))
        L.append(bola(mano, 0.09, "piel"))
    return grupo(id, L, pos)


MK = "downtown-city-megakit-standard/"       # ladrillo, cornisas, puertas, calle (escala real)
KK = "kaykit-city-builder-bits-1-0-free/"    # farolas, autos, depósito de agua
CC = "city-kit-commercial/"                  # torres del fondo
FK = "furniture-kit/"                        # muebles

# =============================================================================
# APARTAMENTO: loft de 6 x 6 m en el sexto piso; el ventanal mira a la calle (+Y)
# =============================================================================
HZ = 18.0                                # altura del suelo de tu piso
ALTO = 3.0                               # del suelo al techo
VX0, VX1, VZ0, VZ1 = -1.2, 2.4, 0.45, 2.75   # hueco del ventanal (en la pared y = 3)

# la cama individual: cabecera contra la pared derecha (x = 3), tú con la cabeza hacia +X
R_CAMA = -90
CAMA = (1.82, 0.9, HZ)
Z_COLCHON = HZ + 0.485
ALMOHADA = (CAMA[0] + 0.68, CAMA[1], HZ + 0.53)
MESA = (2.62, 1.82, HZ)                  # mesa de noche, entre la cama y el ventanal
CEL = (2.49, 1.72, HZ + 0.55)             # en el borde de la mesa: detrás queda el suelo, lejos

# el armario: pared izquierda, en la esquina del ventanal. La puerta B (la del lado del ventanal)
# está entreabierta y su bisagra queda en ese lado: la rendija se ve desde la cama
ARM_X, ARM_Y = -2.38, 1.3                 # plano de las puertas y centro (la rendija)
BISAGRA = (ARM_X, ARM_Y + 0.69, HZ + 1.07)
ABIERTA = 9.0                             # grados que está abierta al principio
RENDIJA = (ARM_X + 0.03, ARM_Y, HZ + 1.25)

# la puerta del apartamento (pared del frente, y = -3) y el pasillo que sale de ella hacia -Y
PX = 1.6
PAS_Y0, PAS_Y1 = -3.2, -27.2
ALTO_PAS = 2.7
LAMPARA = (PX, -12.2, HZ + ALTO_PAS)
MIRILLA = (PX, -3.5, HZ + 1.5)

# poses del protagonista
P_DORMIDO = (ALMOHADA[0] - 1.54, ALMOHADA[1], ALMOHADA[2] + 0.1)
P_SENTADO = (ALMOHADA[0] - 0.48, ALMOHADA[1], Z_COLCHON)
P_PUERTA = (PX - 0.05, -2.42, HZ)
P_CEL, R_CEL = (0.5, 2.25, HZ), -27       # junto al ventanal, con el celular en la mano
P_CENTRO, R_CENTRO = (-0.03, 0.77, HZ), 38

CEL2 = local(P_SENTADO, R_CAMA, (0, -0.37, 0.4))             # el celular en las manos, en la cama
CEL6 = local(P_CEL, R_CEL, (0.05, -0.42, 1.1))               # el celular en la mano, de pie
CEL7 = local(P_CENTRO, R_CENTRO, (0.2, -0.3, 0.98))

VIBRA = [3, -6, 6, -6, 6, -6, 6, -3]     # el celular tiembla


def _pared(x, y, rumbo, z=HZ, pieza="brick-plain-3"):
    """Un módulo de ladrillo de 2 x 3 m del MegaKit; su cara buena mira según el rumbo."""
    return modelo(MK + pieza, (x, y, z), rumbo=rumbo, anim="ninguna")


def _armario():
    p = []
    zc = HZ + 1.07
    # caja: laterales, techo, zócalo y un fondo negro (dentro no se ve nada)
    for dy in (-0.71, 0.71):
        p.append(cubo((ARM_X - 0.3, ARM_Y + dy, zc), (0.62, 0.04, 2.14), "madera", "ninguna"))
    p.append(cubo((ARM_X - 0.3, ARM_Y, HZ + 2.16), (0.66, 1.5, 0.06), "madera", "ninguna"))
    p.append(cubo((ARM_X - 0.3, ARM_Y, HZ + 0.03), (0.62, 1.4, 0.06), "madera", "ninguna"))
    p.append(cubo((ARM_X - 0.36, ARM_Y, zc), (0.5, 1.38, 2.08), "negro", "ninguna"))
    # puerta A (cerrada) con su pomo
    p.append(cubo((ARM_X, ARM_Y - 0.347, zc), (0.04, 0.685, 2.04), "madera", "ninguna"))
    p.append(esfera((ARM_X + 0.035, ARM_Y - 0.09, zc), 0.05, "dorado", "ninguna"))
    # puerta B (entreabierta): gira sobre su bisagra
    a = math.radians(ABIERTA)
    bx, by = BISAGRA[0], BISAGRA[1]
    puerta = [cubo((bx + 0.345 * math.sin(a), by - 0.345 * math.cos(a), zc), (0.04, 0.685, 2.04), "madera",
                   "ninguna", (0, 0, ABIERTA)),
              esfera((bx + 0.6 * math.sin(a) + 0.035, by - 0.6 * math.cos(a), zc), 0.05, "dorado", "ninguna")]
    p += grupo("puerta_arm", puerta, BISAGRA)
    return p


def _thumb_cama(dy, w, h):
    """Miniatura de la foto: tu cama, con alguien durmiendo, vista desde la esquina."""
    return [(0, dy, w, h, "acero", 0.55, 0),
            (0.02, dy - 0.06 * h / 0.5, w * 0.62, h * 0.3, "noche", 0, 1),            # la cama
            (-w * 0.33, dy + 0.02, w * 0.07, h * 0.5, "noche", 0, 1),                # cabecera
            (-w * 0.2, dy + 0.06 * h / 0.5, w * 0.16, h * 0.14, "blanco", 0.5, 2),    # almohada
            (0.06, dy + 0.02 * h / 0.5, w * 0.36, h * 0.16, "fachada", 0, 2)]        # el bulto: tú


THUMB_PASILLO = [                                  # miniatura: el pasillo, con la lámpara encendida
    (0, 0.2, 0.64, 0.44, "fachada", 0.5, 0),
    (0, 0.035, 0.64, 0.11, "noche", 0, 1),                                            # el suelo
    (-0.25, 0.2, 0.06, 0.34, "noche", 0, 1), (0.25, 0.2, 0.06, 0.34, "noche", 0, 1),  # puertas cerca
    (-0.15, 0.2, 0.035, 0.24, "noche", 0, 1), (0.15, 0.2, 0.035, 0.24, "noche", 0, 1),
    (0, 0.2, 0.17, 0.2, "acero", 0.5, 1),                                             # el fondo
    (0, 0.17, 0.06, 0.14, "noche", 0, 2),                                             # tu puerta
    (0, 0.375, 0.1, 0.03, "farol", 6.0, 2)]                                           # la lámpara


def _ventanal():
    """Pared del ventanal: ladrillo alrededor de un hueco grande con marco de hierro, sin vidrio."""
    y = 3.1
    p = [_pared(VX0 - 1.0, y, 0), _pared(VX1 + 1.0, y, 0)]                   # machones a los lados
    for x in (VX0 + 1.0, VX1 - 1.0):
        p.append(_pared(x, y, 0, HZ + VZ0 - 1.0, "brick-plain-1"))           # antepecho
        p.append(_pared(x, y, 0, HZ + VZ1, "brick-plain-1"))                 # dintel
    ancho, alto = VX1 - VX0, VZ1 - VZ0
    cx, cz = (VX0 + VX1) / 2, HZ + (VZ0 + VZ1) / 2
    for k in range(5):                                                       # montantes
        g = 0.07 if k in (0, 4) else 0.04
        p.append(cubo((VX0 + ancho * k / 4, y, cz), (g, 0.06, alto), "negro", "ninguna"))
    for z, g in ((VZ0, 0.07), (VZ0 + 0.8, 0.035), (VZ0 + 1.6, 0.035), (VZ1, 0.07)):   # travesaños
        p.append(cubo((cx, y, HZ + z), (ancho, 0.06, g), "negro", "ninguna"))
    p.append(cubo((cx, 2.93, HZ + VZ0 + 0.02), (ancho + 0.2, 0.22, 0.04), "madera", "ninguna"))   # repisa
    return p


def _apartamento():
    p = []
    for sx in (-1.5, 1.5):                                   # suelo y techo (losas del MegaKit)
        for sy in (-1.5, 1.5):
            p.append(modelo(MK + "floor-4x4", (sx, sy, HZ - 0.075), largo=3, anim="ninguna"))
            p.append(modelo(MK + "floor-4x4", (sx, sy, HZ + ALTO), largo=3, anim="ninguna"))
    for k in (-2, 0, 2):                                     # paredes de ladrillo visto
        p.append(_pared(k, -3.1, 180))
        p.append(_pared(3.1, k, -90))
        p.append(_pared(-3.1, k, 90))
    p += _ventanal()
    p += _armario()

    # --- muebles (furniture-kit) ---------------------------------------------------------
    p.append(modelo(FK + "bedsingle", CAMA, largo=2.1, rumbo=R_CAMA, anim="ninguna"))
    p.append(modelo(FK + "cabinetbeddrawer", MESA, alto=0.55, rumbo=90, anim="ninguna"))
    p.append(modelo(FK + "lamproundtable", (2.7, 1.99, HZ + 0.55), alto=0.42, anim="ninguna"))
    p.append(modelo(FK + "ruground", (0.0, -0.4, HZ + 0.004), largo=2.4, anim="ninguna"))
    p.append(modelo(FK + "loungesofa", (-2.6, -1.25, HZ), largo=1.8, rumbo=-90, anim="ninguna"))
    p.append(modelo(FK + "lampsquarefloor", (-2.7, -0.1, HZ), alto=1.55, anim="ninguna"))
    p.append(modelo(FK + "cabinettelevision", (2.72, -1.1, HZ), largo=1.5, rumbo=90, anim="ninguna"))
    p.append(modelo(FK + "televisionvintage", (2.72, -1.1, HZ + 0.58), largo=0.7, rumbo=90, anim="ninguna"))
    for k, m in enumerate(("kitchenfridge", "kitchencabinet", "kitchensink", "kitchenstove")):   # cocina
        p.append(modelo(FK + m, (-1.9 + 0.73 * k, -2.61 if k else -2.74, HZ), escala=1.7, anim="ninguna"))
    p.append(modelo(FK + "kitchencabinetupper", (-0.8, -2.8, HZ + 1.5), escala=1.7, anim="ninguna"))
    p.append(modelo(FK + "coatrackstanding", (0.7, -2.7, HZ), alto=1.7, anim="ninguna"))
    p.append(modelo(FK + "rugdoormat", (PX, -2.45, HZ + 0.004), largo=0.8, anim="ninguna"))
    p.append(modelo(FK + "cardboardboxclosed", (-2.6, 2.55, HZ), largo=0.55, rumbo=12, anim="ninguna"))
    p.append(modelo(FK + "cardboardboxclosed", (-2.55, 2.5, HZ + 0.73), largo=0.45, rumbo=-20, anim="ninguna"))
    p.append(modelo(FK + "ceilingfan", (0.0, 0.0, HZ + ALTO - 0.4), largo=1.5, anim="ninguna"))
    p.append(cilindro((0.0, 0.0, HZ + ALTO - 0.2), 0.02, 0.4, "negro", "ninguna"))

    p.append(cubo((2.97, -0.15, HZ + 1.75), (0.04, 0.78, 0.56), "dorado", "ninguna"))        # un cuadro
    p.append(cubo((2.95, -0.15, HZ + 1.75), (0.04, 0.66, 0.44), "noche", "ninguna"))

    # --- la puerta de tu apartamento, vista desde dentro -----------------------------------
    p.append(modelo(MK + "door-1", (PX, -2.9, HZ), anim="ninguna"))
    for dx in (-0.56, 0.56):
        p.append(cubo((PX + dx, -2.93, HZ + 1.14), (0.1, 0.14, 2.28), "madera", "ninguna"))
    p.append(cubo((PX, -2.93, HZ + 2.28), (1.22, 0.14, 0.1), "madera", "ninguna"))
    p.append(esfera((PX, -2.755, HZ + 1.5), 0.035, "farol", "ninguna", brillo=2.5))          # la mirilla
    # la luz del pasillo se cuela por debajo
    p.append(cubo((PX, -2.75, HZ + 0.012), (0.94, 0.02, 0.024), "farol", "ninguna", brillo=3.0))
    p.append(cubo((PX, -2.5, HZ + 0.011), (0.9, 0.36, 0.004), "ventana_calida", "ninguna", brillo=0.12))
    p.append(luz((PX, -2.6, HZ + 0.12), (1.0, 0.75, 0.45), 1.5, 0.05, "ninguna"))
    # el aire helado: motas que entran por debajo de la puerta
    motas = [esfera((PX + rnd.uniform(-0.42, 0.42), rnd.uniform(-3.1, -2.92), HZ + rnd.uniform(0.012, 0.05)),
                    rnd.uniform(0.01, 0.022), "blanco", "ninguna", brillo=rnd.uniform(0.25, 0.6))
             for _ in range(46)]
    p += grupo("aire", motas, (PX, -3.0, HZ))

    # luz de luna dentro, para que el loft no quede negro
    p.append(luz((0.4, 1.4, HZ + 2.5), (0.5, 0.6, 1.0), 22, 0.8, "ninguna"))
    p.append(luz((0.6, -1.6, HZ + 2.5), (0.5, 0.6, 1.0), 6, 0.8, "ninguna"))
    p.append(luz((-1.2, 0.9, HZ + 2.2), (0.5, 0.6, 1.0), 14, 0.6, "ninguna"))      # frente al armario

    # --- 1) dormido, con la manta hasta el pecho ------------------------------------------
    dormido = persona(P_DORMIDO, R_CAMA, "tu_dormido", "tumbado", ojos=False,
                      brazo_a=((0.3, -0.04, 1.04), (0.12, -0.14, 0.95)),
                      brazo_b=((-0.3, -0.04, 1.04), (-0.1, -0.14, 0.9)))
    dormido += grupo("tu_dormido", [cubo((ALMOHADA[0] - 1.3, ALMOHADA[1], Z_COLCHON + 0.14), (1.0, 0.82, 0.28),
                                         "naranja_osc", "ninguna")], P_DORMIDO)
    p += dormido
    # el celular en la mesa de noche con la foto
    p += pantalla(CEL, 84, [
        ("YO", 0.5, 0.13, 4.5),
        ("Foto", 0.36, 0.07, 2.5),
        ("hace 1 min", -0.4, 0.07, 3.5),
        ("Enviado desde\ntu número", -0.6, 0.055, 2.5),
    ], id="cel1", rects=_thumb_cama(-0.02, 0.64, 0.5))
    p += grupo("luz_cel1", [luz((CEL[0], CEL[1], CEL[2] + 0.14), (0.55, 0.65, 1.0), 1.4, 0.03, "ninguna")],
               CEL)

    # --- 2) sentado en la cama, mirando el celular ----------------------------------------
    sentado = persona(P_SENTADO, R_CAMA, "tu_sentado", "sentado",
                      brazo_a=((0.27, -0.12, 0.4), (0.07, -0.35, 0.37)),
                      brazo_b=((-0.27, -0.12, 0.4), (-0.07, -0.35, 0.37)))
    sentado += grupo("tu_sentado", [cubo(local(P_SENTADO, R_CAMA, (0, -0.55, 0.1)), (0.95, 0.82, 0.22),
                                         "naranja_osc", "ninguna")], P_SENTADO)
    p += aparcar(sentado)
    cel2 = pantalla(CEL2, 90, [("YO", 0.6, 0.1, 4.0), ("hace 1 min", -0.62, 0.07, 3.0)], id="cel2",
                    rects=_thumb_cama(0.0, 0.72, 0.9), inclina=28)
    cel2 += grupo("cel2", [luz((CEL2[0] - 0.05, CEL2[1], CEL2[2] + 0.16), (0.55, 0.65, 1.0), 1.6, 0.03,
                               "ninguna")], CEL2)
    p += aparcar(cel2)
    # la segunda foto: el pasillo con la luz encendida, y debajo el mensaje
    cel3 = pantalla(CEL2, 90, inclina=28, textos=[
        ("YO", 0.55, 0.11, 4.5),
        ("NO ABRAS LA PUERTA.", -0.17, 0.072, 4.5),
        ("EL QUE ESTÁ AFUERA\nNO SOY YO", -0.45, 0.072, 4.5),
    ], id="cel3", hora="2:15", rects=THUMB_PASILLO)
    cel3 += grupo("cel3", [luz((CEL2[0] - 0.05, CEL2[1], CEL2[2] + 0.16), (0.6, 0.68, 1.0), 1.6, 0.03,
                               "ninguna")], CEL2)
    p += aparcar(cel3)

    # --- 4) de pie ante la puerta, con una mano apoyada para mirar por la mirilla ----------
    p += aparcar(persona(P_PUERTA, 0, "tu_puerta",
                         brazo_a=((0.3, -0.16, 1.2), (0.24, -0.36, 1.42))))

    # --- 6) junto al ventanal con el celular en la mano ------------------------------------
    p += aparcar(persona(P_CEL, R_CEL, "tu_cel", brazo_a=((0.28, -0.1, 1.04), (0.1, -0.4, 1.07))))
    cel6 = pantalla(CEL6, R_CEL + 180, [
        ("YO", 0.55, 0.11, 4.5),
        ("Foto - ahora", 0.42, 0.06, 3.0),
        ("ESCÓNDETE\nCONMIGO", -0.38, 0.115, 5.0),
    ], id="cel6", color="pantalla", hora="2:16", brillo=0.13, rects=[
        (0, 0.12, 0.56, 0.4, "acero", 0.5, 0),
        (-0.12, 0.16, 0.18, 0.24, "vidrio", 1.6, 1),                                      # la ventana
        (0.1, 0.07, 0.07, 0.22, "noche", 0, 1), (0.1, 0.21, 0.06, 0.06, "noche", 0, 1),   # tú
        (0.06, 0.1, 0.03, 0.045, "blanco", 4.0, 2)])                                      # tu celular
    cel6 += grupo("cel6", [luz((CEL6[0], CEL6[1], CEL6[2] + 0.16), (1.0, 0.3, 0.25), 1.6, 0.03, "ninguna")],
                  CEL6)
    p += aparcar(cel6)

    # --- 7) en medio del loft: el celular se apaga -----------------------------------------
    p += aparcar(persona(P_CENTRO, R_CENTRO, "tu_centro", brazo_a=((0.28, -0.08, 1.04), (0.2, -0.28, 0.96))))
    p += aparcar(grupo("tu_centro", [cubo(CEL7, (0.085, 0.16, 0.012), "negro", "ninguna",
                                          (0, 0, R_CENTRO))], P_CENTRO))
    p += aparcar(grupo("cel7_on", [
        cubo((CEL7[0], CEL7[1], CEL7[2] + 0.008), (0.075, 0.148, 0.004), "pantalla", "ninguna",
             (0, 0, R_CENTRO), brillo=2.5),
        luz((CEL7[0], CEL7[1], CEL7[2] + 0.18), (1.0, 0.3, 0.25), 2.2, 0.03, "ninguna")], CEL7))
    return p


# =============================================================================
# PASILLO del edificio: de tu puerta (al fondo) hacia -Y
# =============================================================================
HUELLAS = [(PX + (0.14 if k % 2 else -0.14), -25.6 + 0.72 * k) for k in range(31)]
PUERTAS_IZQ, PUERTAS_DER = (-7.2, -13.2, -19.2, -25.0), (-10.2, -16.2, -22.2)


def _huella(x, y, lado):
    """Una huella mojada que camina hacia tu puerta (+Y): planta, talón y un brillo de agua."""
    z = HZ + 0.008
    return [esfera((x, y + 0.09, z), (0.2, 0.33, 0.012), "noche", "aparecer"),
            esfera((x, y - 0.19, z), (0.15, 0.16, 0.012), "noche", "aparecer"),
            esfera((x + lado * 0.03, y + 0.11, z + 0.006), (0.06, 0.13, 0.006), "vidrio", "aparecer", brillo=0.9)]


def _puerta_pasillo(x, y, rumbo, numero, rot_texto):
    """Puerta de vecino en una pared lateral (MegaKit door-1) con marco y número."""
    s = 1 if rumbo > 0 else -1                       # hacia dónde queda el interior del pasillo
    p = [modelo(MK + "door-1", (x, y, HZ), rumbo=rumbo, anim="ninguna")]
    for dy in (-0.56, 0.56):
        p.append(cubo((x, y + dy, HZ + 1.14), (0.12, 0.1, 2.28), "madera", "ninguna"))
    p.append(cubo((x, y, HZ + 2.28), (0.12, 1.22, 0.1), "madera", "ninguna"))
    p.append(texto3d(numero, (x + s * 0.15, y, HZ + 1.62), 0.11, "dorado", rot_texto, 1.2, anim="ninguna"))
    return p


def _pasillo():
    p = []
    largo = PAS_Y0 - PAS_Y1
    cy = (PAS_Y0 + PAS_Y1) / 2
    for k in range(12):                                      # suelo y techo
        y = PAS_Y0 - 1 - 2 * k
        p.append(modelo(MK + "floor-2x2", (PX, y, HZ - 0.1), anim="ninguna"))
        p.append(modelo(MK + "floor-2x2", (PX, y, HZ + ALTO_PAS), anim="ninguna"))
        # zócalo verde del MegaKit en las dos paredes
        p.append(modelo(MK + "trim-wall-guard", (PX - 0.84, y, HZ), rumbo=90, anim="ninguna"))
        p.append(modelo(MK + "trim-wall-guard", (PX + 0.84, y, HZ), rumbo=-90, anim="ninguna"))
    for s in (-1, 1):                                        # paredes
        p.append(cubo((PX + s * 1.0, cy, HZ + ALTO_PAS / 2), (0.2, largo, ALTO_PAS), "arena", "ninguna"))
    p.append(cubo((PX, PAS_Y1 - 0.1, HZ + ALTO_PAS / 2), (2.2, 0.2, ALTO_PAS), "arena", "ninguna"))
    p.append(cubo((PX, PAS_Y0 + 0.02, HZ + ALTO_PAS / 2), (2.2, 0.06, ALTO_PAS), "arena", "ninguna"))
    # tu puerta, al fondo del pasillo
    p.append(modelo(MK + "door-1", (PX, PAS_Y0 - 0.1, HZ), anim="ninguna"))
    for dx in (-0.56, 0.56):
        p.append(cubo((PX + dx, PAS_Y0 - 0.06, HZ + 1.14), (0.1, 0.12, 2.28), "madera", "ninguna"))
    p.append(cubo((PX, PAS_Y0 - 0.06, HZ + 2.28), (1.22, 0.12, 0.1), "madera", "ninguna"))
    p.append(texto3d("6F", (PX, PAS_Y0 - 0.26, HZ + 1.72), 0.12, "dorado", (90, 0, 0), 1.5, anim="ninguna"))
    p.append(modelo(FK + "rugdoormat", (PX, PAS_Y0 - 0.55, HZ + 0.004), largo=0.8, anim="ninguna"))
    # puertas de los vecinos
    for k, y in enumerate(PUERTAS_IZQ):
        p += _puerta_pasillo(PX - 0.88, y, 90, "6" + "ECAG"[k], (90, 0, 90))
    for k, y in enumerate(PUERTAS_DER):
        p += _puerta_pasillo(PX + 0.88, y, -90, "6" + "DBH"[k], (90, 0, -90))
    # salida a la escalera, al otro extremo, con su letrero
    p.append(modelo(MK + "door-1", (PX, PAS_Y1 + 0.1, HZ), rumbo=180, anim="ninguna"))
    p.append(cubo((PX, PAS_Y1 + 0.05, HZ + 2.42), (0.62, 0.05, 0.2), "negro", "ninguna"))
    p.append(texto3d("SALIDA", (PX, PAS_Y1 + 0.09, HZ + 2.42), 0.13, (0.25, 1.0, 0.45), (90, 0, 180), 4.0,
                     anim="ninguna"))
    p.append(luz((PX, PAS_Y1 + 0.5, HZ + 2.3), (0.25, 1.0, 0.45), 3, 0.1, "ninguna"))
    # lámparas de techo: solo una está encendida (y parpadea)
    for y in (-6.2, -12.2, -18.2, -24.2):
        p.append(modelo(FK + "lampsquareceiling", (PX, y, HZ + ALTO_PAS - 0.28), alto=0.28, anim="ninguna"))
    p += grupo("luz_pasillo", [
        cubo((LAMPARA[0], LAMPARA[1], LAMPARA[2] - 0.3), (0.22, 0.22, 0.04), "farol", "ninguna", brillo=8.0),
        luz((LAMPARA[0], LAMPARA[1], LAMPARA[2] - 0.5), (1.0, 0.8, 0.5), 38, 0.12, "ninguna")], LAMPARA)
    p.append(luz((PX, -20.5, HZ + 2.2), (0.5, 0.6, 1.0), 2.0, 0.6, "ninguna"))        # un resto de luz
    p.append(luz((PX, -5.5, HZ + 2.2), (0.5, 0.6, 1.0), 1.5, 0.6, "ninguna"))
    # detalles: extintor, felpudos, una caja, una planta seca
    p.append(cilindro((PX + 0.82, -8.6, HZ + 1.05), 0.07, 0.42, "rojo", "ninguna"))
    p.append(cubo((PX + 0.85, -8.6, HZ + 1.32), (0.05, 0.05, 0.08), "negro", "ninguna"))
    p.append(modelo(FK + "rugdoormat", (PX - 0.55, -13.2, HZ + 0.004), largo=0.75, rumbo=90, anim="ninguna"))
    p.append(modelo(FK + "rugdoormat", (PX + 0.55, -16.2, HZ + 0.004), largo=0.75, rumbo=90, anim="ninguna"))
    p.append(modelo(FK + "cardboardboxclosed", (PX + 0.62, -21.2, HZ), largo=0.45, rumbo=15, anim="ninguna"))
    p.append(modelo(FK + "pottedplant", (PX - 0.62, -26.6, HZ), alto=1.1, anim="ninguna"))
    return p


def _mirilla(cam, objetivo):
    """Viñeta redonda de la mirilla: un anillo de cilindros negros delante de la cámara. Quedan a
    más de 1 m (los subtítulos flotan a 1 m y se ven por encima) y la cámara no se mueve."""
    f = [objetivo[i] - cam[i] for i in range(3)]
    n = math.sqrt(sum(c * c for c in f))
    f = [c / n for c in f]
    u = (f[1], -f[0], 0.0)                                   # derecha
    nu = math.hypot(u[0], u[1])
    u = (u[0] / nu, u[1] / nu, 0.0)
    v = (u[1] * f[2] - u[2] * f[1], u[2] * f[0] - u[0] * f[2], u[0] * f[1] - u[1] * f[0])   # arriba
    D, R, r, L, N = 1.75, 0.6, 0.578, 3.2, 32
    c0 = [cam[i] + f[i] * D for i in range(3)]
    p = []
    for k in range(N):
        a = 2 * math.pi * k / N
        rad = [math.cos(a) * u[i] + math.sin(a) * v[i] for i in range(3)]
        tan = [-math.sin(a) * u[i] + math.cos(a) * v[i] for i in range(3)]
        c = [c0[i] + rad[i] * (r + R) for i in range(3)]
        p.append(segmento([c[i] - tan[i] * L / 2 for i in range(3)], [c[i] + tan[i] * L / 2 for i in range(3)],
                          R, "negro", "ninguna"))
    return aparcar(grupo("mirilla", p, c0))


# =============================================================================
# ESCALERA DE INCENDIOS: por fuera del ventanal, pegada a la fachada (y = 3.2)
# =============================================================================
FE_X0, FE_X1, FE_Y0, FE_Y1 = -2.6, 2.8, 3.2, 4.5
HUECO = (-1.6, 0.4)                       # trampilla por la que llega el tramo de abajo
TR_X0, TR_X1 = 1.4, -1.6                  # cada tramo sube 3 m de derecha a izquierda
HIERRO = "acero"


def _plataforma(z, id=None):
    p = []
    for k in range(13):                                      # rejilla de pletinas
        y = FE_Y0 + 0.07 + 0.1 * k
        tramos = [(FE_X0, FE_X1)] if y < 3.86 else [(FE_X0, HUECO[0]), (HUECO[1], FE_X1)]
        for xa, xb in tramos:
            p.append(cubo(((xa + xb) / 2, y, z - 0.015), (xb - xa, 0.06, 0.03), HIERRO, "ninguna"))
    for x in (FE_X0, HUECO[0], HUECO[1], FE_X1):             # vigas
        p.append(cubo((x, (FE_Y0 + FE_Y1) / 2, z - 0.07), (0.06, FE_Y1 - FE_Y0, 0.08), HIERRO, "ninguna"))
    for y in (FE_Y0 + 0.03, FE_Y1):
        p.append(cubo(((FE_X0 + FE_X1) / 2, y, z - 0.07), (FE_X1 - FE_X0, 0.06, 0.08), HIERRO, "ninguna"))
    for x in (FE_X0 + 0.1, 1.0, FE_X1 - 0.1):                # tornapuntas contra la fachada
        p.append(segmento((x, FE_Y1, z - 0.1), (x, FE_Y0 + 0.02, z - 1.0), 0.025, HIERRO, "ninguna"))
    # baranda: pasamanos, larguero y barrotes
    for zz, r in ((1.0, 0.028), (0.5, 0.016)):
        p.append(segmento((FE_X0, FE_Y1, z + zz), (FE_X1, FE_Y1, z + zz), r, HIERRO, "ninguna"))
        for x in (FE_X0, FE_X1):
            p.append(segmento((x, FE_Y0 + 0.05, z + zz), (x, FE_Y1, z + zz), r, HIERRO, "ninguna"))
    n = int((FE_X1 - FE_X0) / 0.18)
    for k in range(n + 1):
        x = FE_X0 + (FE_X1 - FE_X0) * k / n
        p.append(cilindro((x, FE_Y1, z + 0.5), 0.024 if k % 5 == 0 else 0.011, 1.0, HIERRO, "ninguna"))
    for x in (FE_X0, FE_X1):
        for y in (3.55, 3.9, 4.2):
            p.append(cilindro((x, y, z + 0.5), 0.011, 1.0, HIERRO, "ninguna"))
    return grupo(id, p, (FE_X0, FE_Y0, z)) if id else p


def _tramo(z0, id=None):
    """Un tramo de escalera de hierro: zancas, 11 peldaños y pasamanos."""
    p = []
    for y in (3.92, 4.45):
        p.append(segmento((TR_X0, y, z0), (TR_X1, y, z0 + 3), 0.035, HIERRO, "ninguna"))
        p.append(segmento((TR_X0, y, z0 + 0.95), (TR_X1, y, z0 + 3.95), 0.024, HIERRO, "ninguna"))
        for k in (0, 3, 6, 9, 12):
            x = TR_X0 + (TR_X1 - TR_X0) * k / 12
            p.append(cilindro((x, y, z0 + 3 * k / 12 + 0.475), 0.014, 0.95, HIERRO, "ninguna"))
    for k in range(1, 12):
        x = TR_X0 + (TR_X1 - TR_X0) * k / 12
        p.append(cubo((x, 4.185, z0 + 3 * k / 12), (0.24, 0.5, 0.025), HIERRO, "ninguna"))
    return grupo(id, p, (TR_X1, 4.185, z0 + 3)) if id else p


MACETA = (-2.25, 3.6, HZ)
COLGANTE = (-0.35, 3.55, HZ + 2.9)        # un cubo de lata colgado de la plataforma de arriba


def _escalera_incendios():
    p = _plataforma(HZ - 3) + _plataforma(HZ, "fe_plat") + _plataforma(HZ + 3)
    p += _tramo(HZ - 6) + _tramo(HZ - 3, "fe_baja") + _tramo(HZ, "fe_sube")
    p += grupo("maceta", [modelo(FK + "pottedplant", MACETA, alto=0.62, anim="ninguna")], MACETA)
    p += grupo("colgante", [cilindro((COLGANTE[0], COLGANTE[1], COLGANTE[2] - 0.45), 0.012, 0.9, "negro", "ninguna"),
                            cilindro((COLGANTE[0], COLGANTE[1], COLGANTE[2] - 1.03), 0.15, 0.26, "concreto", "ninguna"),
                            cilindro((COLGANTE[0], COLGANTE[1], COLGANTE[2] - 0.9), 0.16, 0.03, "negro", "ninguna")],
               COLGANTE)
    # el ala del edificio a la izquierda del ventanal: fachada de ladrillo que mira hacia +X
    for piso in range(-3, 3):
        for k, y in enumerate((4.2, 6.2)):
            ventana = k == 1 and piso in (-1, 1)
            p.append(modelo(MK + ("brick-window-trim" if ventana else "brick-plain-3"),
                            (-2.9, y, HZ + 3 * piso), rumbo=90, anim="ninguna"))
    p.append(cubo((-6.0, 5.2, HZ), (6.0, 4.0, 18.0), "ladrillo", "ninguna"))
    # la ventana del vecino de abajo está encendida: su luz sube entre los peldaños
    p.append(cubo((-2.78, 6.2, HZ - 1.5), (0.03, 0.9, 1.7), "ventana_calida", "ninguna", brillo=2.0))
    p += grupo("luz_abajo", [luz((-1.4, 5.4, HZ - 1.6), (1.0, 0.68, 0.38), 90, 0.3, "ninguna")],
               (-1.4, 5.4, HZ - 1.6))
    # la luna, por fuera: perfila el hierro contra la niebla
    p.append(luz((1.5, 7.5, HZ + 5.5), (0.5, 0.62, 1.0), 380, 1.0, "ninguna"))
    return p


# =============================================================================
# LA CIUDAD: el edificio de enfrente (módulos del MegaKit), vecinos, torres y la calle
# =============================================================================
Y_ENF = 15.2                              # fachada de enfrente (la calle mide 12 m)
COLUMNAS = [("brick-window-trim", -5, 2), ("metal-window", -2, 4), ("brick-window-square-single", 1, 2),
            ("brick-window-square-single", 3, 2), ("metal-window", 6, 4), ("brick-window-trim", 9, 2)]
# ventanas encendidas: (columna, piso, color, brillo)
ENCENDIDAS = [(4, 6, "ventana_calida", 0.9), (3, 7, "ventana_calida", 1.2), (5, 5, "ventana_calida", 1.3),
              (1, 8, "vidrio", 0.9), (0, 7, "ventana_calida", 1.2), (2, 4, "ventana_roja", 1.0),
              (1, 3, "ventana_calida", 1.0), (0, 5, "ventana_roja", 0.8)]


def _luz_ventana(x, z, ancho, color, brillo):
    """Una ventana encendida: un plano que brilla delante del vidrio y, encima, sus montantes."""
    y = Y_ENF - 0.03
    w, h, zc = (3.3, 2.2, z + 1.5) if ancho == 4 else (0.9, 1.7, z + 1.5)
    p = [cubo((x, y, zc), (w, 0.02, h), color, "ninguna", brillo=brillo)]
    cortes = (-w / 6, w / 6) if ancho == 4 else (0.0,)
    for dx in cortes:
        p.append(cubo((x + dx, y - 0.02, zc), (0.06, 0.03, h), "negro", "ninguna"))
    p.append(cubo((x, y - 0.02, zc - (0.3 if ancho == 4 else 0.0)), (w, 0.03, 0.06), "negro", "ninguna"))
    p.append(cubo((x, y - 0.03, zc + h * 0.32), (w, 0.03, h * 0.36), "fachada", "ninguna"))    # persiana a medias
    return p


def _ciudad():
    p = []
    # --- el edificio de enfrente, por módulos: 16 m de ancho y 10 pisos --------------------
    for x in range(-5, 10, 2):
        p.append(modelo(MK + "metal-firstfloor-window", (x, Y_ENF + 0.09, 0), anim="ninguna"))
        p.append(modelo(MK + "cornice-brick-center", (x, Y_ENF + 0.2, 30), anim="ninguna"))
    for piso in range(1, 10):
        for m, x, _ in COLUMNAS:
            p.append(modelo(MK + m, (x, Y_ENF + 0.1, 3 * piso), anim="ninguna"))
    p.append(cubo((2, Y_ENF + 6.3, 15), (16, 12, 30), "ladrillo", "ninguna"))
    for col, piso, color, brillo in ENCENDIDAS:
        m, x, ancho = COLUMNAS[col]
        p += _luz_ventana(x, 3 * piso, ancho, color, brillo)
    for x, piso in ((-5, 6), (9, 7), (1, 5), (3, 8)):                    # aires acondicionados
        p.append(modelo(MK + "prop-acunit", (x, Y_ENF - 0.16, 3 * piso + 0.45), anim="ninguna"))
    p.append(modelo(KK + "watertower", (6.5, Y_ENF + 5, 30), alto=5.5, anim="ninguna"))
    # --- vecinos: edificios enteros del MegaKit --------------------------------------------
    p.append(modelo(MK + "building-large-2", (-16.6, Y_ENF + 8.0, 0), anim="ninguna"))
    p.append(modelo(MK + "building-small-1", (16.4, Y_ENF + 4.96, 0), anim="ninguna"))
    p.append(modelo(MK + "building-medium-2-001", (30.4, Y_ENF + 5.96, 0), anim="ninguna"))
    p.append(modelo(MK + "building-medium-2-001", (-34.6, Y_ENF + 5.96, 0), anim="ninguna"))
    p.append(modelo(KK + "watertower", (14.0, Y_ENF + 7, 17), alto=5.0, anim="ninguna"))
    p.append(modelo(MK + "building-large-2", (20.0, 48.0, 0), anim="ninguna"))      # segunda fila
    p.append(modelo(MK + "building-medium-2-001", (-8.0, 50.0, 0), escala=1.25, anim="ninguna"))
    # --- torres al fondo (city-kit-commercial), dentro de la niebla -------------------------
    torres = [("building-skyscraper-d", -46, 62, 64), ("building-skyscraper-b", -22, 78, 78),
              ("building-skyscraper-a", 2, 84, 60), ("building-skyscraper-e", 34, 70, 70),
              ("building-skyscraper-c", 58, 58, 56), ("building-skyscraper-d", 78, 82, 84),
              ("building-m", 44, 96, 50), ("building-skyscraper-b", -64, 90, 66)]
    for m, x, y, alto in torres:
        p.append(modelo(CC + m, (x, y, 0), alto=alto, rumbo=rnd.choice((0, 90, 180)), anim="ninguna"))
        for _ in range(4):                                                # alguna ventana encendida
            p.append(cubo((x + rnd.uniform(-4, 4), y - alto * 0.125, rnd.uniform(14, alto - 6)), (1.6, 0.2, 1.2),
                          rnd.choice(("ventana_calida", "ventana_calida", "ventana_roja")), "ninguna",
                          brillo=3.0))
    # --- la calle, 18 m más abajo -----------------------------------------------------------
    for k in range(-9, 10):
        p.append(modelo(MK + "street-2lane", (6 * k, 9.2, -0.15), anim="ninguna"))
    p.append(cubo((0, 9.2, -0.4), (400, 400, 0.3), "asfalto", "ninguna"))
    for k, x in enumerate((-30, -12, 6, 24)):
        y, giro = ((5.6, 90) if k % 2 else (12.8, -90))
        p.append(modelo(KK + "streetlight", (x, y, 0), alto=5.6, rumbo=giro, anim="ninguna"))
        p.append(luz((x, y + (1.2 if k % 2 else -1.2), 5.2), (1.0, 0.72, 0.42), 260, 0.3, "ninguna"))
    for m, x, y, giro in (("car-taxi", -9, 7.4, 90), ("car-sedan", 4, 11.0, -90), ("car-stationwagon", 19, 7.4, 90),
                          ("car-hatchback", -24, 11.0, -90)):
        p.append(modelo(KK + m, (x, y, -0.15), largo=4.3, rumbo=giro, anim="ninguna"))
    return p


# La cámara «dentro del armario» va en realidad pegada a la rendija por fuera, y los bordes de las
# puertas son dos paneles negros a 1.15 m de ella: los rótulos y subtítulos flotan a 1 m de la
# cámara, y cualquier cosa más cercana los taparía.
OJOS_CEL = local(P_CEL, R_CEL, (0.05, -0.28, 1.34))          # tu mirada sobre el celular (de pie)
CAM_ARMARIO = (ARM_X + 0.26, ARM_Y - 0.06, HZ + 1.45)
MIRA_ARMARIO = (P_CEL[0], P_CEL[1], HZ + 1.25)
CAM_MIRILLA, MIRA_MIRILLA = MIRILLA, (PX, -12.0, HZ + 0.35)


def _marco_pov():
    dx, dy = MIRA_ARMARIO[0] - CAM_ARMARIO[0], MIRA_ARMARIO[1] - CAM_ARMARIO[1]
    n = math.hypot(dx, dy)
    dx, dy = dx / n, dy / n
    px, py = -dy, dx
    giro = math.degrees(math.atan2(py, px))
    cx, cy = CAM_ARMARIO[0] + 1.15 * dx, CAM_ARMARIO[1] + 1.15 * dy
    p = []
    for s, hueco in ((1, 0.2), (-1, 0.24)):
        d = s * (hueco + 0.6)
        p.append(cubo((cx + d * px, cy + d * py, CAM_ARMARIO[2]), (1.2, 0.02, 3.0), "negro", "ninguna", (0, 0, giro)))
        d = s * (hueco + 0.012)
        p.append(cubo((cx + d * px - 0.01 * dx, cy + d * py - 0.01 * dy, CAM_ARMARIO[2]), (0.024, 0.02, 3.0),
                      "madera", "ninguna", (0, 0, giro)))
    return aparcar(grupo("marco_pov", p, (cx, cy, CAM_ARMARIO[2])))


ESCENARIO = (_apartamento() + _pasillo() + _escalera_incendios() + _ciudad() + _marco_pov()
             + _mirilla(CAM_MIRILLA, MIRA_MIRILLA))


def _vibra(id, t0, paso=0.02):
    return [{"id": id, "t": t0 + paso * k, "dur": 0.08, "girar": (0, 0, g), "suave": "lineal"}
            for k, g in enumerate(VIBRA)]


def _parpadeo(id, *ts, apagada=0.025):
    """La luz se apaga un instante en cada t (fracción de la escena)."""
    out = []
    for t in ts:
        out += llevar(id, t=t) + traer(id, t=t + apagada)
    return out


def _balancea(id, t, grados, paso=0.045):
    """Lo que cuelga se queda oscilando tras la sacudida (los giros suman cero)."""
    return [{"id": id, "t": t + paso * k, "durf": paso, "girar": (0, grados * f, 0), "suave": "suave"}
            for k, f in enumerate((0.5, -0.9, 0.7, -0.4, 0.1))]


def _tiembla(id, t, amp=0.03, eje=2, paso=0.011):
    """El hierro da una sacudida corta y se queda quieto (los movimientos suman cero)."""
    out = []
    for k, f in enumerate((-1.0, 1.7, -1.5, 1.3, -1.0, 0.8, -0.5, 0.2)):
        mov = [0, 0, 0]
        mov[eje] = amp * f
        out.append({"id": id, "t": t + paso * k, "dur": 0.07, "mover": tuple(mov), "suave": "lineal"})
    return out


ESCENAS = [
    # 1a ─ Gancho: duermes y el celular vibra ───────────────────────────────
    {
        "es": "Son las 2:14. Tu celular vibra.",
        "en": "It's 2:14. Your phone buzzes.",
        "camara": mira((ALMOHADA[0] - 2.08, ALMOHADA[1] + 0.335, HZ + 2.35), (ALMOHADA[0] - 0.28, ALMOHADA[1] + 0.485, HZ + 0.6)),
        "camara_fin": mira((ALMOHADA[0] - 1.83, ALMOHADA[1] + 0.385, HZ + 2.25), (ALMOHADA[0] - 0.28, ALMOHADA[1] + 0.505, HZ + 0.58)),
        "acciones": _vibra("cel1", 0.42, 0.03),
        "sonidos": [{"tipo": "estatica", "t": 0.1}],
    },
    # 1b ─ La foto, de cerca ─────────────────────────────────────────────────
    {
        "es": "Te llegó una foto… tuya, durmiendo. Enviada hace un minuto. Desde tu propio número.",
        "en": "You got a photo… of you, sleeping. Sent one minute ago. From your own number.",
        # desde el lado de la pared y mirando hacia el loft: los subtítulos y avisos flotan a 1 m
        # de la cámara, así que detrás del celular tiene que quedar el suelo (lejos), no la pared
        "camara": mira((CEL[0] + 0.22, CEL[1] - 0.03, CEL[2] + 0.22), (CEL[0] - 0.065, CEL[1], CEL[2])),
        "corte": True,
        "camara_fin": mira((CEL[0] + 0.19, CEL[1] - 0.01, CEL[2] + 0.19), (CEL[0] - 0.065, CEL[1], CEL[2])),
        "acciones": _vibra("cel1", 0.3),
        "avisos": [{"es": "DESDE TU NÚMERO", "en": "FROM YOUR NUMBER", "t": (0.5, 0.97)}],
        "sonidos": [{"tipo": "latido", "t": 0.6}],
    },
    # 2a ─ La miras de cerca (sentado en la cama) ────────────────────────────
    {
        "es": "La miras de cerca. Está tomada desde la esquina de tu cuarto. Desde el armario.",
        "en": "You look closer. It was taken from the corner of your room. From the closet.",
        "camara": mira((P_SENTADO[0] - 1.75, P_SENTADO[1] + 1.485, HZ + 1.05), (P_SENTADO[0] - 0.15, P_SENTADO[1] + 0.1, HZ + 1.0)),
        "corte": True,
        "camara_fin": mira((P_SENTADO[0] - 1.35, P_SENTADO[1] + 1.185, HZ + 1.1), (P_SENTADO[0] - 0.15, P_SENTADO[1] + 0.05, HZ + 1.05)),
        "acciones": llevar("tu_dormido", "cel1", "luz_cel1") + traer("tu_sentado", "cel2"),
        "sonidos": [{"tipo": "susurro", "t": 0.8}],
    },
    # 2b ─ El armario, entreabierto ──────────────────────────────────────────
    {
        "es": "Huele a ropa húmeda. Y la puerta del armario está abierta… unos centímetros.",
        "en": "It smells of damp clothes. And the closet door is open… a few inches.",
        "camara": mira((0.4, -1.5, HZ + 0.95), (RENDIJA[0], RENDIJA[1] - 0.1, HZ + 1.1)),
        "corte": True,
        "camara_fin": mira((-0.3, -1.45, HZ + 0.95), (RENDIJA[0], RENDIJA[1] - 0.1, HZ + 1.15)),
        "acciones": [{"id": "puerta_arm", "t": 0.7, "dur": 1.0, "girar": (0, 0, 6), "suave": "suave"}],
        "sonidos": [{"tipo": "latido", "t": 0.62}],
    },
    # 3a ─ Otra foto: el pasillo, y el mensaje ───────────────────────────────
    {
        "es": "Vibra otra vez. Ahora es el pasillo de tu edificio.",
        "en": "It buzzes again. Now it's the hallway of your building.",
        # cámara rasante y celular inclinado: tras él quedan los pies de la cama y el suelo (a más
        # de 1 m), para que la manta no tape los subtítulos
        "camara": mira((CEL2[0] + 0.235, CEL2[1] - 0.02, CEL2[2] + 0.18), (CEL2[0] - 0.01, CEL2[1], CEL2[2] + 0.01)),
        "corte": True,
        "camara_fin": mira((CEL2[0] + 0.215, CEL2[1] - 0.01, CEL2[2] + 0.165), (CEL2[0] - 0.01, CEL2[1], CEL2[2] + 0.01)),
        "acciones": llevar("cel2") + traer("cel3") + _vibra("cel3", 0.06, 0.03),
        "sonidos": [{"tipo": "estatica", "t": 0.04}],
    },
    # 3b ─ El pasillo: la luz encendida ──────────────────────────────────────
    {
        "es": "La luz está encendida. A esta hora siempre está apagada. Debajo, un mensaje: «No abras la puerta. El que está afuera no soy yo».",
        "en": "The light is on. At this hour it's always off. Below, a message: 'Don't open the door. The one outside isn't me.'",
        "camara": mira((PX - 0.3, -26.0, HZ + 0.62), (PX, PAS_Y0, HZ + 1.5)),
        "corte": True,
        "camara_fin": mira((PX - 0.2, -24.2, HZ + 0.62), (PX, PAS_Y0, HZ + 1.5)),
        "acciones": _parpadeo("luz_pasillo", 0.16, 0.2, 0.52, 0.56, 0.86),
        "avisos": [{"es": "NO ESTÁS SOLO", "en": "YOU'RE NOT ALONE", "t": (0.62, 0.97)}],
        "sonidos": [{"tipo": "goteo", "t": 0.08}, {"tipo": "estatica", "t": 0.16}, {"tipo": "goteo", "t": 0.4},
                    {"tipo": "estatica", "t": 0.52}, {"tipo": "susurro", "t": 0.68}],
    },
    # 4a ─ Vas a la puerta (por encima del hombro) ───────────────────────────
    {
        "es": "Vas a la puerta. Entra un aire helado por debajo.",
        "en": "You go to the door. Freezing air comes in underneath.",
        "camara": mira((PX + 0.75, -0.75, HZ + 1.75), (PX - 0.05, -2.9, HZ + 1.15)),
        "corte": True,
        "camara_fin": mira((PX + 0.6, -1.1, HZ + 1.72), (PX - 0.05, -2.9, HZ + 1.15)),
        "acciones": llevar("tu_sentado", "cel3") + traer("tu_puerta")
                    + [{"id": "aire", "t": 0.3, "durf": 0.7, "velocidad": (0, 0.3, 0.035), "suave": "lineal"}],
        "sonidos": [{"tipo": "latido", "t": 0.3}, {"tipo": "susurro", "t": 0.5}],
    },
    # 4b ─ Por la mirilla: el pasillo vacío y las huellas ────────────────────
    {
        "es": "Miras por la mirilla: el pasillo está vacío. Pero hay huellas mojadas en el suelo. Todas llegan a tu puerta. Ninguna se va.",
        "en": "You look through the peephole: the hallway is empty. But there are wet footprints on the floor. They all reach your door. None leave.",
        "camara": mira(CAM_MIRILLA, MIRA_MIRILLA),
        "corte": True,
        "deriva": 0,
        "piezas": [dict(h, t=0.34 + 0.0125 * k, mudo=True)
                   for k, (x, y) in enumerate(HUELLAS) for h in _huella(x, y, 1 if k % 2 else -1)],
        "acciones": traer("mirilla") + _parpadeo("luz_pasillo", 0.2, 0.62, 0.66),
        "avisos": [{"es": "NINGUNA SE VA", "en": "NONE LEAVE", "t": (0.76, 0.97)}],
        "sonidos": [{"tipo": "goteo", "t": 0.36}, {"tipo": "goteo", "t": 0.5}, {"tipo": "goteo", "t": 0.64},
                    {"tipo": "latido", "t": 0.78}],
    },
    # 5 ─ La escalera de incendios ───────────────────────────────────────────
    {
        "es": "Afuera, en la escalera de incendios, el metal cruje. Luego otra vez. Alguien sube. Despacio.",
        "en": "Outside, on the fire escape, the metal creaks. Then again. Someone is coming up. Slowly.",
        "camara": mira((0.75, 0.0, HZ + 0.62), (-0.75, 4.2, HZ + 1.75)),
        "corte": True,
        "camara_fin": mira((0.55, 0.75, HZ + 0.66), (-0.85, 4.2, HZ + 1.7)),
        "acciones": llevar("tu_puerta", "mirilla")
                    + _tiembla("fe_baja", 0.34, 0.07) + _tiembla("fe_plat", 0.35, 0.03) + _balancea("colgante", 0.35, 12)
                    + _tiembla("fe_baja", 0.56, 0.09) + _tiembla("fe_plat", 0.57, 0.045) + _balancea("colgante", 0.57, 20, 0.04)
                    + _tiembla("fe_sube", 0.58, 0.04)
                    + _tiembla("fe_baja", 0.8, 0.11) + _tiembla("fe_plat", 0.81, 0.06) + _balancea("colgante", 0.81, 30, 0.036)
                    + _tiembla("fe_sube", 0.82, 0.07)
                    # la luz del vecino de abajo se tapa: algo pasa por delante
                    + _parpadeo("luz_abajo", 0.56, apagada=0.05) + llevar("luz_abajo", t=0.8)
                    + [{"id": "maceta", "t": 0.35, "dur": 0.1, "girar": (0, 5, 0), "suave": "lineal"},
                       {"id": "maceta", "t": 0.37, "dur": 0.2, "girar": (0, -5, 0), "suave": "suave"}],
        "avisos": [{"es": "SE ACERCA", "en": "IT'S COMING", "t": (0.62, 0.97)}],
        "sonidos": [{"tipo": "golpe", "t": 0.34}, {"tipo": "golpe", "t": 0.56}, {"tipo": "latido", "t": 0.7},
                    {"tipo": "golpe", "t": 0.8}, {"tipo": "latido", "t": 0.9}],
    },
    # 6a ─ Otra foto: tú, junto a la ventana ─────────────────────────────────
    {
        "es": "Tu celular vibra. Otra foto: tú, junto a la ventana, con el celular en la mano.",
        "en": "Your phone buzzes. Another photo: you, by the window, phone in hand.",
        "camara": mira((P_CEL[0] - 1.05, P_CEL[1] - 2.05, HZ + 1.2), (P_CEL[0] - 0.05, P_CEL[1], HZ + 1.1)),
        "corte": True,
        "camara_fin": mira((P_CEL[0] - 0.85, P_CEL[1] - 1.7, HZ + 1.25), (P_CEL[0] - 0.05, P_CEL[1], HZ + 1.15)),
        "acciones": traer("tu_cel", "cel6") + _vibra("cel6", 0.05),
        "sonidos": [{"tipo": "estatica", "t": 0.05}],
    },
    # 6b ─ La pantalla de cerca ──────────────────────────────────────────────
    {
        "es": "Es de ahora mismo. Y un mensaje:",
        "en": "It's from right now. And a message:",
        "camara": mira(OJOS_CEL, (CEL6[0], CEL6[1], CEL6[2] + 0.01)),
        "corte": True,
        "deriva": 0,
        "sonidos": [{"tipo": "susurro", "t": 0.35}],
    },
    # 6c ─ Desde dentro del armario ──────────────────────────────────────────
    {
        "es": "«Escóndete conmigo».",
        "en": "'Hide with me.'",
        "camara": mira(CAM_ARMARIO, MIRA_ARMARIO),
        "corte": True,
        "deriva": 0,
        "acciones": traer("marco_pov"),
        "avisos": [{"es": "TE ESTÁ VIENDO", "en": "IT'S WATCHING YOU", "t": (0.12, 0.97)}],
        "sonidos": [{"tipo": "golpe", "t": 0.3}],
    },
    # 7 ─ La decisión ────────────────────────────────────────────────────────
    {
        "es": "¿Qué haces? A: entras al armario con quien te manda las fotos. B: sales por la ventana a la escalera de incendios… donde alguien está subiendo. Comenta A o B para la parte 2.",
        "en": "What do you do? A: you get in the closet with whoever is sending the photos. B: you climb out the window onto the fire escape… where someone is coming up. Comment A or B for part 2.",
        "final": True,
        "camara": mira((2.62, -2.62, HZ + 0.5), (-0.03, 0.77, HZ + 2.24)),
        "corte": True,
        "camara_fin": mira((2.5, -2.47, HZ + 0.5), (-0.03, 0.77, HZ + 2.2)),
        "acciones": llevar("tu_cel", "cel6", "marco_pov") + traer("tu_centro", "cel7_on") + llevar("cel7_on", t=0.2)
                    + [{"id": "puerta_arm", "t": 0.3, "dur": 0.08, "girar": (0, 0, 3), "suave": "lineal"},
                       {"id": "puerta_arm", "t": 0.315, "dur": 0.12, "girar": (0, 0, -3), "suave": "lineal"}]
                    + _tiembla("fe_plat", 0.55, 0.05) + _tiembla("fe_sube", 0.56, 0.06) + _balancea("colgante", 0.56, 22),
        "opciones": {"es": ["A) Te escondes en el armario", "B) Sales a la escalera de incendios"],
                     "en": ["A) Hide in the closet", "B) Take the fire escape"]},
        "opciones_t": 0.2,
        "cierre": {"es": "ELIGE EN LOS\nCOMENTARIOS\nPARA LA PARTE 2", "en": "CHOOSE IN\nTHE COMMENTS\nFOR PART 2"},
        "cierre_t": 0.8,
        "celebrar": False,
        "sonidos": [{"tipo": "latido", "t": 0.02}, {"tipo": "golpe", "t": 0.3}, {"tipo": "latido", "t": 0.4},
                    {"tipo": "golpe", "t": 0.55}, {"tipo": "latido", "t": 0.85}],
    },
]
