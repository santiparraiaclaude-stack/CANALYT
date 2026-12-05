"""Historia interactiva de terror: «Puerta por puerta» (parte 2). Sigue la opción B de la parte 1
(ganó 11 a 3 en Instagram): sales por la ventana a la escalera de incendios.

La puerta revienta justo cuando ya tienes medio cuerpo fuera. Bajas por la escalera de hierro,
helada, que cruje con cada paso. Arriba, en tu cuarto, sus pasos van hacia la ventana. Te pegas a
la pared. El celular vibra: Marta, otra vez, y el botón de silencio lleva meses roto. Una mano se
apoya en el marco, justo encima de tu cabeza. Marta te escribe: «Baja al tercero. La ventana está
abierta». Abajo, la ventana del tercero (la del vecino que gritó) está abierta y a oscuras.
¿Cómo sabe Marta que estás fuera? Arriba, el metal cruje: él también sale.
Al final el espectador elige: A) entras por la ventana del tercero, B) sigues bajando a la calle,
aunque la última escalera está atascada.

El intruso NO se ve nunca claro: es una silueta negra sin rasgos, a contraluz, sin armas. Sin sangre.

CÓMO ESTÁ MONTADO (las piezas comunes vienen de «Puerta por puerta» parte 1)
  - El mismo loft del piso 4 (HZ = 18 m), visto ahora casi siempre desde FUERA, por el ventanal.
    La puerta del apartamento gira sobre su bisagra; tras ella, un vano de luz caliente del pasillo.
  - La escalera de incendios baja PEGADA a la fachada (en la parte 1 iba por fuera): así puedes
    «pegarte a la pared». Plataformas en cada piso hasta el primero, y desde allí una escalera
    descolgable atascada a 3 m del suelo.
  - La fachada de tu edificio (en la parte 1 no se veía) con la ventana del 3B, abierta, sin luz y
    con la cortina moviéndose.
  - Lo que cambia en un corte (poses, pantallas del celular, el intruso) son grupos «aparcados»
    60 m bajo el suelo que se traen o se llevan con una acción.
  - Cada escena lleva "tono" (urgente, susurro, tenso, miedo, desesperado, neutro, intriga,
    pregunta): cómo debe sonar la voz. Con VOZ_NATURAL, cada frase se genera oyendo la anterior y
    la siguiente (entonación seguida).
  - Tarjetas A/B redondeadas de colores, como en «Autostop».
"""
import json
import math
import os
import random
import sys

from piezas import COLORES, cilindro, cubo, esfera, grupo, luz, modelo, segmento, texto3d

TITULO = {"es": "PARTE 2\nPUERTA POR PUERTA", "en": "PART 2\nDOOR TO DOOR"}
VOZ = "htFfPSZGJwjBv1CL0aMD"   # la misma voz de ElevenLabs que la parte 1
VOZ_NATURAL = True
TEMA = "terror"
ESTILO = "terror"
AMBIENTE = "ambiente"
DURACION_MAXIMA = 90
CAMARA = {"lente": 28}

rnd = random.Random(217)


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
               (PX - 0.5, -2.9, HZ))          # (el pivote en la bisagra: la puerta revienta hacia dentro)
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

    p += _cobija_puesta()
    return p


# =============================================================================
# ESCALERA DE INCENDIOS: por fuera del ventanal. En esta parte los tramos van PEGADOS a la fachada
# (y = 3.2): la zona para caminar de cada plataforma queda por fuera, junto a la baranda.
# =============================================================================
FE_X0, FE_X1, FE_Y0, FE_Y1 = -2.6, 2.8, 3.2, 4.5
HUECO = (-1.6, 0.4)                       # por aquí llega, pegado a la pared, el tramo de abajo
HUECO_HZ = (-1.6, 1.45)
TR_X0, TR_X1 = 1.4, -1.6                  # cada tramo sube 3 m de derecha a izquierda
TR_Y = (3.28, 3.81)                       # zancas del tramo (pegado a la pared)
TR_YC = (TR_Y[0] + TR_Y[1]) / 2
HIERRO = "acero"


def _plataforma(z, id=None, hueco=HUECO):
    p = []
    for k in range(13):                                      # rejilla de pletinas
        y = FE_Y0 + 0.07 + 0.1 * k
        tramos = [(FE_X0, FE_X1)] if y > 3.86 else [(FE_X0, hueco[0]), (hueco[1], FE_X1)]
        for xa, xb in tramos:
            p.append(cubo(((xa + xb) / 2, y, z - 0.015), (xb - xa, 0.06, 0.03), HIERRO, "ninguna"))
    for x in (FE_X0, hueco[0], hueco[1], FE_X1):             # vigas
        p.append(cubo((x, (FE_Y0 + FE_Y1) / 2, z - 0.07), (0.06, FE_Y1 - FE_Y0, 0.08), HIERRO, "ninguna"))
    for y in (FE_Y0 + 0.03, FE_Y1):
        p.append(cubo(((FE_X0 + FE_X1) / 2, y, z - 0.07), (FE_X1 - FE_X0, 0.06, 0.08), HIERRO, "ninguna"))
    for x in (FE_X0 + 0.1, 1.0, FE_X1 - 0.1):                # tornapuntas contra la fachada
        p.append(segmento((x, FE_Y1, z - 0.1), (x, FE_Y0 + 0.02, z - 1.0), 0.025, HIERRO, "ninguna"))
    for zz, r in ((1.0, 0.028), (0.5, 0.016)):               # baranda: pasamanos y larguero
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
    """Un tramo de escalera de hierro pegado a la pared: zancas, 11 peldaños y pasamanos (solo por
    fuera: por dentro está la pared)."""
    p = []
    for y in TR_Y:
        p.append(segmento((TR_X0, y, z0), (TR_X1, y, z0 + 3), 0.035, HIERRO, "ninguna"))
    y = TR_Y[1]
    p.append(segmento((TR_X0, y, z0 + 0.95), (TR_X1, y, z0 + 3.95), 0.024, HIERRO, "ninguna"))
    for k in (0, 3, 6, 9, 12):
        x = TR_X0 + (TR_X1 - TR_X0) * k / 12
        p.append(cilindro((x, y, z0 + 3 * k / 12 + 0.475), 0.014, 0.95, HIERRO, "ninguna"))
    for k in range(1, 12):
        x = TR_X0 + (TR_X1 - TR_X0) * k / 12
        p.append(cubo((x, TR_YC, z0 + 3 * k / 12), (0.24, 0.5, 0.025), HIERRO, "ninguna"))
    return grupo(id, p, (TR_X1, TR_YC, z0 + 3)) if id else p


