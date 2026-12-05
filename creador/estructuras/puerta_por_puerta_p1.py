"""Historia interactiva de terror: «Puerta por puerta» (parte 1).

Son las 2:14. Abajo suenan tres disparos y un grito. Justo entonces tu celular suena a todo
volumen: te llama Marta, la vecina de enfrente. Lo cortas, pero tarde: en la escalera, unos pasos
se detienen y empiezan a subir. Marta te escribe: «Va puerta por puerta. Toca y escucha si hay
alguien». Por la mirilla ves su sombra girando hacia tu puerta. Tres golpes suaves. Y el celular
vuelve a vibrar. Ya sabe que estás ahí. Al final el espectador elige: A) te escondes debajo de la
cama, B) sales por la ventana a la escalera de incendios.

Los disparos y el grito solo se OYEN. El intruso NO se ve nunca claro: es una silueta negra sin
rasgos, a contraluz de la lámpara del pasillo, vista por la mirilla. Sin armas ni sangre.

Los escenarios y el protagonista son los de «Desde tu número» (parte 1):
  - APARTAMENTO tipo loft, piso 4 en la historia (Downtown MegaKit), ventanal industrial en la pared +Y,
                cama con la cabecera en la pared derecha, cocina, sofá, tele y armario.
  - PASILLO     del edificio: sale de tu puerta hacia -Y, con puertas a los lados y una sola
                lámpara encendida que parpadea. Al fondo, la salida a la escalera.
  - ESCALERA DE INCENDIOS por fuera del ventanal y la CIUDAD enfrente.

El PROTAGONISTA («tú») está hecho con piezas propias (persona()). Hay una copia por pose; las que
no tocan esperan «aparcadas» 60 m más abajo y se traen o se llevan con una acción en cada corte.

Los sonidos propios de esta historia (disparo, grito, tono de llamada, toc en la puerta, vibración,
pisada) se sintetizan y se registran desde aquí, al final de la sección SONIDOS: así no hay que
tocar creador/sonido.py. Si pones grabaciones reales en sonidos/<tipo>/, se usan esas.
"""
import json
import math
import os
import random
import sys

from piezas import COLORES, cilindro, cubo, esfera, grupo, luz, modelo, segmento, texto3d

TITULO = {"es": "PUERTA POR PUERTA", "en": "DOOR TO DOOR"}
VOZ = "htFfPSZGJwjBv1CL0aMD"   # la misma voz de ElevenLabs que «12 minutos» y «Desde tu número»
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
# Celular: marco negro fino, barra de estado y una app de mensajería (chat y llamada entrante)
# =============================================================================
ESC_CEL = 0.1                            # celular real: 9 x 17 cm
# Los tonos claros van oscurecidos (x0.25) y con más brillo propio: así se ven claros por la luz que
# emiten, pero la lamparita del celular no los quema.
COLORES.update({                         # colores de la app (lineales)
    "app_barra": (0.002, 0.112, 0.089), "app_verde": (0.006, 0.262, 0.209), "app_fondo": (0.22, 0.195, 0.165),
    "app_boton": (0.019, 0.55, 0.13), "app_globo": (0.24, 0.24, 0.24), "app_noche": (0.004, 0.014, 0.02),
    "app_noche2": (0.012, 0.04, 0.05), "app_avatar": (0.3, 0.38, 0.42), "app_rojo": (0.75, 0.03, 0.03),
    "app_caja": (0.225, 0.225, 0.225),
    "mirilla_puerta": (0.05, 0.028, 0.014), "mirilla_tubo": (0.12, 0.07, 0.035),
    "mirilla_veta": (0.018, 0.009, 0.004), "mirilla_clara": (0.1, 0.058, 0.028)})
TINTA, GRIS_T, CLARO_T = (0.015, 0.02, 0.025), (0.22, 0.25, 0.27), (1.0, 1.0, 1.0)
LUZ_PANTALLA = 0.55                      # cuánto brilla la pantalla (más alto se quema)


def _ancho_texto(s, tam):
    """Ancho aproximado de un texto (la fuente no es monoespaciada)."""
    n = 0.0
    for c in s:
        n += 0.27 if c in "iljtfí.,:;!¡ ()'…r" else (0.72 if c in "mwMW" or c.isupper() else 0.54)
    return n * tam


class Movil:
    """Un celular en pos, girado `rumbo` y con el borde de arriba levantado `inclina` grados.
    Sus métodos devuelven piezas en las medidas del celular a escala 1 (pantalla: ±0.4 x ±0.79);
    quien llama las agrupa (así los mensajes pueden ir en grupos aparte y aparecer uno a uno)."""

    def __init__(self, pos, rumbo, inclina=0.0):
        self.pos, self.rot = pos, (inclina, 0, rumbo)
        self.a, self.b = math.radians(rumbo), math.radians(inclina)

    def g(self, dx, dy, dz):
        e = ESC_CEL
        dx, dy, dz = dx * e, dy * e, dz * e
        dy, dz = dy * math.cos(self.b) - dz * math.sin(self.b), dy * math.sin(self.b) + dz * math.cos(self.b)
        return (self.pos[0] + dx * math.cos(self.a) - dy * math.sin(self.a),
                self.pos[1] + dx * math.sin(self.a) + dy * math.cos(self.a), self.pos[2] + dz)

    def _z(self, capa):
        return 0.088 + 0.004 * capa

    def rect(self, dx, dy, w, h, color, luz_=1.0, capa=0):
        return cubo(self.g(dx, dy, self._z(capa)), (w * ESC_CEL, h * ESC_CEL, 0.0002), color, "ninguna", self.rot,
                    brillo=(luz_ * LUZ_PANTALLA) or None)

    def disco(self, dx, dy, r, color, luz_=1.0, capa=0):
        return cilindro(self.g(dx, dy, self._z(capa)), r * ESC_CEL, 0.0002, color, "ninguna", self.rot,
                        brillo=(luz_ * LUZ_PANTALLA) or None)

    def redondo(self, dx, dy, w, h, r, color, luz_=1.0, capa=0):
        """Rectángulo de esquinas redondeadas: dos rectángulos en cruz y cuatro discos."""
        p = [self.rect(dx, dy, w - 2 * r, h, color, luz_, capa), self.rect(dx, dy, w, h - 2 * r, color, luz_, capa)]
        for sx in (-1, 1):
            for sy in (-1, 1):
                p.append(self.disco(dx + sx * (w / 2 - r), dy + sy * (h / 2 - r), r, color, luz_, capa))
        return p

    def texto(self, s, dx, dy, tam, color=CLARO_T, fuerza=1.6, capa=1):
        return texto3d(s, self.g(dx, dy, self._z(capa) + 0.002), tam * ESC_CEL, color, self.rot, fuerza, anim="ninguna")

    def izq(self, s, x0, dy, tam, color=CLARO_T, fuerza=1.6, capa=1):
        """Texto de una línea alineado a la izquierda en x0."""
        return self.texto(s, x0 + _ancho_texto(s, tam) / 2, dy, tam, color, fuerza, capa)

    def cuerpo(self):
        """El aparato: negro, de esquinas redondeadas."""
        e, p = ESC_CEL, []
        for w, h in ((0.9 - 0.2, 1.7), (0.9, 1.7 - 0.2)):
            p.append(cubo(self.g(0, 0, 0.04), (w * e, h * e, 0.08 * e), "negro", "ninguna", self.rot))
        for sx in (-1, 1):
            for sy in (-1, 1):
                p.append(cilindro(self.g(sx * 0.35, sy * 0.75, 0.04), 0.1 * e, 0.08 * e, "negro", "ninguna", self.rot))
        return p

    def estado(self, hora):
        """Barra de estado: hora, cobertura y batería."""
        p = [self.izq(hora, -0.36, 0.742, 0.05, capa=2)]
        for k in range(4):                                                       # cobertura
            alto = 0.014 + 0.012 * k
            p.append(self.rect(0.13 + 0.03 * k, 0.72 + alto / 2, 0.02, alto, "blanco", 1.6, 2))
        p += [self.rect(0.31, 0.742, 0.09, 0.046, "blanco", 1.6, 2), self.rect(0.362, 0.742, 0.014, 0.022, "blanco", 1.6, 2),
              self.rect(0.31, 0.742, 0.074, 0.03, "app_boton", 1.4, 3)]               # batería
        return p


def ui_llamada(m, hora):
    """Llamada de voz entrante de Marta: avatar, nombre y botones redondos de colgar y contestar."""
    p = m.cuerpo() + [m.rect(0, 0.4, 0.79, 0.79, "app_noche2", 1.4), m.rect(0, -0.19, 0.79, 0.4, "app_noche2", 0.8),
                      m.rect(0, -0.59, 0.79, 0.4, "app_noche", 1.2)] + m.estado(hora)
    p += [m.disco(0, 0.38, 0.19, "app_verde", 1.3, 1), m.disco(0, 0.38, 0.165, "app_avatar", 1.3, 2),
          m.texto("M", 0, 0.38, 0.19, capa=3),
          m.texto("Marta (vecina)", 0, 0.07, 0.1, fuerza=2.0),
          m.texto("Llamada de voz entrante", 0, -0.08, 0.058, (0.75, 0.8, 0.82), 1.4)]
    p += [m.disco(-0.2, -0.47, 0.105, "app_rojo", 2.2, 1), m.disco(0.2, -0.47, 0.105, "app_boton", 2.0, 1)]
    # colgar: auricular horizontal boca abajo; contestar: auricular en diagonal
    p += [m.rect(-0.2, -0.455, 0.12, 0.028, "blanco", 1.8, 2), m.rect(-0.25, -0.478, 0.034, 0.04, "blanco", 1.8, 2),
          m.rect(-0.15, -0.478, 0.034, 0.04, "blanco", 1.8, 2)]
    for k in range(-2, 3):
        p.append(m.disco(0.2 + 0.021 * k, -0.47 + 0.021 * k, 0.026 if abs(k) == 2 else 0.016, "blanco", 1.8, 2))
    p += [m.texto("Rechazar", -0.2, -0.64, 0.048, (0.75, 0.8, 0.82), 1.3), m.texto("Contestar", 0.2, -0.64, 0.048, (0.75, 0.8, 0.82), 1.3)]
    return p


def ui_chat(m, hora):
    """El chat con Marta, vacío: barra verde con flecha, avatar y nombre; fondo claro y caja de escribir."""
    p = m.cuerpo() + [m.rect(0, 0.74, 0.79, 0.1, "app_barra", 2.2), m.rect(0, 0.6, 0.79, 0.19, "app_verde", 1.6),
                      m.rect(0, -0.135, 0.79, 1.29, "app_fondo", 3.0)] + m.estado(hora)
    for k in range(3):                                                           # flecha atrás
        p.append(m.rect(-0.355 + 0.012 * k, 0.6 + 0.014 * k, 0.03, 0.012, "blanco", 1.6, 1))
        p.append(m.rect(-0.355 + 0.012 * k, 0.6 - 0.014 * k, 0.03, 0.012, "blanco", 1.6, 1))
    p += [m.disco(-0.25, 0.6, 0.068, "app_avatar", 1.6, 1), m.texto("M", -0.25, 0.6, 0.075, capa=2),
          m.izq("Marta (vecina)", -0.16, 0.63, 0.066, fuerza=2.0)]
    for dx, dy in ((-0.2, 0.25), (0.22, -0.2), (-0.05, -0.45), (0.27, 0.38)):       # patrón sutil del fondo
        p.append(m.disco(dx, dy, 0.035, "app_fondo", 3.4, 1))
    # abajo: caja «Mensaje» y botón redondo verde con micrófono
    p += m.redondo(-0.075, -0.69, 0.6, 0.11, 0.05, "app_caja", 4.2, 1)
    p += [m.izq("Mensaje", -0.33, -0.69, 0.05, GRIS_T, 1.0, 2), m.disco(0.31, -0.69, 0.062, "app_boton", 1.6, 1),
          m.disco(0.31, -0.672, 0.016, "blanco", 1.8, 2), m.rect(0.31, -0.69, 0.032, 0.036, "blanco", 1.8, 2),
          m.disco(0.31, -0.708, 0.016, "blanco", 1.8, 2), m.rect(0.31, -0.728, 0.01, 0.022, "blanco", 1.8, 2)]
    return p


def ui_estado_chat(m, texto):
    """«en línea» / «escribiendo…» bajo el nombre."""
    return [m.izq(texto, -0.16, 0.555, 0.05, (0.8, 0.92, 0.88), 1.5)]


def ui_globo(m, lineas, y, hora):
    """Un mensaje recibido: globo blanco a la izquierda, texto oscuro y la hora pequeña en gris."""
    tam = 0.074
    ancho = max(_ancho_texto(s, tam) for s in lineas) + 0.09
    alto = 0.09 * len(lineas) + 0.085
    x0 = -0.37
    p = m.redondo(x0 + ancho / 2, y, ancho, alto, 0.035, "app_globo", 4.6, 2)
    p.append(m.rect(x0 + 0.005, y + alto / 2 - 0.02, 0.05, 0.04, "app_globo", 4.6, 2))        # el pico del globo
    for k, s in enumerate(lineas):
        p.append(m.izq(s, x0 + 0.04, y + alto / 2 - 0.07 - 0.09 * k, tam, TINTA, 1.0, 3))
    p.append(m.texto(hora, x0 + ancho - 0.06, y - alto / 2 + 0.03, 0.032, GRIS_T, 1.0, 3))
    return p


def ui_bloqueo(m, hora):
    """Pantalla de bloqueo, con poca luz: solo la hora."""
    return m.cuerpo() + [m.rect(0, 0, 0.79, 1.58, "app_noche2", 1.0)] + m.estado(hora) + [
        m.texto(hora, 0, 0.3, 0.2, fuerza=1.4), m.texto("Sin notificaciones", 0, 0.12, 0.045, (0.7, 0.75, 0.78), 1.0)]


def luz_cel(pos, id, potencia=1.6, rgb=(0.7, 0.85, 0.8)):
    return grupo(id, [luz((pos[0], pos[1], pos[2] + 0.15), rgb, potencia, 0.03, "ninguna")], pos)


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


def persona(pos, rumbo, id, pose="pie", brazo_a=None, brazo_b=None, ojos=True, echado=False, partes="todo",
            pivote=None):
    """pose: "pie", "sentado" (en la cama, piernas estiradas hacia delante) o "tumbado".

    brazo_a (lado +x) y brazo_b (lado -x) = (codo, mano) en coordenadas del cuerpo; si no, cuelgan.
    Con rumbo 0 mira hacia -Y; con rumbo 180, hacia +Y.
    partes: "todo", o solo "piernas", "torso" (sin ojos) u "ojos": para animar el tronco aparte.
    echado: lo que se construye queda tumbado hacia atrás, girado 90° sobre la cadera (el tronco de
    alguien acostado que luego se incorpora girando su grupo -90° sobre el eje de la cadera).
    """
    tum = pose == "tumbado"
    rot = (-90 if (tum or echado) else 0, 0, rumbo)
    H = 0.08 if pose == "sentado" else 0.80          # altura de la cadera

    def T(p):
        if echado:
            p = (p[0], p[2] - H, H - p[1])
        return local(pos, rumbo, p, tum)

    def caja(c, dim, color, b=B_CUERPO):
        return cubo(T(c), dim, color, "ninguna", rot, brillo=b)

    def bola(c, dim, color, b=B_CUERPO):
        return esfera(T(c), dim, color, "ninguna", rot, brillo=b)

    def tubo(p1, p2, r, color):
        return segmento(T(p1), T(p2), r, color, "ninguna", brillo=B_CUERPO)

    L = []
    if partes in ("todo", "piernas"):
        for s in (-1, 1):                                # piernas y pies descalzos
            if pose == "sentado":
                L.append(tubo((s * 0.09, 0, H), (s * 0.09, -0.82, H), 0.075, PANTALON))
            else:
                L.append(tubo((s * 0.09, 0, H), (s * 0.09, 0, 0.06), 0.075, PANTALON))
                if not tum:                              # tumbado, los pies quedan bajo la manta
                    L.append(caja((s * 0.09, -0.05, 0.035), (0.1, 0.23, 0.07), "piel"))
    if partes in ("todo", "torso"):
        L.append(caja((0, 0, H + 0.275), (0.37, 0.21, 0.55), PIJAMA))                 # camisa del pijama
        for k in range(3):                                                           # botones
            L.append(bola((0, -0.108, H + 0.12 + 0.14 * k), 0.03, "blanco"))
        L.append(caja((0, -0.005, H + 0.52), (0.2, 0.215, 0.05), "blanco"))            # cuello del pijama
        L.append(tubo((0, 0, H + 0.53), (0, 0, H + 0.64), 0.05, "piel"))
        L.append(bola((0, -0.01, H + 0.74), 0.27, "piel"))                           # cabeza
        L.append(bola((0, 0.02, H + 0.805), (0.29, 0.28, 0.2), PELO, 0.02))            # pelo
        L.append(bola((0, 0.075, H + 0.75), (0.27, 0.17, 0.27), PELO, 0.02))
        L.append(bola((0, -0.09, H + 0.84), (0.2, 0.12, 0.08), PELO, 0.02))            # flequillo
        for s, brazo in ((1, brazo_a), (-1, brazo_b)):                               # brazos
            hombro = (s * 0.225, 0, H + 0.5)
            codo, mano = brazo or ((s * 0.25, 0.0, H + 0.24), (s * 0.255, -0.04, H + 0.0))
            L.append(bola(hombro, 0.115, PIJAMA))
            L.append(tubo(hombro, codo, 0.05, PIJAMA))
            L.append(bola(codo, 0.1, PIJAMA))
            L.append(tubo(codo, mano, 0.045, PIJAMA))
            L.append(bola(mano, 0.09, "piel"))
    if partes in ("todo", "ojos"):
        for s in (-1, 1):
            if ojos:
                L.append(bola((s * 0.055, -0.137, H + 0.75), 0.036, "negro", 0.0))
            else:                                                                    # ojos cerrados
                L.append(caja((s * 0.055, -0.14, H + 0.745), (0.05, 0.012, 0.012), "negro", 0.0))
    return grupo(id, L, pivote or pos)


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
ABIERTA = 0.0                             # cerrada (en esta historia el armario es solo un mueble)
RENDIJA = (ARM_X + 0.03, ARM_Y, HZ + 1.25)

# la puerta del apartamento (pared del frente, y = -3) y el pasillo que sale de ella hacia -Y
PX = 1.6
PAS_Y0, PAS_Y1 = -3.2, -27.2
ALTO_PAS = 2.7
LAMPARA = (PX, -12.2, HZ + ALTO_PAS)
MIRILLA = (PX, -3.5, HZ + 1.5)

# poses del protagonista
P_SENTADO = (ALMOHADA[0] - 0.65, ALMOHADA[1], Z_COLCHON)    # sentado en la cama (la cadera)
CADERA = (P_SENTADO[0], P_SENTADO[1], P_SENTADO[2] + 0.08)   # eje sobre el que te incorporas
P_PUERTA = (PX - 0.05, -2.42, HZ)
P_ATRAS, R_ATRAS = (PX - 0.12, -1.5, HZ), 0     # un paso atrás de tu puerta, mirándola
P_CENTRO, R_CENTRO = (0.3, 2.3, HZ), -8        # de pie entre la cama y el ventanal, con el celular en la mano

CEL2 = local(P_SENTADO, R_CAMA, (0, -0.37, 0.4))             # el celular en las manos, en la cama
CEL6 = local(P_ATRAS, R_ATRAS, (0.05, -0.42, 1.1))           # el celular en la mano, de pie
CEL7 = local(P_CENTRO, R_CENTRO, (0.2, -0.3, 0.98))
# cámara de la opción B: fuera, a lo largo de la fachada: tú en la baranda y, debajo, el vacío
CAM_FUERA = (9.0, 4.7, HZ + 3.2)
MIRA_FUERA = (-0.99, 5.22, HZ + 1.07)
P_FUERA = (1.95, 3.82, HZ)                       # ya fuera, en la plataforma de la escalera de incendios

# la sombra del pasillo: primero ante la puerta 4D (derecha), luego ante la 4E (izquierda, más cerca)
# (casi en el eje del pasillo: con el brazo estirado, el puño llega justo a la hoja)
SOMBRA1 = (PX + 0.1, -10.2, HZ)
SOMBRA2 = (PX - 0.1, -7.2, HZ)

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


# =============================================================================
# LA COBIJA: delgada, con ondas, que cae por los bordes del colchón
# =============================================================================
COB = "naranja_osc"
COB_W = 0.47                              # medio ancho del colchón
COB_X0, COB_X1, COB_X2 = 0.8, 1.72, 2.28  # pies de la cama, cintura (por donde se dobla) y pecho
COB_BISAGRA = (COB_X1, CAMA[1], Z_COLCHON + 0.235)