def peldano(k, z0=HZ - 3):
    """Dónde pisas en el peldaño k (1 = abajo ... 11 = arriba) del tramo que empieza en z0."""
    return (TR_X0 + (TR_X1 - TR_X0) * k / 12, TR_YC, z0 + 3 * k / 12 + 0.0125)


Z_BAJA = HZ - 12                          # la última plataforma (primer piso, a 6 m de la calle)
ESC_X = (1.95, 2.45)                      # la escalera descolgable: por fuera de la baranda
ESC_Y = FE_Y1 + 0.12
ESC_FONDO = 3.1                           # hasta dónde baja (atascada): a 3 m del suelo


def _escalera_incendios():
    # en tu piso el hueco sobre el tramo es más largo: desde el tramo se ve tu ventanal
    p = _plataforma(HZ + 3) + _plataforma(HZ, "fe_plat", HUECO_HZ)
    for z in (HZ - 3, HZ - 6, HZ - 9, Z_BAJA):
        p += _plataforma(z)
    p += _tramo(HZ - 3, "fe_baja")
    for z in (HZ - 6, HZ - 9, Z_BAJA):
        p += _tramo(z)
    p += grupo("maceta", [modelo(FK + "pottedplant", (-2.25, 4.15, HZ), alto=0.62, anim="ninguna")],
               (-2.25, 4.15, HZ))
    # el ala del edificio a la izquierda del ventanal: fachada de ladrillo que mira hacia +X
    for piso in range(-6, 3):
        for k, y in enumerate((4.2, 6.2)):
            ventana = k == 1 and piso in (-4, -2, 1)
            p.append(modelo(MK + ("brick-window-trim" if ventana else "brick-plain-3"),
                            (-2.9, y, HZ + 3 * piso), rumbo=90, anim="ninguna"))
    p.append(cubo((-6.0, 5.2, 12.0), (6.0, 4.0, 24.0), "ladrillo", "ninguna"))
    # una ventana encendida en el ala, dos pisos más abajo
    p.append(cubo((-2.78, 6.2, HZ - 4.5), (0.03, 0.9, 1.7), "ventana_calida", "ninguna", brillo=1.6))
    p.append(luz((-1.4, 5.6, HZ - 4.6), (1.0, 0.68, 0.38), 40, 0.3, "ninguna"))
    # la luna, por fuera: perfila el hierro contra la niebla
    p.append(luz((1.5, 7.5, HZ + 5.5), (0.5, 0.62, 1.0), 380, 1.0, "ninguna"))
    p.append(luz((1.5, 8.5, HZ - 4.0), (0.5, 0.62, 1.0), 160, 1.0, "ninguna"))
    # --- la escalera descolgable, atascada a medio bajar -----------------------------------
    p += _descolgable()
    return p


def _descolgable():
    x0, x1 = ESC_X
    y, ztop, zbot = ESC_Y, Z_BAJA + 1.0, ESC_FONDO
    p = []
    for x in (x0, x1):                                       # largueros, algo torcidos
        p.append(segmento((x, y, ztop), (x + 0.04, y + 0.12, zbot), 0.022, HIERRO, "ninguna"))
    n = int((ztop - zbot) / 0.3)
    for k in range(1, n + 1):                                # barrotes
        f = k / (n + 1)
        z = ztop + (zbot - ztop) * f
        p.append(segmento((x0 + 0.04 * f, y + 0.12 * f, z), (x1 + 0.04 * f, y + 0.12 * f, z), 0.013, HIERRO, "ninguna"))
    for z in (Z_BAJA + 0.15, Z_BAJA + 0.9):                  # las guías donde se ha trabado
        p.append(cubo(((x0 + x1) / 2, y - 0.04, z), (0.62, 0.1, 0.06), "negro", "ninguna"))
    p.append(cubo(((x0 + x1) / 2, y + 0.02, Z_BAJA + 0.5), (0.1, 0.06, 0.22), "rojo", "ninguna", brillo=0.15))  # el seguro
    # la calle, abajo: una farola que la ilumina y unas cajas junto a la pared
    p.append(modelo(KK + "streetlight", (4.6, 5.8, 0), alto=5.6, rumbo=90, anim="ninguna"))
    p.append(luz((4.6, 6.9, 5.2), (1.0, 0.72, 0.42), 220, 0.3, "ninguna"))
    p.append(luz((2.2, 5.0, 1.5), (1.0, 0.72, 0.42), 25, 0.5, "ninguna"))
    p.append(modelo(FK + "cardboardboxclosed", (-0.4, 3.75, 0), largo=0.6, rumbo=8, anim="ninguna"))
    p.append(modelo(FK + "cardboardboxclosed", (0.3, 3.7, 0), largo=0.5, rumbo=-14, anim="ninguna"))
    return p


# =============================================================================
# LA FACHADA de tu edificio (cara a la calle, y = 3.1), con la ventana del 3B
# =============================================================================
V3_X0, V3_X1 = 0.8, 2.8                   # hueco de la ventana del 3B (justo bajo tu ventanal)
V3_Z0, V3_Z1 = HZ - 3 + 0.5, HZ - 3 + 2.0
V3_C = ((V3_X0 + V3_X1) / 2, 3.1, (V3_Z0 + V3_Z1) / 2)


def _fachada():
    p = []
    for piso in range(-6, 3):
        z = HZ + 3 * piso
        for x in (-2.2, -0.2, 1.8, 3.8, 5.8, 7.8):
            if piso == 0 and x < 4.5:
                continue                                      # tu piso: el ventanal y sus machones
            if piso == -1 and x == 1.8:
                continue                                      # la ventana del 3B (abajo)
            pieza = "brick-plain-3"
            if x in (5.8, 7.8) and piso % 2 == 0 or (x == -0.2 and piso in (-3, 1)):
                pieza = "brick-window-trim"
            p.append(modelo(MK + pieza, (x, 3.1, z), rumbo=180, anim="ninguna"))
    for x in (-2.2, -0.2, 1.8, 3.8, 5.8, 7.8):                # cornisa
        p.append(modelo(MK + "cornice-brick-center", (x, 3.2, HZ + 9), rumbo=180, anim="ninguna"))
    # el bloque, por detrás de la fachada (sin tocar tu loft ni el hueco del 3B)
    p.append(cubo((3.2, -3.0, (HZ - 0.2) / 2), (12.0, 8.0, HZ - 0.2), "ladrillo", "ninguna"))
    p.append(cubo((3.2, -3.0, (HZ + 3.2 + HZ + 9) / 2), (12.0, 8.0, 9 - 3.2), "ladrillo", "ninguna"))
    # --- la ventana del 3B: antepecho, dintel, marco, una hoja abierta y la cortina -------
    z = HZ - 3
    p.append(_pared(1.8, 3.1, 180, z - 0.5, "brick-plain-1"))
    p.append(_pared(1.8, 3.1, 180, z + 2.0, "brick-plain-1"))
    y = 3.16
    for x in (V3_X0, (V3_X0 + V3_X1) / 2, V3_X1):
        p.append(cubo((x, y, V3_C[2]), (0.07, 0.08, V3_Z1 - V3_Z0), "concreto", "ninguna", brillo=0.05))
    for zz in (V3_Z0, V3_Z1):
        p.append(cubo((V3_C[0], y, zz), (V3_X1 - V3_X0 + 0.07, 0.08, 0.07), "concreto", "ninguna", brillo=0.05))
    p.append(cubo((V3_C[0], y + 0.1, V3_Z0 - 0.03), (V3_X1 - V3_X0 + 0.2, 0.2, 0.05), "concreto", "ninguna"))  # alféizar
    # hoja izquierda, cerrada: vidrio oscuro con un reflejo de la luna
    xm = (V3_X0 + V3_X1) / 2
    p.append(cubo(((V3_X0 + xm) / 2, y - 0.02, V3_C[2]), (0.92, 0.01, 1.42), "noche", "ninguna", brillo=0.08))
    p.append(segmento((V3_X0 + 0.15, y - 0.01, V3_Z1 - 0.2), (V3_X0 + 0.45, y - 0.01, V3_Z1 - 0.5), 0.01,
                      "blanco", "ninguna", brillo=0.4))
    # hoja derecha: abierta hacia fuera, girada sobre la bisagra del lado derecho
    a = math.radians(-70)
    c = (V3_X1 - 0.5 * math.cos(a), y + 0.02 - 0.5 * math.sin(a), V3_C[2])
    hoja = [cubo(c, (0.96, 0.05, 1.46), "concreto", "ninguna", (0, 0, -70), brillo=0.05),
            cubo(c, (0.82, 0.06, 1.3), "noche", "ninguna", (0, 0, -70), brillo=0.06)]
    p += grupo("hoja_3b", hoja, (V3_X1, y + 0.02, V3_C[2]))
    # dentro: oscuro del todo
    p.append(cubo((V3_C[0], 2.3, V3_C[2]), (V3_X1 - V3_X0 + 0.4, 1.4, V3_Z1 - V3_Z0 + 0.4), "negro", "ninguna"))
    # la cortina: tiras claras colgadas de una barra; la mitad de la hoja abierta sale hacia fuera
    for nombre, xa, xb in (("cortina_izq", V3_X0 + 0.08, xm - 0.05), ("cortina_der", xm + 0.05, V3_X1 - 0.08)):
        tiras = []
        n = 7
        for k in range(n):
            x = xa + (xb - xa) * (k + 0.5) / n
            tiras.append(cubo((x, 3.0 + 0.025 * (k % 2), V3_Z1 - 0.72), ((xb - xa) / n + 0.02, 0.02, 1.38),
                              "blanco", "ninguna", brillo=0.18))
        p += grupo(nombre, tiras, ((xa + xb) / 2, 3.0, V3_Z1 - 0.03))
    p.append(cilindro((V3_C[0], 3.0, V3_Z1 - 0.03), 0.012, V3_X1 - V3_X0, "negro", "ninguna", (0, 90, 0)))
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
# TARJETAS A/B de esta historia: recuadro de esquinas redondeadas, la letra en un círculo de color
# (A, brasa; B, verde frío) y el texto limpio, sin contorno. Se dibujan desde aquí, dentro de
# Blender, en lugar de las tarjetas del sistema; las demás historias siguen con las suyas.
# =============================================================================
ELEGIDA = {"letra": "B", "tras": 0.95}     # la tarjeta que ganó en la parte 1 (escena de entrada)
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
        for i_op, op in enumerate(opciones):
            n = len(op["items"])
            # escena de entrada: las tarjetas de la parte 1 y, tras ELEGIDA["tras"] s, gana una
            gana = ELEGIDA["letra"] if i_op == 0 and ELEGIDA else None
            f_sel = M.fr(op["t0"] + ELEGIDA["tras"]) if gana else None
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
                if gana:
                    if letra != gana:                       # la perdedora se apaga
                        M.pop(objs, f0, f_sel)
                        apagada = [placa("op_fondo", w, h, r, (0.03, 0.03, 0.035), cam, (0, y, -1.001)),
                                   texto(letra, 72 * px, (0.25, 0.25, 0.27), cam, (x_letra, y - 2 * px, -1.0)),
                                   texto(resto, (58 if len(resto) <= 20 else 52) * px, (0.3, 0.3, 0.32), cam,
                                         (64 * px, y - 2 * px, -1.0), ancho=690 * px)]
                        for o in apagada:
                            M.visible_entre(o, f_sel, f1)
                        continue
                    M.pop(objs, f0, f1)                     # la ganadora se enciende y sale «GANÓ»
                    for o in [placa("op_halo", w + 36 * px, h + 36 * px, r + 18 * px, color, cam, (0, y, -1.002)),
                              placa("op_lleno", w, h, r, tuple(c * 0.32 + 0.02 for c in color), cam, (0, y, -1.0008))]:
                        M.visible_entre(o, f_sel, f1)
                    yb = y + h / 2 + 30 * px
                    M.pop([placa("op_gano", 230 * px, 70 * px, 35 * px, color, cam, (w / 2 - 130 * px, yb, -0.9995)),
                           texto("GANÓ", 44 * px, LETRA_TARJETA, cam, (w / 2 - 130 * px, yb - 2 * px, -0.999))],
                          f_sel, f1)
                    continue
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