def _cobija_tramo(xa, xb, alto, medio, lados=True, arriba=True, fase=0.0):
    """Un tramo de cobija entre xa y xb, hecho de tiras finas con ondas: la parte de arriba (a
    `alto` sobre el colchón, de ±medio de ancho), las caídas inclinadas hasta el borde del
    colchón y los faldones que cuelgan por fuera, con los cantos redondeados."""
    y0, zc = CAMA[1], Z_COLCHON
    n = max(1, round((xb - xa) / 0.115))
    paso = (xb - xa) / n
    p = []
    for k in range(n):
        x = xa + paso * (k + 0.5)
        h = alto + 0.012 * math.sin(1.7 * k + fase)
        color = COB
        if arriba:
            p.append(cubo((x, y0, zc + h), (paso + 0.012, 2 * medio, 0.035), color, "ninguna",
                          (0, 2.5 * math.cos(1.7 * k + fase), 0)))
        if lados:
            dy, dz = COB_W - medio, h - 0.03
            ang = math.degrees(math.atan2(dz, dy))
            for s in (-1, 1):
                p.append(cubo((x, y0 + s * (medio + dy / 2), zc + 0.03 + dz / 2),
                              (paso + 0.012, math.hypot(dy, dz) + 0.03, 0.035), color, "ninguna", (-s * ang, 0, 0)))
                cae = 0.2 + 0.05 * math.sin(2.3 * k + s + fase)
                p.append(cubo((x, y0 + s * (COB_W + 0.03), zc + 0.03 - cae / 2), (paso + 0.012, 0.03, cae),
                              color, "ninguna", (s * 7, 0, 0)))
    if lados:
        for s in (-1, 1):                                                         # cantos redondeados
            if arriba:
                p.append(segmento((xa, y0 + s * medio, zc + alto), (xb, y0 + s * medio, zc + alto), 0.03, COB, "ninguna"))
            p.append(segmento((xa, y0 + s * (COB_W + 0.012), zc + 0.03), (xb, y0 + s * (COB_W + 0.012), zc + 0.03),
                              0.032, COB, "ninguna"))
    return p


def _cobija():
    y0, zc = CAMA[1], Z_COLCHON
    # sobre las piernas: no se mueve nunca
    p = _cobija_tramo(COB_X0, COB_X1, 0.2, 0.33)
    for x in (COB_X0 + 0.14, COB_X0 + 0.2):                                      # dos franjas claras cerca de los pies
        p.append(cubo((x, y0, zc + 0.221), (0.035, 0.66, 0.006), "arena", "ninguna"))
    p.append(cubo((COB_X0 - 0.025, y0, zc - 0.07), (0.03, 2 * COB_W + 0.06, 0.26), COB, "ninguna", (0, 6, 0)))   # a los pies
    p.append(segmento((COB_X0, y0 - 0.33, zc + 0.195), (COB_X0, y0 + 0.33, zc + 0.195), 0.035, COB, "ninguna"))
    # sobre el pecho: al incorporarte se dobla sobre las piernas (gira 180° por la cintura)
    pecho = _cobija_tramo(COB_X1 - 0.02, COB_X2, 0.235, 0.37, lados=False, fase=1.0)
    pecho.append(segmento((COB_X2, y0 - 0.37, zc + 0.235), (COB_X2, y0 + 0.37, zc + 0.235), 0.04, COB, "ninguna"))
    p += grupo("cobija_pecho", pecho, COB_BISAGRA)
    # las caídas a los lados del pecho: desaparecen al destaparte
    p += grupo("cobija_lados", _cobija_tramo(COB_X1, COB_X2, 0.235, 0.37, arriba=False, fase=1.0), COB_BISAGRA)
    return p



def _cobija_de_tela():
    """La cobija simulada con la tela de Blender (modelos/puerta-por-puerta/hacer_cobija.py la
    genera): dónde va cada modelo, o None si no están (entonces se usa la de tiras de arriba)."""
    carpeta = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
                           "modelos", "puerta-por-puerta")
    try:
        with open(os.path.join(carpeta, "cobija.json"), encoding="utf-8") as f:
            datos = json.load(f)
    except (OSError, ValueError):
        return None
    if not all(os.path.exists(os.path.join(carpeta, n + ".glb")) for n in ("cobija_acostado", "cobija_sentado")):
        return None
    return {n: (d["pos"][0], d["pos"][1], HZ + d["pos"][2]) for n, d in datos.items()}


COBIJA_TELA = _cobija_de_tela()


def _cobija_puesta():
    """Dos formas de la misma cobija: cubriéndote hasta el pecho y, al incorporarte, con esa parte
    doblada sobre las piernas (cada una, simulada cayendo sobre el cuerpo en esa postura)."""
    if not COBIJA_TELA:
        return _cobija()
    p = []
    for nombre in ("cobija_acostado", "cobija_sentado"):
        pos = COBIJA_TELA[nombre]
        g = grupo(nombre, [modelo("puerta-por-puerta/" + nombre, pos, anim="ninguna")], pos)
        p += aparcar(g) if nombre == "cobija_sentado" else g
    return p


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
    for dx in (-0.56, 0.56):
        p.append(cubo((PX + dx, -2.93, HZ + 1.14), (0.1, 0.14, 2.28), "madera", "ninguna"))
    p.append(cubo((PX, -2.93, HZ + 2.28), (1.22, 0.14, 0.1), "madera", "ninguna"))
    # la hoja y su mirilla van en un grupo: tiembla con los golpes
    p += grupo("puerta_casa", [modelo(MK + "door-1", (PX, -2.9, HZ), anim="ninguna"),
                               esfera((PX, -2.755, HZ + 1.5), 0.035, "farol", "ninguna", brillo=2.5)],
               (PX, -2.9, HZ))
    # alguien se para al otro lado: dos sombras cortan la luz que entra por debajo
    pies = []
    for dx in (-0.15, 0.13):
        pies.append(cubo((PX + dx, -2.735, HZ + 0.016), (0.17, 0.03, 0.034), "negro", "ninguna"))
        pies.append(cubo((PX + dx, -2.5, HZ + 0.014), (0.19, 0.4, 0.004), "negro", "ninguna"))
    p += aparcar(grupo("pies", pies, (PX, -2.7, HZ)))
    # el hueco oscuro de debajo de la cama (por el lado del cuarto y por los pies)
    p.append(cubo((CAMA[0], CAMA[1] - 0.5, HZ + 0.1), (1.96, 0.02, 0.2), "negro", "ninguna"))
    p.append(cubo((CAMA[0] - 1.045, CAMA[1], HZ + 0.1), (0.02, 0.9, 0.2), "negro", "ninguna"))
    # la luz del pasillo se cuela por debajo
    p.append(cubo((PX, -2.75, HZ + 0.012), (0.94, 0.02, 0.024), "farol", "ninguna", brillo=3.0))
    p.append(cubo((PX, -2.5, HZ + 0.011), (0.9, 0.36, 0.004), "ventana_calida", "ninguna", brillo=0.12))
    p.append(luz((PX, -2.6, HZ + 0.12), (1.0, 0.75, 0.45), 1.5, 0.05, "ninguna"))

    # luz de luna dentro, para que el loft no quede negro
    p.append(luz((0.4, 1.4, HZ + 2.5), (0.5, 0.6, 1.0), 22, 0.8, "ninguna"))
    p.append(luz((0.6, -1.6, HZ + 2.5), (0.5, 0.6, 1.0), 6, 0.8, "ninguna"))
    p.append(luz((-1.2, 0.9, HZ + 2.2), (0.5, 0.6, 1.0), 14, 0.6, "ninguna"))      # frente al armario


    # --- 1) acostado bajo la cobija; con los disparos el tronco se incorpora (gira por la cadera) ---
    p += _cobija_puesta()
    brazos = dict(brazo_a=((0.32, 0.03, 0.33), (0.3, -0.02, 0.0)), brazo_b=((-0.32, 0.03, 0.33), (-0.3, -0.02, 0.0)))
    p += persona(P_SENTADO, R_CAMA, "tu_alerta", "sentado", partes="piernas")
    p += persona(P_SENTADO, R_CAMA, "alerta_torso", "sentado", partes="torso", echado=True, pivote=CADERA, **brazos)
    p += persona(P_SENTADO, R_CAMA, "alerta_parp", "sentado", partes="ojos", ojos=False, echado=True, pivote=CADERA)
    p += aparcar(persona(P_SENTADO, R_CAMA, "alerta_ojos", "sentado", partes="ojos", echado=True, pivote=CADERA))

    # --- 2) el celular en la mesa de noche: apagado y, luego, con la llamada ---------------
    p += grupo("cel_mesa_off", Movil(CEL, 84).cuerpo(), CEL)
    p += aparcar(grupo("cel_mesa_on", ui_llamada(Movil(CEL, 84), "2:14"), CEL) + luz_cel(CEL, "cel_mesa_on"))

    # --- 3) sentado en la cama con el celular en las manos ----------------------------------
    p += aparcar(persona(P_SENTADO, R_CAMA, "tu_sentado", "sentado",
                         brazo_a=((0.27, -0.12, 0.4), (0.07, -0.35, 0.37)),
                         brazo_b=((-0.27, -0.12, 0.4), (-0.07, -0.35, 0.37))))
    m2 = Movil(CEL2, 90, 28)
    p += aparcar(grupo("cel_mano_on", ui_llamada(m2, "2:14"), CEL2) + luz_cel(CEL2, "cel_mano_on"))
    p += aparcar(grupo("cel_mano_off", m2.cuerpo(), CEL2))
    # el chat con Marta: los mensajes van en grupos aparte y llegan uno a uno
    p += aparcar(grupo("cel_chat", ui_chat(m2, "2:15"), CEL2) + luz_cel(CEL2, "cel_chat", 0.9, (0.95, 0.9, 0.82)))
    p += aparcar(grupo("chat_linea", ui_estado_chat(m2, "en línea"), CEL2))
    p += aparcar(grupo("chat_escribe", ui_estado_chat(m2, "escribiendo…"), CEL2))
    p += aparcar(grupo("chat_m1", ui_globo(m2, ["Lo vi por la mirilla."], 0.385, "2:15"), CEL2))
    p += aparcar(grupo("chat_m2", ui_globo(m2, ["Va puerta por puerta."], 0.165, "2:15"), CEL2))
    p += aparcar(grupo("chat_m3", ui_globo(m2, ["Toca y escucha", "si hay alguien"], -0.1, "2:15"), CEL2))

    # --- 5) de pie ante la puerta, con una mano apoyada para mirar por la mirilla ----------
    en_puerta = persona(P_PUERTA, 0, "tu_puerta", brazo_a=((0.3, -0.16, 1.2), (0.24, -0.36, 1.42)))
    # el celular (apagado) va en la otra mano, dentro del mismo grupo: no puede quedarse atrás
    en_puerta += grupo("tu_puerta", [cubo(local(P_PUERTA, 0, (-0.262, -0.075, 0.76)), (0.012, 0.085, 0.16), "negro",
                                          "ninguna")], P_PUERTA)
    p += aparcar(en_puerta)

    # --- 6) un paso atrás, con el celular en la mano: vuelve a llamar Marta -----------------
    p += aparcar(persona(P_ATRAS, R_ATRAS, "tu_atras", brazo_a=((0.28, -0.1, 1.04), (0.1, -0.4, 1.07))))
    m6 = Movil(CEL6, R_ATRAS + 180)
    p += aparcar(grupo("cel6", ui_llamada(m6, "2:16"), CEL6) + luz_cel(CEL6, "cel6"))
    p += aparcar(grupo("cel6_off", m6.cuerpo() + [m6.rect(0, 0, 0.79, 1.58, "fachada", 0)], CEL6))

    # --- 7) entre la cama y el ventanal, con el celular (en silencio) en la mano -------------
    centro = persona(P_CENTRO, R_CENTRO, "tu_centro", brazo_a=((0.28, -0.08, 1.04), (0.2, -0.28, 0.96)))
    centro += grupo("tu_centro", ui_bloqueo(Movil(CEL7, R_CENTRO + 180), "2:17"), P_CENTRO)
    p += aparcar(centro)

    # --- A) debajo de la cama (vista en primera persona): tu mano con el celular en el suelo -
    p += _pov_cama()

    # --- B) fuera, en la escalera de incendios: agarrado a la baranda, con el celular en la mano
    fuera = persona(P_FUERA, 180, "tu_fuera", brazo_a=((0.27, -0.33, 1.1), (0.22, -0.64, 1.03)),
                    brazo_b=((-0.27, -0.33, 1.1), (-0.22, -0.64, 1.03)))
    fuera += grupo("tu_fuera", [cubo(local(P_FUERA, 180, (0.22, -0.6, 1.1)), (0.085, 0.012, 0.16), "negro", "ninguna")],
                   P_FUERA)
    p += aparcar(fuera)
    return p