# =============================================================================
# EL INTRUSO: una silueta negra sin rasgos y sin nada en las manos (como en la parte 1)
# =============================================================================
def silueta(pos, rumbo, id, brazo=None):
    """La silueta, mirando según rumbo (0 = hacia -Y, 180 = hacia +Y). brazo = (codo, mano) del brazo
    derecho en coordenadas del cuerpo; si no, cuelga."""
    N = "negro"
    rot = (0, 0, rumbo)

    def L(p):
        return local(pos, rumbo, p)

    p = [cubo(L((0, 0, 0.98)), (0.54, 0.3, 1.12), N, "ninguna", rot),                 # abrigo largo
         cubo(L((0, 0, 0.28)), (0.4, 0.2, 0.56), N, "ninguna", rot),                  # piernas
         esfera(L((0, 0, 1.5)), (0.64, 0.34, 0.3), N, "ninguna", rot),                # hombros
         esfera(L((0, -0.03, 1.73)), (0.26, 0.27, 0.3), N, "ninguna", rot),           # cabeza, algo caída
         segmento(L((-0.3, 0, 1.45)), L((-0.33, -0.02, 0.72)), 0.06, N, "ninguna")]
    codo, mano = brazo or ((0.33, -0.02, 1.08), (0.33, -0.02, 0.72))
    p += [segmento(L((0.3, 0, 1.45)), L(codo), 0.06, N, "ninguna"), segmento(L(codo), L(mano), 0.055, N, "ninguna"),
          esfera(L(mano), 0.14, N, "ninguna")]
    return grupo(id, p, pos)


# =============================================================================
# POSES, CELULAR Y CÁMARAS
# =============================================================================
P_VENT, R_VENT = (2.25, 3.42, HZ), 180               # 1: saliendo por el ventanal, de cara a la calle
P_ESC0 = (peldano(5)[0], 3.64, peldano(5)[2])       # en el tramo, bajo tu ventanal (aún separado)
P_ESC = (P_ESC0[0], 3.5, P_ESC0[2])                 # ... y pegado a la pared
R_ESC = 90                                          # mirando escalera abajo (+X); la pared, a su izquierda
R_CEL = 180                                         # con el celular: la espalda contra la pared, hacia la calle
CELP = local(P_ESC, R_CEL, (0.05, -0.42, 1.1))      # el celular en la mano
OJOS = local(P_ESC, R_CEL, (0.05, -0.28, 1.34))     # tu mirada sobre él
MP = Movil(CELP, R_CEL + 180)
P_INT_SALE = (2.0, 2.75, HZ)                       # 11: el intruso sale por el ventanal...
D_INT_SALE = (0, 1.05, 0)                           # ... hasta la plataforma

CAM_A = (V3_C[0] + 0.45, 6.1, HZ - 3 + 1.6)        # opción A: ante la ventana del 3B
MIRA_A = (V3_C[0] + 0.05, 2.6, HZ - 3 + 1.2)
CAM_B = (ESC_X[0] + 0.1, ESC_Y + 0.75, Z_BAJA + 1.55)     # opción B: asomado sobre la descolgable
MIRA_B = (ESC_X[0] + 0.45, ESC_Y + 1.6, 0.0)


def _mano_marco():
    """El brazo del intruso que se apoya en el travesaño de abajo del ventanal (sale de dentro)."""
    N = "negro"
    # (la mano, en el borde de fuera del antepecho: el ladrillo tiene grosor y la taparía)
    hombro, codo, mano = (0.15, 2.35, HZ + 1.42), (0.12, 2.85, HZ + 0.95), (0.08, 3.3, HZ + VZ0 + 0.07)
    p = [segmento(hombro, codo, 0.06, N, "ninguna"), segmento(codo, mano, 0.055, N, "ninguna"),
         esfera(mano, (0.15, 0.13, 0.08), N, "ninguna")]
    for k in range(4):                                       # los dedos, cayendo por el borde
        x = mano[0] - 0.05 + 0.033 * k
        p.append(segmento((x, mano[1] + 0.03, mano[2]), (x, mano[1] + 0.07, mano[2] - 0.06), 0.014, N, "ninguna"))
    # un poco de luz de luna por fuera: sin ella, la mano negra no se distingue del cuarto a oscuras
    p.append(luz((mano[0] + 0.35, mano[1] + 0.55, mano[2] - 0.1), (0.5, 0.62, 1.0), 4, 0.15, "ninguna"))
    return aparcar(grupo("mano_marco", p, mano))


def _celular():
    p = []
    m = MP
    boton = cubo(m.g(0.47, 0.32, 0.05), (0.004, 0.028, 0.005), "acero", "ninguna", m.rot)   # el de silencio (roto)
    p += aparcar(grupo("celp_llamada", ui_llamada(m, "2:17") + [boton], CELP) + luz_cel(CELP, "celp_llamada"))
    p += aparcar(grupo("celp_off", m.cuerpo() + [m.rect(0, 0, 0.79, 1.58, "fachada", 0)], CELP))
    p += aparcar(grupo("celp_chat", ui_chat(m, "2:17"), CELP) + luz_cel(CELP, "celp_chat", 0.9, (0.95, 0.9, 0.82)))
    p += aparcar(grupo("chat_linea", ui_estado_chat(m, "en línea"), CELP))
    p += aparcar(grupo("chat_escribe", ui_estado_chat(m, "escribiendo…"), CELP))
    p += aparcar(grupo("chat_b1", ui_globo(m, ["Baja al tercero."], 0.385, "2:17"), CELP))
    p += aparcar(grupo("chat_b2", ui_globo(m, ["La ventana", "está abierta."], 0.13, "2:17"), CELP))
    # tu pulgar, que aprieta el botón lateral
    pulgar = [esfera(m.g(0.66, 0.3, 0.03), (0.034, 0.024, 0.02), "piel", "ninguna", m.rot, brillo=B_CUERPO),
              segmento(m.g(0.66, 0.3, 0.03), m.g(1.1, -0.1, -0.15), 0.012, "piel", "ninguna", brillo=B_CUERPO)]
    p += aparcar(grupo("pulgar", pulgar, m.g(0.66, 0.3, 0.03)))
    return p


def pulsa(t, veces=3, paso=0.1):
    """El pulgar aprieta el botón lateral y vuelve, `veces` veces."""
    a, b = MP.g(0, 0, 0), MP.g(-1, 0, 0)
    n = math.dist(a, b)
    d = tuple((b[i] - a[i]) / n * 0.006 for i in range(3))
    out = []
    for k in range(veces):
        out += [{"id": "pulgar", "t": t + paso * k, "dur": 0.08, "mover": d, "suave": "suave"},
                {"id": "pulgar", "t": t + paso * k + paso * 0.5, "dur": 0.08, "mover": tuple(-v for v in d), "suave": "suave"}]
    return out


def _personas():
    p = []
    # 1) saliendo por el ventanal, agarrado al marco por detrás
    p += persona(P_VENT, R_VENT, "tu_ventana", brazo_a=((0.3, 0.05, 1.18), (0.36, 0.22, 1.5)),
                 brazo_b=((-0.3, 0.05, 1.18), (-0.36, 0.22, 1.5)))
    # 3..) en el tramo, con la mano derecha en el pasamanos
    p += aparcar(persona(P_ESC0, R_ESC, "tu_pared", brazo_a=((0.3, -0.02, 1.02), (0.31, -0.18, 0.97))))
    # 5, 6, 8) pegado a la pared, con el celular en la mano
    p += aparcar(persona(P_ESC, R_CEL, "tu_cel", brazo_a=((0.28, -0.1, 1.04), (0.1, -0.4, 1.07))))
    # el intruso: en la puerta (1), cruzando tu cuarto (3), en el ventanal (7) y saliendo (11)
    p += aparcar(silueta((PX, -2.62, HZ), 180, "int_puerta"))
    p += aparcar(silueta((1.5, -1.5, HZ), 193, "int_cuarto"))
    p += aparcar(silueta((0.15, 2.35, HZ), 180, "int_ventana"))
    p += aparcar(silueta(P_INT_SALE, 180, "int_sale"))
    p += _mano_marco()
    return p


def _luces_puerta():
    """Tras la puerta reventada: el vano lleno de la luz del pasillo y esa luz entrando en el cuarto."""
    vano = [cubo((PX, -2.97, HZ + 1.08), (1.0, 0.02, 2.16), "ventana_calida", "ninguna", brillo=6.0),
            luz((PX, -2.4, HZ + 1.9), (1.0, 0.78, 0.5), 45, 0.2, "ninguna")]
    cuarto = [luz((0.9, 0.5, HZ + 2.3), (1.0, 0.75, 0.48), 30, 0.6, "ninguna")]
    return aparcar(grupo("vano", vano, (PX, -2.97, HZ))) + aparcar(grupo("luz_cuarto", cuarto, (0.9, 0.5, HZ)))


def _telones():
    """Cajas negras alrededor de las cámaras de las opciones A y B: un fundido corto entre los dos
    planos (los rótulos, a 1 m, quedan dentro y se ven)."""
    return (aparcar(grupo("telon_a", [cubo(CAM_A, (2.4, 2.4, 2.4), "negro", "ninguna")], CAM_A))
            + aparcar(grupo("telon_b", [cubo(CAM_B, (2.4, 2.4, 2.4), "negro", "ninguna")], CAM_B)))


ESCENARIO = (_apartamento() + _escalera_incendios() + _fachada() + _ciudad() + _personas() + _celular()
             + _luces_puerta() + _telones())


# =============================================================================
# SONIDOS nuevos de esta parte (sintetizados; si hay grabaciones en sonidos/<tipo>/, se usan esas)
# =============================================================================
def _s_cruje(r):
    """El hierro de la escalera cruje bajo un pie: un chirrido grave que tiembla y un golpe seco."""
    n = int(0.9 * FREC)
    out, fase = [], 0.0
    for i in range(n):
        t = i / FREC
        f0 = 140 + 60 * math.sin(2 * math.pi * 1.3 * t) + 25 * math.sin(2 * math.pi * 23 * t)
        fase += 2 * math.pi * f0 / FREC
        saw = (fase / math.pi) % 2 - 1
        env = min(1.0, t / 0.05) * math.exp(-t * 3.2)
        out.append(0.6 * saw * env * (0.6 + 0.4 * math.sin(2 * math.pi * 9 * t))
                   + 0.8 * r.uniform(-1, 1) * math.exp(-t * 60))
    return _norma(_filtra(out, 0.25))