# La cámara «debajo de la cama» va en realidad en el suelo, junto al borde de la cama, mirando a tu
# puerta. El larguero y las patas son paneles a 1.15 m de ella: los rótulos y subtítulos flotan a
# 1 m de la cámara, y cualquier cosa más cercana (por arriba) los taparía.
CAM_CAMA = (1.78, 0.2, HZ + 0.14)
MIRA_CAMA = (PX + 0.03, -2.9, HZ + 0.2)


def _pov_cama():
    dx, dy = MIRA_CAMA[0] - CAM_CAMA[0], MIRA_CAMA[1] - CAM_CAMA[1]
    n = math.hypot(dx, dy)
    dx, dy = dx / n, dy / n
    px, py = -dy, dx                                   # hacia la izquierda de la imagen
    giro = math.degrees(math.atan2(py, px))

    def pt(delante, lado, z):
        return (CAM_CAMA[0] + delante * dx + lado * px, CAM_CAMA[1] + delante * dy + lado * py, HZ + z)

    p = [cubo(pt(1.15, 0, 0.33 + 0.75), (3.2, 0.02, 1.5), "negro", "ninguna", (0, 0, giro)),          # el somier
         cubo(pt(1.14, 0, 0.355), (3.2, 0.02, 0.06), "madera", "ninguna", (0, 0, giro))]             # el larguero
    for lado in (-0.37, 0.37):                                                                       # las patas
        p.append(cubo(pt(1.14, lado, 0.17), (0.085, 0.03, 0.34), "madera", "ninguna", (0, 0, giro)))
    for k in range(5):                                                                               # la cobija que cuelga
        p.append(cubo(pt(1.13, 0.31 - 0.085 * k, 0.33 - 0.03 - 0.012 * (k % 3)), (0.09, 0.02, 0.07 + 0.024 * (k % 3)),
                      COB, "ninguna", (0, 0, giro)))
    # tu mano con el celular, en el suelo delante de la cara
    cel = pt(0.36, -0.02, 0.066)       # el canto de abajo queda apoyado en el suelo (no lo atraviesa)
    rumbo = math.degrees(math.atan2(dy, dx)) + 270     # el borde de arriba de la pantalla, lejos de ti
    p += ui_bloqueo(Movil(cel, rumbo, 38), "2:17")
    p.append(luz((cel[0], cel[1], cel[2] + 0.12), (0.6, 0.8, 0.85), 0.5, 0.03, "ninguna"))
    mano = pt(0.3, -0.07, 0.05)
    p += [esfera(mano, 0.09, "piel", "ninguna", brillo=B_CUERPO),
          segmento(mano, pt(0.1, -0.2, 0.05), 0.045, PIJAMA, "ninguna", brillo=B_CUERPO)]
    return aparcar(grupo("pov_cama", p, CAM_CAMA))


def _telones():
    """Dos cajas negras alrededor de las cámaras de las opciones A y B: se traen un instante para
    fundir a negro en el corte entre los dos planos (los rótulos, a 1 m, quedan dentro y se ven)."""
    return (aparcar(grupo("telon_a", [cubo(CAM_CAMA, (2.6, 2.6, 2.6), "negro", "ninguna")], CAM_CAMA))
            + aparcar(grupo("telon_b", [cubo(CAM_FUERA, (2.6, 2.6, 2.6), "negro", "ninguna")], CAM_FUERA)))


# =============================================================================
# PASILLO del edificio: de tu puerta (al fondo) hacia -Y
# =============================================================================
PUERTAS_IZQ, PUERTAS_DER = (-7.2, -13.2, -19.2, -25.0), (-10.2, -16.2, -22.2)


CON_LUZ = (-10.2, -16.2, -19.2)           # vecinos despiertos: se cuela luz por debajo de su puerta


def _puerta_pasillo(x, y, rumbo, numero, rot_texto):
    """Puerta de vecino en una pared lateral: hoja con cuarterones, marco claro, pomo, número en la
    hoja y en un rótulo en banderola (se lee de frente desde tu mirilla) y, en algunas, luz debajo."""
    s = 1 if rumbo > 0 else -1                       # hacia dónde queda el interior del pasillo
    p = [modelo(MK + "door-1", (x, y, HZ), rumbo=rumbo, anim="ninguna"),
         cubo((x + s * 0.035, y, HZ + 1.1), (0.03, 0.98, 2.2), "roca", "ninguna", brillo=0.05)]      # la hoja
    for dz, alto in ((0.62, 0.8), (1.62, 0.86)):                                                      # cuarterones
        p.append(cubo((x + s * 0.055, y, HZ + dz), (0.02, 0.66, alto), "madera", "ninguna", brillo=0.04))
    for dy in (-0.57, 0.57):                                                                          # marco
        p.append(cubo((x + s * 0.03, y + dy, HZ + 1.15), (0.18, 0.13, 2.3), "concreto", "ninguna", brillo=0.07))
    p.append(cubo((x + s * 0.03, y, HZ + 2.3), (0.18, 1.27, 0.13), "concreto", "ninguna", brillo=0.07))
    p.append(esfera((x + s * 0.1, y - 0.36, HZ + 1.02), 0.09, "dorado", "ninguna", brillo=0.5))       # pomo
    p.append(texto3d(numero, (x + s * 0.075, y, HZ + 1.62), 0.13, "dorado", rot_texto, 2.0, anim="ninguna"))
    # rótulo en banderola, perpendicular a la pared
    p.append(cubo((x + s * 0.2, y - 0.6, HZ + 1.92), (0.3, 0.03, 0.2), "negro", "ninguna"))
    p.append(texto3d(numero, (x + s * 0.2, y - 0.58, HZ + 1.92), 0.13, "dorado", (90, 0, 180), 3.5, anim="ninguna"))
    if y in CON_LUZ:
        p.append(cubo((x + s * 0.03, y, HZ + 0.014), (0.02, 0.9, 0.028), "farol", "ninguna", brillo=4.0))
        p.append(cubo((x + s * 0.24, y, HZ + 0.006), (0.4, 0.86, 0.004), "ventana_calida", "ninguna", brillo=0.2))
        p.append(luz((x + s * 0.15, y, HZ + 0.1), (1.0, 0.75, 0.45), 1.2, 0.05, "ninguna"))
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
    p.append(texto3d("4F", (PX, PAS_Y0 - 0.26, HZ + 1.72), 0.12, "dorado", (90, 0, 0), 1.5, anim="ninguna"))
    p.append(modelo(FK + "rugdoormat", (PX, PAS_Y0 - 0.55, HZ + 0.004), largo=0.8, anim="ninguna"))
    # puertas de los vecinos
    for k, y in enumerate(PUERTAS_IZQ):
        p += _puerta_pasillo(PX - 0.88, y, 90, "4" + "ECAG"[k], (90, 0, 90))
    for k, y in enumerate(PUERTAS_DER):
        p += _puerta_pasillo(PX + 0.88, y, -90, "4" + "DBH"[k], (90, 0, -90))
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


def _sombra(pos):
    """El que va puerta por puerta: una silueta negra, sin rasgos ni nada en las manos. Mira hacia
    +X (de perfil para la mirilla); está siempre entre tu puerta y la lámpara, a contraluz.
    El brazo con el que toca es otro grupo, con el pivote en el eje del cuerpo a la altura del
    hombro: así gira y camina igual que el cuerpo, y además sube hacia delante (giro en Y)."""
    x, y, z = pos
    N = "negro"
    p = [cubo((x, y, z + 0.98), (0.3, 0.54, 1.12), N, "ninguna"),                 # abrigo largo
         cubo((x, y, z + 0.28), (0.2, 0.4, 0.56), N, "ninguna"),                  # piernas
         esfera((x, y, z + 1.5), (0.34, 0.64, 0.3), N, "ninguna"),                # hombros
         esfera((x + 0.03, y, z + 1.73), (0.27, 0.26, 0.3), N, "ninguna"),        # cabeza, algo caída
         segmento((x, y + 0.3, z + 1.45), (x + 0.02, y + 0.33, z + 0.72), 0.06, N, "ninguna")]
    hombro = (x, y, z + 1.45)
    brazo = [segmento((x, y - 0.3, z + 1.45), (x, y - 0.3, z + 0.72), 0.06, N, "ninguna"),
             esfera((x, y - 0.3, z + 0.7), 0.15, N, "ninguna")]                   # el puño
    return aparcar(grupo("sombra", p, pos)) + aparcar(grupo("sombra_brazo", brazo, hombro))


LENTE = {}                                # dónde va la lente de la mirilla (la crea _ganchos_blender)


def _mirilla(cam, objetivo):
    """La mirilla, vista desde dentro: delante de la cámara, la madera oscura de tu puerta (un anillo
    de cilindros gordos) con un agujero redondo, un aro de metal con un reflejo y, justo detrás,
    una lente de vidrio cóncava de verdad que deforma el pasillo en ojo de pez.

    Todo queda a más de 1 m (los subtítulos flotan a 1 m y se ven por encima) y la cámara no se mueve.
    """
    f = [objetivo[i] - cam[i] for i in range(3)]
    n = math.sqrt(sum(c * c for c in f))
    f = [c / n for c in f]
    u = (f[1], -f[0], 0.0)                                   # derecha
    nu = math.hypot(u[0], u[1])
    u = (u[0] / nu, u[1] / nu, 0.0)
    v = (u[1] * f[2] - u[2] * f[1], u[2] * f[0] - u[0] * f[2], u[0] * f[1] - u[1] * f[0])   # arriba
    D, R, r, L, N = 1.75, 0.85, 0.52, 4.2, 32
    c0 = [cam[i] + f[i] * D for i in range(3)]

    def aro(radio, grosor, color, brillo, fondo=0.0, a0=0.0, a1=360.0, n=48):
        """Un aro (o un arco entre a0 y a1 grados) de segmentos finos, `fondo` metros hacia la cámara."""
        out, pts = [], []
        for k in range(n + 1):
            a = math.radians(a0 + (a1 - a0) * k / n)
            pts.append([c0[i] - f[i] * fondo + radio * (math.cos(a) * u[i] + math.sin(a) * v[i]) for i in range(3)])
        for p1, p2 in zip(pts, pts[1:]):
            out.append(segmento(p1, p2, grosor, color, "ninguna", brillo=brillo))
        return out

    p = []
    for k in range(N):                                       # la puerta: madera muy oscura, muy cerca
        a = 2 * math.pi * k / N
        rad = [math.cos(a) * u[i] + math.sin(a) * v[i] for i in range(3)]
        tan = [-math.sin(a) * u[i] + math.cos(a) * v[i] for i in range(3)]
        c = [c0[i] + rad[i] * (r + R) for i in range(3)]
        p.append(segmento([c[i] - tan[i] * L / 2 for i in range(3)], [c[i] + tan[i] * L / 2 for i in range(3)],
                          R, "mirilla_puerta", "ninguna", brillo=0.5))
    p += aro(r + 0.035, 0.05, "mirilla_tubo", 0.5, 0.03)     # el canto del agujero, algo más claro
    p += aro(r - 0.004, 0.016, "acero", 0.22, 0.06)          # el aro de metal de la lente
    p += aro(r - 0.012, 0.008, "blanco", 1.3, 0.075, 112, 150, 8)      # el reflejo en el vidrio
    p += aro(r - 0.012, 0.006, "blanco", 0.5, 0.075, 296, 312, 4)
    # --- la madera: vetas, una moldura y arañazos, pegados a la superficie -----------------------
    # Se trazan en coordenadas de pantalla (a = derecha, b = arriba, como tangentes desde el eje de
    # la mirilla) y se proyectan sobre los cilindros: así las vetas salen rectas en la imagen.
    def sobre(a, b):
        s = math.hypot(a, b)
        A, B, C = s * s + 1, s * (r + R) + D, (r + R) ** 2 + D * D - R * R
        disc = B * B - A * C
        if disc <= 0 or s < 0.362:
            return None                                       # el agujero y el aro de la lente
        t = (B - math.sqrt(disc)) / A
        t *= 0.996
        return [cam[i] + t * (f[i] + a * u[i] + b * v[i]) for i in range(3)]

    def linea(puntos, grosor, color, brillo):
        out = []
        for q1, q2 in zip(puntos, puntos[1:]):
            pa, pb = sobre(*q1), sobre(*q2)
            if pa and pb:
                out.append(segmento(pa, pb, grosor, color, "ninguna", brillo=brillo))
        return out

    az = random.Random(77)
    a = -0.44
    while a < 0.44:                                          # vetas: verticales, algo onduladas
        fase, onda = az.uniform(0, 6), az.uniform(0.002, 0.007)
        b0, b1 = az.uniform(-0.55, -0.25), az.uniform(0.45, 1.05)
        pts = [(a + onda * math.sin(fase + 7 * (b0 + (b1 - b0) * k / 18)), b0 + (b1 - b0) * k / 18) for k in range(19)]
        p += linea(pts, az.uniform(0.0022, 0.0055), az.choice(("mirilla_veta", "mirilla_veta", "mirilla_clara")), 0.5)
        a += az.uniform(0.016, 0.042)
    marco = [(-0.335, -0.395), (0.335, -0.395), (0.335, 0.8), (-0.335, 0.8), (-0.335, -0.395)]   # moldura del panel
    for (xa, ya), (xb, yb) in zip(marco, marco[1:]):
        lado = [(xa + (xb - xa) * k / 16, ya + (yb - ya) * k / 16) for k in range(17)]
        p += linea(lado, 0.015, "mirilla_tubo", 0.5)
        p += linea([(q[0] * 0.955, 0.2 + (q[1] - 0.2) * 0.965) for q in lado], 0.006, "mirilla_veta", 0.5)
    for _ in range(10):                                      # arañazos y desgaste
        xa, ya, largo, ang = az.uniform(-0.3, 0.3), az.uniform(-0.38, 0.75), az.uniform(0.03, 0.09), az.uniform(-0.7, 0.7)
        p += linea([(xa + largo * k / 3 * math.sin(ang), ya + largo * k / 3 * math.cos(ang)) for k in range(4)],
                   0.002, "mirilla_clara", 0.7)
    LENTE.update(centro=[c0[i] + f[i] * 0.03 for i in range(3)], pivote=list(c0), u=u, v=v, f=f,
                 radio=r + 0.03, curva=1.05, grueso=0.03)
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


OJOS_CEL = local(P_ATRAS, R_ATRAS, (0.05, -0.28, 1.34))      # tu mirada sobre el celular (de pie)
CAM_MIRILLA, MIRA_MIRILLA = MIRILLA, (PX, -12.0, HZ + 0.35)
# la cámara apunta 10° por encima del eje de la mirilla: el círculo queda en la mitad de abajo de la
# pantalla y los subtítulos y el aviso, arriba, no tapan nunca la silueta
MIRA_CAM_MIRILLA = (PX, -12.0, HZ + 1.84)

# el cubo de lata que colgaba sobre la escalera de incendios taparía la cámara de la escena final
ESCENARIO = ([p for p in _apartamento() + _pasillo() + _escalera_incendios() + _ciudad() if p.get("id") != "colgante"]
             + _sombra(SOMBRA1) + _mirilla(CAM_MIRILLA, MIRA_MIRILLA) + _telones())


# =============================================================================
# SONIDOS propios de esta historia (sintetizados). Se registran en sonido.py al cargar la
# estructura desde pipeline.py; dentro de Blender no hace falta (allí no se genera audio).
# =============================================================================
FREC = 44100


def _filtra(muestras, a):
    """Pasa-bajos de un polo: a pequeño = más apagado (como oído a través de paredes)."""
    out, y = [], 0.0
    for v in muestras:
        y += a * (v - y)
        out.append(y)
    return out


def _norma(muestras, pico=1.0):
    m = max((abs(v) for v in muestras), default=0.0) or 1.0
    return [v * pico / m for v in muestras]


def _s_disparo(r):
    """Un disparo seco en el piso de abajo: estampido apagado, golpe grave y un eco de escalera."""
    n = int(0.9 * FREC)
    seco, fase = [], 0.0
    for i in range(n):
        t = i / FREC
        fase += 2 * math.pi * (45 + 110 * math.exp(-t * 40)) / FREC
        seco.append(r.uniform(-1, 1) * math.exp(-t * 16) * (1.0 if t > 0.002 else t / 0.002)
                    + 0.9 * math.sin(fase) * math.exp(-t * 13))
    seco = _filtra(seco, 0.16)
    eco = int(0.11 * FREC)
    return _norma([v + (0.3 * seco[i - eco] if i >= eco else 0.0) for i, v in enumerate(seco)])


def _s_grito(r):
    """Un grito lejano y apagado, dos pisos más abajo: voz que sube, se quiebra y se corta."""
    n = int(1.15 * FREC)
    out, fase = [], 0.0
    for i in range(n):
        t = i / FREC
        x = t / 1.15
        f0 = 430 + 190 * math.sin(math.pi * min(1.0, x * 1.25)) + 14 * math.sin(2 * math.pi * 6.5 * t)
        if x > 0.7:
            f0 -= 260 * (x - 0.7)
        fase += 2 * math.pi * f0 / FREC
        v = sum(math.sin(k * fase) * peso for k, peso in ((1, 0.5), (2, 1.0), (3, 0.8), (4, 0.35), (5, 0.2)))
        v += 0.5 * r.uniform(-1, 1) * (0.3 + 0.7 * x)                        # aire y voz rota
        env = min(1.0, t / 0.07) * (1.0 if x < 0.8 else max(0.0, (1 - x) / 0.2) ** 1.5)
        out.append(v * env)
    return _norma(_filtra(_filtra(out, 0.1), 0.2))


def _s_tono(r):
    """Tono de llamada a todo volumen: dos frases de marimba digital, agudas y brillantes."""
    frase = (1319, 1568, 2093, 1568, 1319, 1568, 2093, 2637)
    n = int(2.5 * FREC)
    out = [0.0] * n
    for rep in (0.0, 1.25):
        for k, f in enumerate(frase):
            i0 = int((rep + 0.115 * k) * FREC)
            for i in range(i0, min(n, i0 + int(0.3 * FREC))):
                t = (i - i0) / FREC
                out[i] += (math.sin(2 * math.pi * f * t) + 0.35 * math.sin(4 * math.pi * f * t)) \
                    * math.exp(-t * 16) * min(1.0, t * 800)
    return _norma(out)