def _s_portazo(r):
    """La puerta reventada de una patada: crujido de madera, golpe grave y el rebote contra la pared."""
    n = int(1.2 * FREC)
    out, fase = [0.0] * n, 0.0
    for i in range(n):
        t = i / FREC
        fase += 2 * math.pi * (55 + 90 * math.exp(-t * 30)) / FREC
        out[i] = (r.uniform(-1, 1) * math.exp(-t * 14) + 1.2 * math.sin(fase) * math.exp(-t * 9))
    i0 = int(0.42 * FREC)                                    # el rebote contra la pared
    for i in range(int(0.3 * FREC)):
        t = i / FREC
        out[i0 + i] += 0.5 * (r.uniform(-1, 1) * math.exp(-t * 40) + math.sin(2 * math.pi * 120 * t) * math.exp(-t * 25))
    return _norma(_filtra(out, 0.3))


SONIDOS_PROPIOS.update({
    "cruje": (_s_cruje, 0.5, 1.5, ("thump", 0.8)),
    "portazo": (_s_portazo, 1.0, 2.0, ("hit", 1.3)),
})
_registrar_sonidos()


# =============================================================================
# Un ajuste que el sistema no trae: "opciones_cola" en una escena dice cuánto siguen en pantalla
# sus tarjetas al acabar la escena (con 0 se van en el corte). Igual que en la parte 1.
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




def _ondea(id, t, grados=14, paso=0.07):
    """La cortina sale hacia fuera con el aire y se queda ondeando (los giros suman cero)."""
    return [{"id": id, "t": t + paso * k, "durf": paso, "girar": (grados * f, 0, 0), "suave": "suave"}
            for k, f in enumerate((1.0, -0.6, 0.45, -0.7, 0.5, -0.65))]


def _sonidos(tipo, *ts):
    return [{"tipo": tipo, "t": t} for t in ts]


OPC_A = {"es": "A) Entras al tercero", "en": "A) Go in on the 3rd floor"}
OPC_B = {"es": "B) Bajas a la calle", "en": "B) Climb down to the street"}

CAM_PARED = (P_ESC[0] + 0.9, 3.84, P_ESC[2] + 1.0)       # 4: de frente, desde abajo, por el hueco
CARA = (P_ESC[0], P_ESC[1], P_ESC[2] + 1.5)
C_PULGAR, M_PULGAR = MP.g(2.4, -1.6, 2.6), MP.g(0.35, 0.8, 0.6)
CAM_FINAL, MIRA_FINAL = (3.6, 7.6, HZ + 0.4), (0.4, 3.4, HZ - 0.6)

OPC_P1 = {"es": ["A) Te escondes debajo de la cama", "B) Sales por la ventana"],
          "en": ["A) Hide under the bed", "B) Climb out the window"]}