def _s_tono_corto(r):
    """El mismo tono, cortado en seco a media frase (cuelgas)."""
    m = _s_tono(r)[:int(1.0 * FREC)]
    cola = int(0.012 * FREC)
    return m[:-cola] + [v * (1 - k / cola) for k, v in enumerate(m[-cola:])]


def _toc(r, apagado):
    n = int(0.22 * FREC)
    out = []
    for i in range(n):
        t = i / FREC
        out.append(math.sin(2 * math.pi * 165 * t) * math.exp(-t * 38)
                   + 0.55 * math.sin(2 * math.pi * 390 * t) * math.exp(-t * 70)
                   + 0.5 * r.uniform(-1, 1) * math.exp(-t * 260))
    return _norma(_filtra(out, apagado))


def _s_toc(r):
    """Un nudillo en TU puerta de madera."""
    return _toc(r, 0.5)


def _s_toc_lejos(r):
    """Un nudillo en la puerta de un vecino, pasillo adelante."""
    return _toc(r, 0.09)


def _s_vibra(r):
    """El celular vibrando en la mano: dos zumbidos cortos."""
    out = []
    for dur, pausa in ((0.42, 0.16), (0.42, 0.0)):
        n = int(dur * FREC)
        for i in range(n):
            t = i / FREC
            s = math.sin(2 * math.pi * 172 * t)
            v = 0.7 * s + 0.3 * (1 if s > 0 else -1) + 0.12 * r.uniform(-1, 1)
            out.append(v * (0.75 + 0.25 * math.sin(2 * math.pi * 31 * t)) * min(1, i / 400) * min(1, (n - i) / 900))
        out += [0.0] * int(pausa * FREC)
    return _norma(_filtra(out, 0.45))


def _s_recarga(r):
    """Reserva por si falta sonidos/recarga/: el cargador que entra y la corredera, en seco."""
    n = int(1.6 * FREC)
    out = [0.0] * n
    for t0, tono, largo in ((0.05, 900, 0.09), (0.32, 1400, 0.05), (0.95, 700, 0.12), (1.18, 1100, 0.1)):
        i0 = int(t0 * FREC)
        for i in range(int(largo * FREC)):
            t = i / FREC
            out[i0 + i] += (r.uniform(-1, 1) * 0.8 + math.sin(2 * math.pi * tono * t)) * math.exp(-t * 45)
    return _norma(_filtra(out, 0.6))


def _s_pisada(r):
    """Un paso pesado en la escalera, oído a través de la puerta."""
    n = int(0.3 * FREC)
    out, fase = [], 0.0
    for i in range(n):
        t = i / FREC
        fase += 2 * math.pi * (58 + 50 * math.exp(-t * 45)) / FREC
        out.append(math.sin(fase) * math.exp(-t * 24) + 0.7 * r.uniform(-1, 1) * math.exp(-t * 55))
    return _norma(_filtra(out, 0.07))


# tipo: (generador, volumen, largo máximo de una grabación real, tipo y ganancia para Real SFX)
SONIDOS_PROPIOS = {
    "disparo": (_s_disparo, 0.85, 1.5, ("hit", 1.2)),
    "grito": (_s_grito, 0.42, 2.5, ("ambience", 0.8)),
    "tono": (_s_tono, 0.42, 3.0, ("success", 1.0)),
    "tono_corto": (_s_tono_corto, 0.42, 1.0, ("success", 1.0)),
    "toc": (_s_toc, 0.55, 0.6, ("thump", 1.0)),
    "toc_lejos": (_s_toc_lejos, 0.5, 0.6, ("thump", 0.6)),
    "vibra": (_s_vibra, 0.28, 1.5, ("ui", 0.8)),
    "pisada": (_s_pisada, 0.6, 0.8, ("thump", 0.7)),
    "recarga": (_s_recarga, 1.0, 2.5, ("hit", 1.0)),
}


def _registrar_sonidos():
    son = sys.modules.get("sonido")
    if son is None or not hasattr(son, "GENERADORES"):
        return                                   # dentro de Blender: no se genera audio
    for tipo, (gen, vol, largo, _) in SONIDOS_PROPIOS.items():
        son.GENERADORES.setdefault(tipo, gen)
        son.VOLUMEN.setdefault(tipo, vol)
        son.REAL_GANANCIA.setdefault(tipo, 0.95 if tipo == "recarga" else 0.6)     # la recarga, clara y cercana
        son.LARGO_MAX.setdefault(tipo, largo)
    real = getattr(sys.modules.get("__main__"), "TIPOS_REAL_SFX", None)
    if isinstance(real, dict):                   # la lista de cues para Real SFX (cues_es.json)
        for tipo, (_, _, _, cue) in SONIDOS_PROPIOS.items():
            real.setdefault(tipo, cue)


_registrar_sonidos()


def _sonidos(tipo, *ts):
    return [{"tipo": tipo, "t": t} for t in ts]


# =============================================================================
# Dos ajustes que el sistema no trae y que esta historia necesita. Se hacen desde aquí, sin tocar
# los archivos de creador/, y solo afectan a esta estructura:
#   1) "opciones_cola" en una escena: cuánto siguen en pantalla sus tarjetas al acabar la escena
#      (el sistema las deja siempre 0,6 s; con 0 desaparecen en el corte).
#   3) escenas en silencio: una escena cuyo texto es solo "…" no pide voz a ElevenLabs; dura lo que
#      diga SILENCIOS (segundos) y no lleva subtítulos.
#   2) la lente de vidrio de la mirilla (una malla cóncava con material de cristal: ojo de pez real).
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


SILENCIOS = {"…": 2.0}


def _escenas_en_silencio():
    v = sys.modules.get("voz")
    if v is None or getattr(v.generar, "_con_silencios", False):
        return
    original = v.generar

    def generar(texto, idioma, carpeta):
        if texto.strip() in SILENCIOS:
            return None, SILENCIOS[texto.strip()], []
        return original(texto, idioma, carpeta)

    generar._con_silencios = True
    v.generar = generar


def _ganchos_blender():
    try:
        import bpy
        from bpy.app.handlers import persistent
        from mathutils import Matrix, Vector
    except ImportError:
        return                                   # fuera de Blender (pipeline.py): nada que hacer

    @persistent
    def lente_mirilla(escena, *_):
        if not LENTE or bpy.data.objects.get("lente_mirilla"):
            return
        padre = bpy.data.objects.get("grupo_mirilla")
        if padre is None:
            return
        a, rc, t0 = LENTE["radio"], LENTE["curva"], LENTE["grueso"]
        K, J = 72, 28
        verts, caras = [(0, 0, 0), (0, 0, t0)], []
        for j in range(1, J + 1):
            r = a * j / J
            hondo = t0 + rc - math.sqrt(rc * rc - r * r)             # cara cóncava (hacia el pasillo)
            for k in range(K):
                ang = 2 * math.pi * k / K
                verts.append((r * math.cos(ang), r * math.sin(ang), 0.0))
                verts.append((r * math.cos(ang), r * math.sin(ang), hondo))

        def idx(j, k, cara):
            return 2 + ((j - 1) * K + k % K) * 2 + cara

        for k in range(K):
            caras.append((0, idx(1, k + 1, 0), idx(1, k, 0)))
            caras.append((1, idx(1, k, 1), idx(1, k + 1, 1)))
            for j in range(1, J):
                caras.append((idx(j, k, 0), idx(j, k + 1, 0), idx(j + 1, k + 1, 0), idx(j + 1, k, 0)))
                caras.append((idx(j, k, 1), idx(j + 1, k, 1), idx(j + 1, k + 1, 1), idx(j, k + 1, 1)))
            caras.append((idx(J, k, 0), idx(J, k + 1, 0), idx(J, k + 1, 1), idx(J, k, 1)))    # el canto
        malla = bpy.data.meshes.new("lente_mirilla")
        malla.from_pydata(verts, [], caras)
        malla.update()
        import bmesh
        bm = bmesh.new()
        bm.from_mesh(malla)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(malla)
        bm.free()
        for cara in malla.polygons:
            cara.use_smooth = True
        mat = bpy.data.materials.new("luz_lente_mirilla")        # "luz_": el estilo no lo retoca
        mat.use_nodes = True
        arbol = mat.node_tree
        for nodo in list(arbol.nodes):
            arbol.nodes.remove(nodo)
        salida = arbol.nodes.new("ShaderNodeOutputMaterial")
        vidrio = arbol.nodes.new("ShaderNodeBsdfGlass")
        vidrio.inputs["IOR"].default_value = 1.5
        vidrio.inputs["Roughness"].default_value = 0.0
        vidrio.inputs["Color"].default_value = (0.9, 0.93, 0.9, 1)
        arbol.links.new(vidrio.outputs[0], salida.inputs[0])
        malla.materials.append(mat)
        obj = bpy.data.objects.new("lente_mirilla", malla)
        escena.collection.objects.link(obj)
        try:
            obj.visible_shadow = False
        except AttributeError:
            pass
        u, v, f, c = LENTE["u"], LENTE["v"], LENTE["f"], LENTE["centro"]
        m = Matrix(((u[0], v[0], f[0], c[0]), (u[1], v[1], f[1], c[1] ), (u[2], v[2], f[2], c[2] - PARK), (0, 0, 0, 1)))
        piv = LENTE["pivote"]
        obj.parent = padre                                       # viaja con el grupo "mirilla"
        obj.matrix_parent_inverse = Matrix.Translation(-Vector((piv[0], piv[1], piv[2] - PARK)))
        obj.matrix_basis = m
        print("[creador] Lente de la mirilla colocada")

    lista = bpy.app.handlers.frame_change_pre
    for h in [h for h in lista if getattr(h, "__name__", "") == "lente_mirilla"]:
        lista.remove(h)
    lista.append(lente_mirilla)


_ajustar_opciones()
_escenas_en_silencio()
_ganchos_blender()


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


def _swap(fuera, dentro, t):
    return llevar(fuera, t=t) + traer(dentro, t=t)


def _susto(t):
    """Un sobresalto: el tronco da un respingo hacia atrás y vuelve."""
    out = []
    for i in ("alerta_torso", "alerta_ojos"):
        out += [{"id": i, "t": t, "dur": 0.07, "girar": (0, 7, 0), "suave": "lineal"},
                {"id": i, "t": t + 0.02, "dur": 0.2, "girar": (0, -7, 0), "suave": "suave"}]
    return out


def _sombra_hace(**accion):
    """La misma acción para el cuerpo de la sombra y para su brazo (caminan y giran juntos)."""
    return [dict(accion, id="sombra"), dict(accion, id="sombra_brazo")]


def _brazo(t, grados, dur=0.3):
    """Sube (grados < 0) o baja el brazo de la sombra hacia delante."""
    return [{"id": "sombra_brazo", "t": t, "dur": dur, "girar": (0, grados, 0), "suave": "suave"}]


def _nudillos(*ts):
    """Un golpe de nudillos en cada t: el brazo ya levantado da un golpe seco y vuelve."""
    out = []
    for t in ts:
        out += [{"id": "sombra_brazo", "t": t - 0.009, "dur": 0.08, "girar": (0, -14, 0), "suave": "lineal"},
                {"id": "sombra_brazo", "t": t + 0.002, "dur": 0.12, "girar": (0, 14, 0), "suave": "suave"}]
    return out


DS = (SOMBRA2[0] - SOMBRA1[0], SOMBRA2[1] - SOMBRA1[1], 0)       # de la puerta 4D a la 4E

# Los "t" de sonidos y acciones están ajustados a las palabras de la voz (salida/…/linea_tiempo_es.json).
T_GRITO = 0.66                    # en 1a: cuándo empieza el grito (con «un grito»)
T_TIROS = (0.42, 0.48, 0.54)
# al incorporarte: la cobija simulada cambia a su forma «doblada sobre las piernas»; la de tiras
# (si faltan los modelos) dobla la parte del pecho girándola por la cintura
_DESTAPA = (_swap("cobija_acostado", "cobija_sentado", T_GRITO + 0.1) if COBIJA_TELA else
            llevar("cobija_lados", t=T_GRITO + 0.06)
            + [{"id": "cobija_pecho", "t": T_GRITO + 0.095, "dur": 0.55, "girar": (0, -180, 0), "suave": "suave"}])       # en 1b: los tres disparos (con «tres disparos»)