ESCENAS = [
    # 0 ─ Entrada: las tarjetas de la parte 1 y gana la B (enlaza con el video anterior) ─
    {
        "es": "Ganó la opción B. Salgo por la ventana.",
        "en": "Option B won. I climb out the window.",
        "tono": "tenso",
        "camara": mira((-0.3, -2.2, HZ + 0.7), (1.573, 2.436, HZ + 2.325)),
        "camara_fin": mira((-0.27, -2.08, HZ + 0.7), (1.573, 2.436, HZ + 2.3)),
        "opciones": OPC_P1,
        "opciones_t": 0.0,
        "opciones_cola": 0.0,
        "sonidos": _sonidos("golpe", 0.28) + _sonidos("latido", 0.6),
    },
    # 1 ─ Gancho: la puerta revienta y tú ya estás saliendo por el ventanal ─────────────
    {
        "es": "¡La puerta revienta! Y tú ya tienes medio cuerpo fuera de la ventana.",
        "en": "The door bursts open! And you're already halfway out the window.",
        "tono": "urgente",
        "camara": mira((1.7, 6.3, HZ + 1.5), (1.75, -1.0, HZ + 1.15)),
        "corte": True,
        "camara_fin": mira((1.72, 5.95, HZ + 1.45), (1.75, -1.0, HZ + 1.15)),
        "acciones": [{"id": "puerta_casa", "t": 0.0, "dur": 0.18, "girar": (0, 0, 104), "suave": "lineal"},
                     {"id": "puerta_casa", "t": 0.06, "dur": 0.3, "girar": (0, 0, -14), "suave": "suave"}]
                    + traer("vano", "luz_cuarto", "int_puerta")
                    + [{"id": "tu_ventana", "t": 0.04, "durf": 0.8, "mover": (0, 0.32, 0), "suave": "suave"}],
        "sonidos": _sonidos("golpe", 0.02) + _sonidos("portazo", 0.0) + _sonidos("latido", 0.55, 0.85),
    },
    # 2 ─ Bajas: el hierro helado cruje con cada paso (tus ojos, escalera abajo) ─────────
    {
        "es": "Cuatro pisos. El metal de la escalera está helado y cruje con cada paso.",
        "en": "Four floors up. The metal of the fire escape is freezing and it creaks with every step.",
        "tono": "susurro",
        "camara": mira((2.2, 5.2, HZ + 1.2), (0.6, 3.9, 0.0)),
        "corte": True,
        "camara_fin": mira((2.15, 5.15, HZ + 0.9), (0.6, 3.9, 0.0)),
        "acciones": llevar("tu_ventana") + _tiembla("fe_baja", 0.15, 0.012) + _tiembla("fe_baja", 0.45, 0.012)
                    + _tiembla("fe_baja", 0.75, 0.012),
        "sonidos": _sonidos("cruje", 0.13, 0.43, 0.73) + _sonidos("latido", 0.9),
    },
    # 3 ─ Desde abajo: su sombra cruza tu cuarto, despacio, hacia el ventanal ───────────
    {
        "es": "Arriba, en tu cuarto, sus pasos. Despacio. Hacia la ventana.",
        "en": "Above you, in your room, his footsteps. Slow. Toward the window.",
        "tono": "tenso",
        "camara": mira((1.7, 7.4, HZ + 0.9), (0.45, 2.6, HZ + 0.25)),
        "corte": True,
        "camara_fin": mira((1.65, 7.1, HZ + 0.9), (0.45, 2.6, HZ + 0.25)),
        "acciones": traer("tu_pared") + llevar("int_puerta") + traer("int_cuarto")
                    + [{"id": "int_cuarto", "t": 0.05, "durf": 0.32, "mover": (-1.0, 1.4, 0), "suave": "lineal"},
                       {"id": "int_cuarto", "t": 0.37, "durf": 0.3, "mover": (0.0, 1.6, 0), "suave": "lineal"},
                       {"id": "int_cuarto", "t": 0.67, "durf": 0.28, "mover": (0.9, 0.7, 0), "suave": "lineal"}],
        "sonidos": _sonidos("pisada", 0.12, 0.32, 0.52, 0.72, 0.9) + _sonidos("latido", 0.4, 0.8),
    },
    # 4 ─ Te pegas a la pared ───────────────────────────────────────────────────────────
    {
        "es": "Te pegas a la pared. Ni respiras.",
        "en": "You press yourself against the wall. You don't even breathe.",
        "tono": "susurro",
        "camara": mira(CAM_PARED, CARA),
        "corte": True,
        "camara_fin": mira((CAM_PARED[0] - 0.12, CAM_PARED[1] - 0.02, CAM_PARED[2]), CARA),
        "acciones": [{"id": "tu_pared", "t": 0.08, "dur": 0.45, "mover": (0, P_ESC[1] - P_ESC0[1], 0), "suave": "suave"}],
        "sonidos": _sonidos("latido", 0.25, 0.55, 0.85),
    },
    # 5 ─ El celular vibra: Marta, otra vez ─────────────────────────────────────────────
    {
        "es": "Y entonces, tu celular vibra en el bolsillo. Marta. Otra vez.",
        "en": "And then, your phone buzzes in your pocket. Marta. Again.",
        "tono": "miedo",
        "camara": mira(OJOS, (CELP[0], CELP[1], CELP[2] + 0.01)),
        "corte": True,
        "deriva": 0,
        "acciones": llevar("tu_pared") + traer("tu_cel", "celp_off") + _swap("celp_off", "celp_llamada", 0.3)
                    + _vibra("celp_llamada", 0.34, 0.012) + _vibra("celp_llamada", 0.66, 0.012),
        "sonidos": _sonidos("vibra", 0.32, 0.64) + _sonidos("latido", 0.9),
    },
    # 6 ─ El pulgar aprieta el botón de silencio... y no pasa nada ──────────────────────
    {
        "es": "Y no puedes silenciarlo: el botón lleva meses roto.",
        "en": "And you can't silence it: the button has been broken for months.",
        "tono": "desesperado",
        "camara": mira(C_PULGAR, M_PULGAR),
        "corte": True,
        "deriva": 0,
        "acciones": traer("pulgar") + pulsa(0.18, 3, 0.11) + _vibra("celp_llamada", 0.1, 0.012)
                    + _vibra("celp_llamada", 0.6, 0.012)
                    # (mientras sigue aparcada) la mano del intruso se coloca dentro del cuarto
                    + [{"id": "mano_marco", "t": 0.5, "dur": 0.04, "mover": (0, -0.4, 0.15), "suave": "lineal"}],
        "sonidos": _sonidos("vibra", 0.1, 0.6) + _sonidos("pop", 0.19, 0.3, 0.41),
    },
    # 7 ─ Una mano negra se apoya en el marco, justo encima de tu cabeza ────────────────
    {
        "es": "Una mano se apoya en el marco de la ventana. Justo encima de tu cabeza.",
        "en": "A hand rests on the window frame. Right above your head.",
        "tono": "susurro",
        # desde fuera: él en el ventanal, con el brazo apoyado, y tú debajo de la plataforma
        "camara": mira((1.1, 6.7, HZ + 0.25), (0.1, 3.2, HZ + 0.05)),
        "corte": True,
        "camara_fin": mira((1.05, 6.45, HZ + 0.25), (0.1, 3.2, HZ + 0.05)),
        "acciones": llevar("tu_cel", "celp_llamada", "pulgar", "int_cuarto") + traer("tu_pared", "int_ventana", "mano_marco")
                    + [{"id": "mano_marco", "t": 0.2, "dur": 0.7, "mover": (0, 0.4, -0.15), "suave": "suave"}],
        "sonidos": _sonidos("toc", 0.36) + _sonidos("latido", 0.5, 0.8),
    },
    # 8 ─ El chat de Marta: «Baja al tercero. La ventana está abierta» ──────────────────
    {
        "es": "Lees el mensaje: «Baja al tercero. La ventana está abierta».",
        "en": "You read the message: 'Go down to the third floor. The window is open.'",
        "tono": "neutro",
        "camara": mira(OJOS, (CELP[0], CELP[1], CELP[2] + 0.01)),
        "corte": True,
        "deriva": 0,
        "acciones": llevar("tu_pared") + traer("tu_cel", "celp_chat", "chat_escribe") + _vibra("celp_chat", 0.03, 0.012)
                    + traer("chat_b1", t=0.2) + _swap("chat_escribe", "chat_linea", 0.2)
                    + _swap("chat_linea", "chat_escribe", 0.34) + traer("chat_b2", t=0.5) + _swap("chat_escribe", "chat_linea", 0.5),
        "sonidos": _sonidos("vibra", 0.02) + _sonidos("pop", 0.2, 0.5),
    },
    # 9 ─ Abajo, la ventana del 3B: abierta, a oscuras, con la cortina fuera ────────────
    {
        "es": "Abajo, la ventana del tercero está abierta. La del vecino que gritó.",
        "en": "Below, the third-floor window is open. The one belonging to the neighbor who screamed.",
        "tono": "tenso",
        "camara": mira((0.9, 4.75, HZ - 0.3), (V3_C[0], 3.1, V3_C[2])),
        "corte": True,
        "camara_fin": mira((1.0, 4.7, HZ - 0.4), (V3_C[0], 3.1, V3_C[2])),
        "acciones": llevar("tu_cel", "celp_chat", "chat_linea", "chat_b1", "chat_b2") + traer("tu_pared")
                    + _ondea("cortina_der", 0.1) + _ondea("cortina_izq", 0.25, 5),
        "sonidos": _sonidos("latido", 0.45, 0.85),
    },
    # 10 ─ ¿Cómo sabe Marta que estás fuera? ─────────────────────────────────────────────
    {
        "es": "Pero, ¿cómo sabe Marta que estás fuera?",
        "en": "But how does Marta know you're outside?",
        "tono": "intriga",
        "camara": mira((P_ESC[0] + 1.2, P_ESC[1] + 0.1, CARA[2] - 0.02), CARA),
        "corte": True,
        "camara_fin": mira((P_ESC[0] + 1.06, P_ESC[1] + 0.08, CARA[2] - 0.01), CARA),
        "sonidos": _sonidos("latido", 0.3, 0.75),
    },
    # 11 ─ Arriba, el metal cruje: él también sale por el ventanal ──────────────────────
    {
        "es": "Arriba, el metal cruje. Él también está saliendo. ¿Qué haces?",
        "en": "Above, the metal creaks. He's coming out too. What do you do?",
        "tono": "tenso",
        "camara": mira((3.6, 5.6, HZ - 0.6), (1.6, 3.4, HZ + 0.6)),
        "corte": True,
        "camara_fin": mira((3.45, 5.45, HZ - 0.6), (1.6, 3.4, HZ + 0.6)),
        "acciones": llevar("int_ventana", "mano_marco") + traer("int_sale")
                    + [{"id": "int_sale", "t": 0.2, "durf": 0.45, "mover": D_INT_SALE, "suave": "suave"}]
                    + _tiembla("fe_plat", 0.42, 0.02) + _tiembla("fe_plat", 0.62, 0.02) + _tiembla("fe_baja", 0.5, 0.012),
        "sonidos": _sonidos("cruje", 0.4, 0.6) + _sonidos("golpe", 0.42) + _sonidos("latido", 0.85),
    },
    # A ─ Opción A: ante la ventana del 3B, a oscuras ────────────────────────────────────
    {
        "es": "¿Entras por la ventana del tercero, como dice Marta?",
        "en": "Do you climb in through the third-floor window, like Marta says?",
        "tono": "pregunta",
        "camara": mira(CAM_A, MIRA_A),
        "corte": True,
        "camara_fin": mira((CAM_A[0], CAM_A[1] - 0.12, CAM_A[2]), MIRA_A),
        "acciones": _ondea("cortina_der", 0.05, 10) + traer("telon_a", "telon_b", t=0.97),
        "opciones": {"es": [OPC_A["es"]], "en": [OPC_A["en"]]},
        "opciones_t": 0.03,
        "opciones_cola": 0.0,     # la tarjeta A se va con el corte (no sigue sobre el plano B)
        "sonidos": _sonidos("latido", 0.25, 0.7),
    },
    # B ─ Opción B: la última escalera, atascada a 3 m de la calle ───────────────────────
    {
        "es": "¿O sigues bajando hasta la calle, aunque la última escalera está atascada?",
        "en": "Or do you keep climbing down to the street, even though the last ladder is stuck?",
        "tono": "pregunta",
        "camara": mira(CAM_B, MIRA_B),
        "corte": True,
        "camara_fin": mira((CAM_B[0], CAM_B[1] - 0.1, CAM_B[2] + 0.05), MIRA_B),
        "acciones": llevar("telon_a") + llevar("telon_b", t=0.035),
        "opciones": {"es": [OPC_B["es"]], "en": [OPC_B["en"]]},
        "opciones_t": 0.04,
        "opciones_cola": 0.0,
        "sonidos": _sonidos("cruje", 0.5) + _sonidos("latido", 0.25, 0.75),
    },
    # Final ─ La decisión: las dos tarjetas, con los dos en la escalera ──────────────────
    {
        "es": "Comenta A o B para la parte 3.",
        "en": "Comment A or B for part 3.",
        "tono": "neutro",
        "final": True,
        "camara": mira(CAM_FINAL, MIRA_FINAL),
        "corte": True,
        "camara_fin": mira((CAM_FINAL[0] - 0.2, CAM_FINAL[1] - 0.3, CAM_FINAL[2]), MIRA_FINAL),
        "opciones": {"es": [OPC_A["es"], OPC_B["es"]], "en": [OPC_A["en"], OPC_B["en"]]},
        "opciones_t": 0.03,
        "cierre": {"es": "ELIGE EN LOS\nCOMENTARIOS\nPARA LA PARTE 3", "en": "CHOOSE IN\nTHE COMMENTS\nFOR PART 3"},
        "cierre_t": 0.3,
        "celebrar": False,
        "sonidos": _sonidos("latido", 0.1, 0.5, 0.85) + _sonidos("cruje", 0.3),
    },
]