ESCENAS = [
    # 1a ─ Gancho: duermes; abajo, un grito, y te incorporas ─────────────────
    {
        "es": "Son las 2:14. Abajo se oye un grito.",
        "en": "It's 2:14. Downstairs, a scream.",
        "camara": mira((0.35, -1.25, HZ + 1.5), (2.0, 1.25, HZ + 0.7)),
        "camara_fin": mira((0.6, -0.95, HZ + 1.42), (2.0, 1.25, HZ + 0.72)),
        # con el grito abres los ojos y te incorporas (medio segundo); la cobija del pecho va por
        # delante de ti y queda doblada sobre las piernas
        "acciones": llevar("alerta_parp", t=T_GRITO + 0.06) + traer("alerta_ojos", t=T_GRITO + 0.06)
                    + [{"id": i, "t": T_GRITO + 0.1, "dur": 0.5, "girar": (0, -90, 0), "suave": "suave"}
                       for i in ("alerta_torso", "alerta_ojos")]
                    + _DESTAPA,
        "sonidos": _sonidos("grito", T_GRITO),
    },
    # 1b ─ Sentado en la cama: tres disparos y un respingo con cada uno ──────
    {
        "es": "Es la voz de tu vecino del tercero. Luego, tres disparos. Y después… silencio.",
        "en": "It's the voice of your neighbor from the third floor. Then, three gunshots. And then… silence.",
        "camara": mira((P_SENTADO[0] - 1.75, P_SENTADO[1] + 1.485, HZ + 1.05), (P_SENTADO[0] - 0.15, P_SENTADO[1] + 0.1, HZ + 1.0)),
        "corte": True,
        "camara_fin": mira((P_SENTADO[0] - 1.35, P_SENTADO[1] + 1.185, HZ + 1.1), (P_SENTADO[0] - 0.15, P_SENTADO[1] + 0.05, HZ + 1.05)),
        "acciones": _susto(T_TIROS[0]) + _susto(T_TIROS[1]) + _susto(T_TIROS[2]),
        "sonidos": _sonidos("disparo", *T_TIROS) + _sonidos("latido", 0.92),
    },
    # 2 ─ El celular suena en la mesa de noche ───────────────────────────────
    {
        "es": "Y justo ahora, tu celular empieza a sonar. A todo volumen. Te llama Marta, la vecina de enfrente.",
        "en": "And right now, your phone starts ringing. At full volume. It's Marta, the neighbor across the hall.",
        # desde el lado de la pared y mirando hacia el loft: los subtítulos y avisos flotan a 1 m
        # de la cámara, así que detrás del celular tiene que quedar el suelo (lejos), no la pared
        "camara": mira((CEL[0] + 0.22, CEL[1] - 0.03, CEL[2] + 0.22), (CEL[0] - 0.065, CEL[1], CEL[2])),
        "corte": True,
        "camara_fin": mira((CEL[0] + 0.19, CEL[1] - 0.01, CEL[2] + 0.19), (CEL[0] - 0.065, CEL[1], CEL[2])),
        "acciones": llevar("cel_mesa_off", t=0.2) + traer("cel_mesa_on", t=0.2)
                    + _vibra("cel_mesa_on", 0.22, 0.012) + _vibra("cel_mesa_on", 0.4, 0.012)
                    + _vibra("cel_mesa_on", 0.58, 0.012) + _vibra("cel_mesa_on", 0.76, 0.012),
        # dos frases enteras y una tercera que se corta cuando cuelgas (escena siguiente)
        "sonidos": _sonidos("tono", 0.2, 0.55) + _sonidos("tono_corto", 0.93),
    },
    # 3a ─ Cortas la llamada: la pantalla se apaga ───────────────────────────
    {
        "es": "Lo cortas. Demasiado tarde.",
        "en": "You hang up. Too late.",
        "camara": mira((P_SENTADO[0] - 1.55, P_SENTADO[1] - 1.25, HZ + 1.3), (P_SENTADO[0] - 0.2, P_SENTADO[1], HZ + 0.95)),
        "corte": True,
        "camara_fin": mira((P_SENTADO[0] - 1.3, P_SENTADO[1] - 1.05, HZ + 1.25), (P_SENTADO[0] - 0.2, P_SENTADO[1], HZ + 0.97)),
        "acciones": llevar("tu_alerta", "alerta_torso", "alerta_ojos", "cel_mesa_on") + traer("tu_sentado", "cel_mano_on")
                    + llevar("cel_mano_on", t=0.24) + traer("cel_mano_off", t=0.24),
        "sonidos": _sonidos("pop", 0.24) + _sonidos("latido", 0.62),
    },
    # 3b ─ El pasillo: en la escalera, los pasos se detienen… y suben ────────
    {
        "es": "En la escalera, unos pasos se detienen. Y empiezan a subir.",
        "en": "On the stairs, footsteps stop. And start coming up.",
        "camara": mira((PX + 0.3, -4.6, HZ + 0.7), (PX, PAS_Y1, HZ + 1.45)),
        "corte": True,
        "camara_fin": mira((PX + 0.2, -6.4, HZ + 0.7), (PX, PAS_Y1, HZ + 1.45)),
        "acciones": _parpadeo("luz_pasillo", 0.14, 0.18, 0.5, 0.56, 0.84),
        "sonidos": _sonidos("pisada", 0.03, 0.14, 0.25, 0.36, 0.66, 0.76, 0.86, 0.96) + _sonidos("latido", 0.5),
    },
    # 4a ─ Te escribe Marta: «escribiendo…» ──────────────────────────────────
    {
        "es": "Te escribe Marta:",
        "en": "Marta texts you:",
        "camara": mira((P_SENTADO[0] - 1.45, P_SENTADO[1] + 1.25, HZ + 1.1), (P_SENTADO[0] - 0.15, P_SENTADO[1] + 0.05, HZ + 1.0)),
        "corte": True,
        "camara_fin": mira((P_SENTADO[0] - 1.2, P_SENTADO[1] + 1.05, HZ + 1.12), (P_SENTADO[0] - 0.15, P_SENTADO[1] + 0.05, HZ + 1.03)),
        "acciones": llevar("cel_mano_off") + traer("cel_chat", "chat_escribe")
                    + _vibra("cel_chat", 0.08, 0.03) + _vibra("chat_escribe", 0.08, 0.03),
        "sonidos": _sonidos("vibra", 0.02),
    },
    # 4b ─ El chat, de cerca: los mensajes llegan uno a uno ──────────────────
    {
        "es": "«Lo vi por la mirilla. Va puerta por puerta. Toca y escucha si hay alguien».",
        "en": "'I saw him through the peephole. He's going door to door. He knocks and listens for anyone inside.'",
        # cámara rasante y celular inclinado: tras él quedan los pies de la cama y el suelo (a más
        # de 1 m), para que la manta no tape los subtítulos
        # (y cerca: el celular llena la mitad de abajo de la pantalla y deja libre la zona del subtítulo)
        "camara": mira((CEL2[0] + 0.175, CEL2[1] - 0.012, CEL2[2] + 0.135), (CEL2[0] - 0.04, CEL2[1], CEL2[2] + 0.02)),
        "corte": True,
        "camara_fin": mira((CEL2[0] + 0.165, CEL2[1] - 0.006, CEL2[2] + 0.128), (CEL2[0] - 0.04, CEL2[1], CEL2[2] + 0.02)),
        "acciones": traer("chat_m1", t=0.02) + _swap("chat_escribe", "chat_linea", 0.02)
                    + _swap("chat_linea", "chat_escribe", 0.17) + traer("chat_m2", t=0.28) + _swap("chat_escribe", "chat_linea", 0.28)
                    + _swap("chat_linea", "chat_escribe", 0.42) + traer("chat_m3", t=0.53) + _swap("chat_escribe", "chat_linea", 0.53),
        "sonidos": _sonidos("pop", 0.02, 0.28, 0.53) + _sonidos("latido", 0.8),
    },
    # 5a ─ En tu puerta, con el ojo en la mirilla ────────────────────────────
    {
        "es": "Ya está en tu piso.",
        "en": "He's already on your floor.",
        "camara": mira((PX + 0.75, -0.75, HZ + 1.75), (PX - 0.05, -2.9, HZ + 1.15)),
        "corte": True,
        "camara_fin": mira((PX + 0.6, -1.1, HZ + 1.72), (PX - 0.05, -2.9, HZ + 1.15)),
        "acciones": llevar("tu_sentado", "cel_chat", "chat_linea", "chat_m1", "chat_m2", "chat_m3") + traer("tu_puerta"),
        "sonidos": _sonidos("pisada", 0.1, 0.45, 0.8),
    },
    # 5b ─ Por la mirilla: la sombra va de puerta en puerta y gira hacia la tuya ─
    {
        "es": "Toca una puerta. Espera. Siguiente puerta. Toca. Espera. Por la mirilla ves su sombra… girando hacia la tuya.",
        "en": "He knocks on a door. Waits. Next door. Knocks. Waits. Through the peephole you see his shadow… turning toward yours.",
        "camara": mira(CAM_MIRILLA, MIRA_CAM_MIRILLA),
        "corte": True,
        "deriva": 0,
        "acciones": traer("mirilla", "sombra", "sombra_brazo") + _parpadeo("luz_pasillo", 0.1, 0.56, 0.6)
                    # ante la 4D: brazo arriba, dos golpes de nudillos, baja el brazo y escucha
                    + _brazo(0.012, -62, 0.12) + _nudillos(0.034, 0.06) + _brazo(0.1, 62, 0.5)
                    # camina hasta la 4E (más cerca de ti)
                    + _sombra_hace(t=0.165, dur=0.35, girar=(0, 0, 90), suave="suave")
                    + _sombra_hace(t=0.175, durf=0.12, mover=DS, suave="suave")
                    + _sombra_hace(t=0.275, dur=0.3, girar=(0, 0, 90), suave="suave")
                    + _brazo(0.31, -62, 0.25) + _nudillos(0.345, 0.371) + _brazo(0.42, 62, 0.5)
                    # y gira despacio hacia tu puerta
                    + _sombra_hace(t=0.8, durf=0.1, girar=(0, 0, -90), suave="suave")
                    # ... y da unos pasos hacia ella (por la lente se agranda y se deforma)
                    + _sombra_hace(t=0.87, durf=0.13, mover=(PX - SOMBRA2[0], -5.9 - SOMBRA2[1], 0), suave="suave"),
        "sonidos": _sonidos("toc_lejos", 0.034, 0.06, 0.345, 0.371) + _sonidos("pisada", 0.19, 0.23, 0.27)
                   + _sonidos("latido", 0.86),
    },
    # 6a ─ Tres golpes en tu puerta ──────────────────────────────────────────
    {
        "es": "Tres golpes en tu puerta. Suaves.",
        "en": "Three knocks on your door. Soft ones.",
        "camara": mira((PX + 0.8, 0.4, HZ + 1.0), (PX + 0.05, -2.9, HZ + 0.95)),
        "corte": True,
        "camara_fin": mira((PX + 0.72, 0.1, HZ + 1.0), (PX + 0.05, -2.9, HZ + 0.95)),
        "acciones": llevar("tu_puerta", "mirilla", "sombra", "sombra_brazo") + traer("tu_atras", "pies", "cel6_off")
                    + _tiembla("puerta_casa", 0.44, 0.012, eje=1, paso=0.006)
                    + _tiembla("puerta_casa", 0.52, 0.012, eje=1, paso=0.006)
                    + _tiembla("puerta_casa", 0.6, 0.012, eje=1, paso=0.006),
        "sonidos": _sonidos("toc", 0.44, 0.52, 0.6) + _sonidos("latido", 0.8),
    },
    # 6b ─ El celular vibra en tu mano: Marta otra vez ───────────────────────
    {
        "es": "Y en tu mano, el celular vuelve a vibrar. Es Marta otra vez.",
        "en": "And in your hand, the phone buzzes again. It's Marta again.",
        "camara": mira(OJOS_CEL, (CEL6[0], CEL6[1], CEL6[2] + 0.01)),
        "corte": True,
        "deriva": 0,
        "acciones": llevar("cel6_off", t=0.26) + traer("cel6", t=0.26)
                    # (el temblor empieza más de un fotograma después de traer la pantalla: si dos
                    # acciones del mismo grupo caen en el mismo fotograma, la primera clave se pisa
                    # y el celular aparece flotando en escenas anteriores)
                    + _vibra("cel6", 0.32, 0.012) + _vibra("cel6", 0.62, 0.012),
        # sin aviso aquí: los avisos flotan a 1 m de la cámara y el celular (a 30 cm) lo taparía
        "sonidos": _sonidos("vibra", 0.26, 0.62) + _sonidos("latido", 0.5, 0.85),
    },
    # 6c ─ Te escuchó: al otro lado de tu puerta, prepara su arma ────────────
    {
        "es": "Te escuchó. Al otro lado de la puerta, prepara su arma… para entrar.",
        "en": "He heard you. On the other side of the door, he readies his gun… to come in.",
        # a ras de suelo, hacia tu puerta: la rendija de luz y las sombras de sus pies, quietas
        "camara": mira((PX - 1.0, -0.35, HZ + 0.4), (PX + 0.12, -2.9, HZ + 0.75)),
        "corte": True,
        "camara_fin": mira((PX - 0.9, -0.6, HZ + 0.4), (PX + 0.12, -2.9, HZ + 0.75)),
        # cortas la llamada (la pantalla se apaga); él apoya la mano en la puerta
        "acciones": llevar("cel6") + traer("cel6_off") + _tiembla("puerta_casa", 0.5, 0.005, eje=1, paso=0.004),
        "sonidos": _sonidos("latido", 0.02, 0.2),      # el segundo, en la pausa tras «Te escuchó»
    },
    # 6d ─ ... y en el silencio se oye la recarga (sin voz encima; la cámara sigue acercándose) ─
    {
        "es": "…",
        "en": "…",
        "camara_fin": mira((PX - 0.85, -0.78, HZ + 0.4), (PX + 0.12, -2.9, HZ + 0.75)),
        "acciones": _tiembla("puerta_casa", 0.1, 0.004, eje=1, paso=0.01),
        "sonidos": _sonidos("recarga", 0.04),
    },
    # 7a ─ Ya sabe que estás aquí ────────────────────────────────────────────
    {
        "es": "Ya sabe que estás aquí. ¿Qué haces?",
        "en": "He knows you're here. What do you do?",
        # desde la cocina, mirando hacia arriba: la cama (con su hueco oscuro) a la derecha, el
        # ventanal con la escalera de incendios al fondo y tú entre los dos
        "camara": mira((-0.3, -2.2, HZ + 0.7), (1.573, 2.436, HZ + 2.325)),
        "corte": True,
        "camara_fin": mira((-0.27, -2.08, HZ + 0.7), (1.573, 2.436, HZ + 2.3)),
        "acciones": llevar("tu_atras", "cel6_off") + traer("tu_centro"),
        "sonidos": _sonidos("latido", 0.05, 0.6) + _sonidos("toc", 0.45, 0.52),
    },
    # 7b ─ Opción A: debajo de la cama, a ras del suelo, mirando tu puerta ───
    {
        "es": "¿Te escondes debajo de la cama… y rezas para que el celular no vuelva a sonar?",
        "en": "Do you hide under the bed… and pray the phone doesn't ring again?",
        "camara": mira(CAM_CAMA, MIRA_CAMA),
        "corte": True,
        "deriva": 0,
        # al final, un fundido a negro muy corto: el plano B empieza limpio
        "acciones": llevar("tu_centro") + traer("pov_cama") + llevar("pov_cama", t=0.97) + traer("telon_a", "telon_b", t=0.97)
                    # las sombras de sus pies se mueven tras la rendija de luz
                    + [{"id": "pies", "t": 0.3, "dur": 1.0, "mover": (0.14, 0, 0), "suave": "suave"},
                       {"id": "pies", "t": 0.62, "dur": 1.0, "mover": (-0.2, 0, 0), "suave": "suave"}],
        "opciones": {"es": ["A) Te escondes debajo de la cama"], "en": ["A) Hide under the bed"]},
        "opciones_t": 0.03,
        "opciones_cola": 0.0,     # la tarjeta A se va con el corte (no sigue sobre el plano B)
        "sonidos": _sonidos("latido", 0.25, 0.7) + _sonidos("toc", 0.5),
    },
    # 7c ─ Opción B: fuera, en la escalera de incendios, con la calle abajo ──
    {
        "es": "¿O sales por la ventana a la escalera de incendios, a cuatro pisos del suelo?",
        "en": "Or do you climb out the window onto the fire escape, four floors above the ground?",
        "camara": mira(CAM_FUERA, MIRA_FUERA),
        "corte": True,
        "camara_fin": mira((CAM_FUERA[0] - 0.5, CAM_FUERA[1], CAM_FUERA[2]), (MIRA_FUERA[0], MIRA_FUERA[1], MIRA_FUERA[2] - 0.5)),
        "acciones": llevar("telon_a") + traer("tu_fuera") + llevar("telon_b", t=0.035)
                    + _tiembla("fe_plat", 0.3, 0.02) + _tiembla("fe_plat", 0.7, 0.02),
        "opciones": {"es": ["B) Sales por la ventana"], "en": ["B) Climb out the window"]},
        "opciones_t": 0.04,
        "opciones_cola": 0.0,
        "sonidos": _sonidos("golpe", 0.3, 0.7) + _sonidos("latido", 0.5),
    },
    # 7d ─ La decisión: las dos tarjetas ─────────────────────────────────────
    {
        "es": "Comenta A o B.",
        "en": "Comment A or B.",
        "final": True,
        "camara": mira((-0.3, -2.2, HZ + 0.7), (1.573, 2.436, HZ + 2.325)),
        "corte": True,
        "camara_fin": mira((-0.27, -2.08, HZ + 0.7), (1.573, 2.436, HZ + 2.3)),
        "acciones": llevar("tu_fuera") + traer("tu_centro"),
        "opciones": {"es": ["A) Te escondes debajo de la cama", "B) Sales por la ventana"],
                     "en": ["A) Hide under the bed", "B) Climb out the window"]},
        "opciones_t": 0.03,
        "cierre": {"es": "ELIGE EN LOS\nCOMENTARIOS\nPARA LA PARTE 2", "en": "CHOOSE IN\nTHE COMMENTS\nFOR PART 2"},
        "cierre_t": 0.3,
        "celebrar": False,
        "sonidos": _sonidos("latido", 0.1, 0.5, 0.85) + _sonidos("toc", 0.3, 0.36),
    },
]
