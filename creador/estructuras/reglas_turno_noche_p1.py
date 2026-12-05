"""Historia interactiva de terror: «Reglas del turno de noche» (parte 1). Cuenta «Tú decides 3D».

Son las 2:51 de tu primera noche en una gasolinera perdida en la carretera. El encargado se ha ido
en el único coche y te ha dejado una hoja de reglas. Regla 3: si entra alguien sin reflejo en el
cristal, no lo mires. Regla 5: si el surtidor del fondo se enciende solo, no salgas (y se enciende).
En el monitor, la cámara 3 se llena de rayas y aparece alguien junto al surtidor. Regla 7: nunca
dejes a un cliente sin atender; y a mano: «el almacén solo se cierra por dentro». Suena la
campanita, alguien se para delante de ti y en el cristal solo estás tú... y tu reflejo levanta la
cabeza. Al final el espectador elige: A) lo atiendes sin mirarlo, B) corres al almacén.

El cliente NO se ve nunca de frente: es un abrigo negro sin cara (solo torso y manga) y una mano
pálida. Sin sangre. Sin marcas: surtidores, tienda y carteles son genéricos.

CÓMO ESTÁ MONTADO
  - Todo el archivo va en METROS REALES y se construye a ESCALA S (2.5): los textos de pantalla
    (título, subtítulos, avisos, tarjetas) flotan a 1 unidad de la cámara, y en los primeros
    planos (la hoja, el monitor, la moneda) la cámara está a menos de 1 m. A escala 2.5 nada tapa
    los textos y la niebla del estilo se cierra a unos 60 m «reales».
  - Cámaras en primera persona con cam(desde, hacia): la cámara gira sobre sí misma.
  - Lo que cambia en un corte (pantallas, la figura, el reflejo, el marco de la ventana) son
    grupos «aparcados» bajo el suelo que se traen o se llevan con una acción (como en «Autostop»
    y «Puerta por puerta»). Las luces que parpadean son grupos que se llevan y se traen.
  - "tomas" en una escena: un corte de cámara DENTRO de la frase, enganchado a una palabra de la
    voz ("tras": "salgas."). Así no hay que partir la frase en dos (cada escena añade 0,5 s de
    pausa). Dentro de esas escenas los tiempos se dan con F(toma, fracción). Lo resuelve
    _ajustar_plan(), sin tocar creador/guion.py.
  - Cada escena lleva "tono" y VOZ_NATURAL = True (entonación seguida, como «Puerta por puerta» 2).
  - Tarjetas A/B redondeadas de colores, como en «Autostop» y «Puerta por puerta».
  - Sonidos propios sintetizados (zumbido del fluorescente, motor que se aleja, viento, campanita,
    pasos, respiración, pitido y clic del surtidor, chispa, moneda): se registran desde aquí.

El kit horizonte() pone una ciudad en el fondo y aquí «no hay nada en kilómetros»: el fondo son
pinos, postes de luz y niebla. calle(), habitacion() y sotano() no encajan con una gasolinera.
"""
import math
import random
import sys
import types

from piezas import COLORES, cilindro, cubo, esfera, grupo, luz, modelo, segmento, texto3d

TITULO = {"es": "PARTE 1\nREGLAS DEL\nTURNO DE NOCHE", "en": "PART 1\nNIGHT SHIFT RULES"}
VOZ = "htFfPSZGJwjBv1CL0aMD"   # la misma voz de ElevenLabs que las otras historias de la cuenta
VOZ_NATURAL = True
TEMA = "terror"
ESTILO = "terror"
AMBIENTE = "ambiente"
DURACION_MAXIMA = 90
CAMARA = {"lente": 28}

rnd = random.Random(251)

COLORES.update({
    "suelo_t": (0.2, 0.21, 0.22), "techo_t": (0.16, 0.17, 0.19), "pared_t": (0.2, 0.22, 0.24),
    "zocalo": (0.05, 0.06, 0.08), "aluminio": (0.03, 0.035, 0.04), "mostrador": (0.07, 0.11, 0.13),
    "encimera": (0.3, 0.29, 0.27), "papel": (0.5, 0.49, 0.45), "papel_sombra": (0.3, 0.29, 0.26),
    "resaltador": (0.62, 0.52, 0.1), "tubo_fluo": (0.75, 0.9, 1.0), "luz_fria": (0.7, 0.85, 1.0),
    "nevera": (0.09, 0.1, 0.12), "nevera_luz": (0.45, 0.7, 0.9), "estante": (0.13, 0.14, 0.16),
    "caja_reg": (0.035, 0.035, 0.04), "tecla": (0.3, 0.3, 0.32), "moneda": (0.75, 0.55, 0.16),
    "uniforme": (0.03, 0.16, 0.15), "palida": (0.52, 0.58, 0.57), "metal_puerta": (0.2, 0.22, 0.24),
    "vacio": (0.0, 0.0, 0.0), "patio": (0.1, 0.1, 0.11), "tierra_n": (0.022, 0.026, 0.024),
    "carretera": (0.035, 0.035, 0.04), "linea": (0.5, 0.5, 0.42), "bordillo": (0.3, 0.3, 0.3),
    "marquesina": (0.32, 0.33, 0.35), "franja": (0.6, 0.08, 0.05), "surtidor": (0.42, 0.43, 0.45),
    "surtidor_osc": (0.06, 0.065, 0.075), "pantalla_off": (0.004, 0.006, 0.006),
    "pantalla_on": (0.02, 0.16, 0.07), "cartel_bus": (0.03, 0.08, 0.2), "cartel_blanco": (0.5, 0.5, 0.48),
    "monitor": (0.05, 0.05, 0.055), "cam_fondo": (0.012, 0.03, 0.022), "cam_claro": (0.1, 0.2, 0.15),
    "cam_medio": (0.045, 0.1, 0.075), "cam_osc": (0.004, 0.01, 0.008), "ruido_a": (0.5, 0.55, 0.52),
    "ruido_b": (0.03, 0.04, 0.035), "campana": (0.7, 0.5, 0.14), "refl_pared": (0.1, 0.13, 0.17),
    "refl_osc": (0.012, 0.016, 0.022), "refl_mostrador": (0.03, 0.045, 0.055), "refl_tu": (0.006, 0.012, 0.014),
    "refl_piel": (0.09, 0.075, 0.065), "ojo_luz": (0.85, 0.9, 0.95), "carroceria": (0.05, 0.06, 0.08),
    "trasera": (1.0, 0.03, 0.02), "led_rojo": (1.0, 0.04, 0.02), "cafe": (0.1, 0.05, 0.02),
})
TINTA, TINTA_GRIS, TINTA_AZUL, TINTA_ROJA = (0.012, 0.012, 0.015), (0.1, 0.1, 0.1), (0.01, 0.03, 0.2), (0.45, 0.02, 0.02)
ROJO_LED, VERDE_LED, BLANCO_T = (1.0, 0.05, 0.03), (0.25, 1.0, 0.45), (1.0, 1.0, 1.0)

FK = "furniture-kit/"
NK = "nature-kit/"
CR = "city-kit-roads/"

# =============================================================================
# Escala: todo se escribe en metros reales y se coloca a escala S
# =============================================================================
S = 2.5
PARK = 400.0                              # (unidades) lo aparcado queda bajo el suelo


def P(p):
    return (S * p[0], S * p[1], S * p[2])


def caja(c, dim, color, rot=(0, 0, 0), **k):
    return cubo(P(c), tuple(S * d for d in dim), color, "ninguna", rot, **k)


def bola(c, d, color, rot=(0, 0, 0), **k):
    d = tuple(S * v for v in d) if isinstance(d, (tuple, list)) else S * d
    return esfera(P(c), d, color, "ninguna", rot, **k)


def tubo(a, b, r, color, **k):
    return segmento(P(a), P(b), S * r, color, "ninguna", **k)


def cil(c, r, alto, color, rot=(0, 0, 0), **k):
    return cilindro(P(c), S * r, S * alto, color, "ninguna", rot, **k)


def foco(c, rgb, potencia, radio=0.05, **k):
    return luz(P(c), rgb, potencia, S * radio, "ninguna", **k)


def mod(ident, c, alto=None, largo=None, rumbo=0, **k):
    return modelo(ident, P(c), largo=largo and S * largo, alto=alto and S * alto, rumbo=rumbo,
                  escala=S, anim="ninguna", **k)


def agrupa(nombre, piezas, pivote):
    return grupo(nombre, piezas, P(pivote))


def mv(dx, dy, dz):
    """Un desplazamiento en metros reales, para acciones «mover»."""
    return (S * dx, S * dy, S * dz)


def cam(c, o):
    """Cámara en el punto c mirando hacia o (metros reales). Gira sobre sí misma."""
    dx, dy, dz = (o[i] - c[i] for i in range(3))
    rumbo = math.degrees(math.atan2(dy, dx))
    sube = dz / max(1e-6, math.hypot(dx, dy))
    return {"centro": P(c), "distancia": 0.05, "altura": round(-0.05 * sube, 5), "angulo": round(rumbo + 180, 3)}


def viaje(c0, o0, c1, o1):
    """(cámara, cámara_fin) sin que el ángulo dé la vuelta entera entre las dos."""
    a, b = cam(c0, o0), cam(c1, o1)
    while b["angulo"] - a["angulo"] > 180:
        b["angulo"] -= 360
    while b["angulo"] - a["angulo"] < -180:
        b["angulo"] += 360
    return a, b


def aparcar(piezas):
    for p in piezas:
        p["pos"] = [p["pos"][0], p["pos"][1], p["pos"][2] - PARK]
        if "pivote" in p:
            p["pivote"] = [p["pivote"][0], p["pivote"][1], p["pivote"][2] - PARK]
    return piezas


def traer(*ids, t=0.0):
    return [{"id": i, "t": t, "dur": 0.04, "mover": (0, 0, PARK), "suave": "lineal"} for i in ids]


def llevar(*ids, t=0.0):
    return [{"id": i, "t": t, "dur": 0.04, "mover": (0, 0, -PARK), "suave": "lineal"} for i in ids]


def _swap(fuera, dentro, t):
    return llevar(fuera, t=t) + traer(dentro, t=t)


def _sonidos(tipo, *ts):
    return [{"tipo": tipo, "t": t} for t in ts]


def _parpadeo(id, *ts, apagada=0.02):
    """La luz se apaga un instante en cada t."""
    out = []
    for t in ts:
        out += llevar(id, t=t) + traer(id, t=_mas(t, apagada))
    return out


class F:
    """Un momento dentro de una toma de la escena: F(toma, fracción). Ver _ajustar_plan()."""

    def __init__(self, toma, x):
        self.toma, self.x = toma, x


def _mas(t, d):
    return F(t.toma, t.x + d) if isinstance(t, F) else t + d


# =============================================================================
# Planos: superficies con texto y dibujos (la hoja, el monitor, pantallas, carteles)
# =============================================================================
CAPA = 0.0008


def _un(v):
    n = math.sqrt(sum(c * c for c in v)) or 1.0
    return tuple(c / n for c in v)


def _cruz(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


class Plano:
    """Superficie centrada en c; u = hacia la derecha de quien la lee, n = hacia quien la mira.
    Medidas en metros reales: du a la derecha, dv hacia arriba, dh hacia fuera."""

    def __init__(self, c, n, u=None):
        self.c, self.n = c, _un(n)
        self.u = _un(u) if u else _un(_cruz((0, 0, 1), self.n))
        self.v = _cruz(self.n, self.u)
        r = [[self.u[i], self.v[i], self.n[i]] for i in range(3)]         # columnas u, v, n
        self.rot = (math.degrees(math.atan2(r[2][1], r[2][2])),
                    math.degrees(-math.asin(max(-1.0, min(1.0, r[2][0])))),
                    math.degrees(math.atan2(r[1][0], r[0][0])))

    def L(self, du, dv, dh=0.0):
        return tuple(self.c[i] + self.u[i] * du + self.v[i] * dv + self.n[i] * dh for i in range(3))

    def girado(self, grados, du=0.0, dv=0.0):
        g = math.radians(grados)
        u = tuple(self.u[i] * math.cos(g) + self.v[i] * math.sin(g) for i in range(3))
        return Plano(self.L(du, dv), self.n, u)

    def rect(self, du, dv, w, h, color, brillo=None, capa=0):
        return cubo(P(self.L(du, dv, CAPA * capa)), (S * w, S * h, S * 0.0005), color, "ninguna", self.rot,
                    brillo=brillo)

    def disco(self, du, dv, r, color, brillo=None, capa=0):
        return cilindro(P(self.L(du, dv, CAPA * capa)), S * r, S * 0.0005, color, "ninguna", self.rot, brillo=brillo)

    def texto(self, s, du, dv, tam, color=BLANCO_T, fuerza=1.0, capa=2, ancho=None):
        return texto3d(s, P(self.L(du, dv, CAPA * capa + 0.0004)), S * tam, color, self.rot, fuerza,
                       ancho=ancho and S * ancho, anim="ninguna")


# =============================================================================
# LA TIENDA: 6 x 4,4 m. La fachada de cristal (y = 0) mira a los surtidores (-Y).
# Tú estás detrás del mostrador, de cara a la puerta.
# =============================================================================
TD, TH = 4.4, 2.8                         # fondo y altura de la tienda (x de -3 a 3)
M_X0, M_X1, M_Y0, M_Y1, M_Z = -1.5, 0.95, 1.95, 2.7, 1.0     # el mostrador
OJO = (-0.1, 3.18, 1.56)                  # tus ojos
AY0, AY1, AZ = 1.15, 2.05, 2.05           # hueco de la puerta del almacén (pared derecha, x = 3)
ABRE = 55                                 # grados que está abierta (hacia la tienda)
PUERTA_W = 0.8                            # media anchura de la puerta doble de cristal
FLUO_A = (-1.3, 1.1, TH - 0.08)           # el fluorescente que parpadea (zona de clientes)
FLUO_B = (0.3, 3.0, TH - 0.08)            # el de encima del mostrador
CAMPANA = (0.0, 0.2, 2.42)                # de dónde cuelga la campanita


def _fluorescente(c, id, a_lo_largo_de_y, potencia):
    dim = (0.16, 1.3, 0.05) if a_lo_largo_de_y else (1.3, 0.16, 0.05)
    tub = (0.05, 1.2, 0.03) if a_lo_largo_de_y else (1.2, 0.05, 0.03)
    p = [caja(c, dim, "aluminio")]
    encendido = [caja((c[0], c[1], c[2] - 0.04), tub, "tubo_fluo", brillo=5.0),
                 foco((c[0], c[1], c[2] - 0.25), (0.72, 0.86, 1.0), potencia, 0.25)]
    return p + agrupa(id, encendido, c)


def _gondola(x, y0, y1, alto=1.45):
    """Estantería de pasillo con productos genéricos (cajitas de colores, sin marca)."""
    p = [caja((x, (y0 + y1) / 2, alto / 2), (0.08, y1 - y0, alto), "estante"),
         caja((x, (y0 + y1) / 2, 0.06), (0.7, y1 - y0, 0.12), "zocalo")]
    for nivel in range(4):
        z = 0.3 + nivel * 0.32
        p.append(caja((x, (y0 + y1) / 2, z), (0.66, y1 - y0, 0.025), "estante"))
        for lado in (-1, 1):
            y = y0 + 0.08
            while y < y1 - 0.1:
                w = rnd.uniform(0.07, 0.14)
                h = rnd.uniform(0.1, 0.22)
                p.append(caja((x + lado * 0.2, y + w / 2, z + 0.012 + h / 2), (0.16, w, h),
                              rnd.choice(("rojo", "amarillo", "azul", "verde", "naranja", "turquesa", "blanco",
                                          "morado")), brillo=0.03))
                y += w + rnd.uniform(0.01, 0.05)
    return p


def _neveras():
    """Neveras de bebidas en la pared izquierda: puertas de cristal con luz fría."""
    p = [caja((-2.78, 2.1, 1.05), (0.42, 3.2, 2.1), "nevera")]
    for k in range(4):
        y = 0.9 + 0.8 * k
        p.append(caja((-2.565, y, 1.1), (0.012, 0.7, 1.8), "nevera_luz", brillo=0.5))
        p.append(caja((-2.555, y + 0.31, 1.1), (0.02, 0.03, 0.5), "aluminio"))             # tirador
        for nivel in range(5):
            z = 0.3 + nivel * 0.36
            p.append(caja((-2.556, y, z), (0.012, 0.7, 0.02), "nevera"))
            for j in range(5):                                                           # botellas
                p.append(cil((-2.553, y - 0.27 + 0.135 * j, z + 0.12), 0.035, 0.2,
                             rnd.choice(("rojo", "verde", "azul", "naranja", "cafe")), brillo=0.04))
    p.append(foco((-2.2, 2.1, 1.5), (0.5, 0.75, 1.0), 110, 0.3))
    return p


def _fachada_cristal():
    """La pared de delante: zócalo, perfiles de aluminio y la puerta doble de cristal."""
    p = []
    for sx in (-1, 1):
        x0, x1 = sx * PUERTA_W, sx * 3.0
        xc, w = (x0 + x1) / 2, abs(x1 - x0)
        p.append(caja((xc, 0, 0.25), (w, 0.14, 0.5), "zocalo"))
        p.append(caja((xc, 0, 2.6), (w, 0.14, 0.4), "pared_t"))
        for k in range(3):                                                    # montantes
            p.append(caja((x0 + (x1 - x0) * k / 2, 0, 1.45), (0.06, 0.07, 1.9), "aluminio"))
        p.append(caja((xc, 0, 0.52), (w, 0.07, 0.05), "aluminio"))
        p.append(caja((xc, 0, 2.39), (w, 0.07, 0.05), "aluminio"))
        # un brillo en el cristal (dice «aquí hay vidrio» sin tapar nada)
        p.append(tubo((x0 + sx * 0.3, -0.02, 2.1), (x0 + sx * 0.75, -0.02, 1.5), 0.006, "blanco", brillo=0.25))
    p.append(caja((0, 0, 2.5), (2 * PUERTA_W, 0.14, 0.6), "pared_t"))             # dintel de la puerta
    # las dos hojas: marco de aluminio, tirador y un brillo. La derecha (x > 0) se abre.
    for sx, nombre in ((-1, "hoja_izq"), (1, "hoja_der")):
        x0, x1 = sx * 0.01, sx * PUERTA_W
        xc = (x0 + x1) / 2
        h = [caja((x0 + sx * 0.025, 0, 1.1), (0.05, 0.05, 2.2), "aluminio"),
             caja((x1 - sx * 0.025, 0, 1.1), (0.05, 0.05, 2.2), "aluminio"),
             caja((xc, 0, 0.06), (PUERTA_W, 0.05, 0.12), "aluminio"),
             caja((xc, 0, 2.17), (PUERTA_W, 0.05, 0.06), "aluminio"),
             caja((x0 + sx * 0.12, 0.05, 1.1), (0.03, 0.03, 0.5), "acero"),
             tubo((xc - 0.12, -0.02, 1.85), (xc + 0.12, -0.02, 1.45), 0.005, "blanco", brillo=0.25)]
        p += agrupa(nombre, h, (x1, 0, 0))
    return p


def _campanita():
    c = CAMPANA
    p = [caja((c[0], 0.11, c[2] + 0.02), (0.05, 0.2, 0.02), "aluminio")]              # el brazo, sobre la puerta
    cuelga = [tubo(c, (c[0], c[1], c[2] - 0.07), 0.004, "aluminio"),
              bola((c[0], c[1], c[2] - 0.1), (0.07, 0.07, 0.06), "campana", brillo=0.12),
              cil((c[0], c[1], c[2] - 0.135), 0.05, 0.035, "campana", brillo=0.12),
              cil((c[0], c[1], c[2] - 0.155), 0.058, 0.012, "campana", brillo=0.12),
              bola((c[0], c[1], c[2] - 0.17), 0.022, "aluminio")]                      # el badajo
    return p + agrupa("campana", cuelga, c)


def _almacen():
    """Puerta metálica del almacén (pared derecha), entreabierta hacia la tienda, con su cartel y
    el pestillo por la cara de dentro. Detrás, oscuridad."""
    p = []
    for y in (AY0 - 0.04, AY1 + 0.04):                                         # marco
        p.append(caja((2.98, y, AZ / 2), (0.1, 0.08, AZ), "aluminio"))
    p.append(caja((2.98, (AY0 + AY1) / 2, AZ + 0.04), (0.1, AY1 - AY0 + 0.16, 0.08), "aluminio"))
    p.append(caja((3.9, (AY0 + AY1) / 2, 1.1), (1.6, 1.6, 2.3), "vacio"))            # dentro no se ve nada
    # la hoja gira sobre la bisagra del lado de la fachada (y = AY0)
    a = math.radians(ABRE)
    ancho = AY1 - AY0
    d = (-math.sin(a), math.cos(a))                                          # de la bisagra al canto libre
    nrm = (math.cos(a), math.sin(a))                                         # la cara de dentro
    cx, cy = 3.0 + d[0] * ancho / 2, AY0 + d[1] * ancho / 2
    hoja = [cubo(P((cx, cy, 1.0)), (S * 0.045, S * ancho, S * 2.0), "metal_puerta", "ninguna", (0, 0, ABRE))]
    cara = Plano((cx + nrm[0] * 0.024, cy + nrm[1] * 0.024, 1.0), (nrm[0], nrm[1], 0))
    # pestillo: placa, cerrojo y pomo, cerca del canto libre
    hoja += [cara.rect(-0.3, 0.08, 0.2, 0.09, "aluminio", capa=1),
             cubo(P(cara.L(-0.33, 0.08, 0.02)), (S * 0.24, S * 0.03, S * 0.03), "acero", "ninguna", cara.rot, brillo=0.1),
             cubo(P(cara.L(-0.27, 0.08, 0.045)), (S * 0.03, S * 0.03, S * 0.05), "acero", "ninguna", cara.rot, brillo=0.1),
             cara.rect(0.0, -0.3, 0.7, 0.012, "aluminio", capa=1), cara.rect(0.0, 0.55, 0.7, 0.012, "aluminio", capa=1)]
    p += agrupa("puerta_alm", hoja, (3.0, AY0, 0))
    # el cartel: una banderola sobre la puerta, de cara al mostrador
    rot = Plano((2.6, AY1 + 0.02, 2.33), (-0.25, 1, 0))
    p += [cubo(P(rot.L(0, 0, -0.012)), (S * 0.74, S * 0.2, S * 0.02), "cartel_blanco", "ninguna", rot.rot, brillo=0.25),
          rot.texto("ALMACÉN", 0, -0.005, 0.105, TINTA, 1.0)]
    p.append(caja((2.93, AY1 + 0.02, 2.33), (0.14, 0.02, 0.03), "aluminio"))
    return p


def _mostrador():
    xc, yc, w, d = (M_X0 + M_X1) / 2, (M_Y0 + M_Y1) / 2, M_X1 - M_X0, M_Y1 - M_Y0
    p = [caja((xc, yc, 0.48), (w, d - 0.06, 0.96), "mostrador"),
         caja((xc, yc, M_Z - 0.02), (w + 0.06, d + 0.04, 0.04), "encimera"),
         caja((xc, M_Y0 - 0.005, 0.55), (w - 0.1, 0.02, 0.06), "franja", brillo=0.05)]
    # la mesa baja del monitor, a tu izquierda... (x > M_X1)
    p += [caja((1.3, 2.5, 0.36), (0.66, 0.8, 0.72), "mostrador"), caja((1.3, 2.5, 0.735), (0.7, 0.84, 0.03), "encimera")]
    # caja registradora genérica
    p += [caja((0.55, 2.32, M_Z + 0.06), (0.34, 0.36, 0.12), "caja_reg"),
          cubo(P((0.55, 2.26, M_Z + 0.2)), (S * 0.26, S * 0.03, S * 0.16), "caja_reg", "ninguna", (-20, 0, 0)),
          caja((0.55, 2.47, M_Z + 0.004), (0.36, 0.1, 0.008), "aluminio")]
    reg = Plano((0.55, 2.42, M_Z + 0.123), (0, 0.25, 1), (-1, 0, 0))
    for i in range(4):
        for j in range(3):
            p.append(reg.rect(-0.1 + 0.065 * i, -0.06 + 0.045 * j, 0.05, 0.032, "tecla", capa=1))
    vis = Plano((0.55, 2.279, M_Z + 0.205), (0, math.cos(math.radians(20)), math.sin(math.radians(20))))
    p += [vis.rect(0, 0, 0.2, 0.07, "pantalla_off", capa=1), vis.texto("0.00", 0.04, 0, 0.045, VERDE_LED, 1.4)]
    # cafetera en la punta del mostrador (gotea), con su piloto rojo, y unos vasos
    p.append(mod(FK + "kitchencoffeemachine", (-1.2, 2.3, M_Z), alto=0.36, rumbo=180))
    p.append(bola((-1.2, 2.47, M_Z + 0.25), 0.014, "led_rojo", brillo=4.0))
    for k in range(3):
        p.append(cil((-0.92, 2.2 + 0.085 * k, M_Z + 0.05), 0.035, 0.1, "cartel_blanco"))
    # expositor de chicles junto a la caja
    p.append(caja((0.92, 2.1, M_Z + 0.06), (0.2, 0.16, 0.12), "estante"))
    for k in range(4):
        p.append(caja((0.86 + 0.045 * k, 2.1, M_Z + 0.15), (0.035, 0.12, 0.07),
                      ("rojo", "amarillo", "verde", "azul")[k], brillo=0.03))
    return p


def _tienda():
    p = [caja((0, TD / 2, 0.01), (6.0, TD, 0.04), "suelo_t"),
         caja((0, TD / 2, TH + 0.06), (6.4, TD + 0.3, 0.12), "techo_t"),
         caja((0, TD + 0.06, TH / 2), (6.24, 0.12, TH), "pared_t"),
         caja((-3.06, TD / 2, TH / 2), (0.12, TD, TH), "pared_t"),
         caja((3.06, AY0 / 2, TH / 2), (0.12, AY0, TH), "pared_t"),
         caja((3.06, (AY1 + TD) / 2, TH / 2), (0.12, TD - AY1, TH), "pared_t"),
         caja((3.06, (AY0 + AY1) / 2, (AZ + TH) / 2), (0.12, AY1 - AY0, TH - AZ), "pared_t")]
    for k in range(-3, 4):                                                   # juntas de las baldosas
        p.append(caja((k * 0.9, TD / 2, 0.031), (0.012, TD, 0.004), "zocalo"))
    for k in range(1, 5):
        p.append(caja((0, k * 0.9, 0.031), (6.0, 0.012, 0.004), "zocalo"))
    p += _fachada_cristal() + _campanita() + _almacen() + _mostrador() + _neveras()
    p += _gondola(-1.75, 0.55, 1.75) + _gondola(1.9, 0.35, 0.95, 1.1)
    p += _fluorescente(FLUO_A, "fluo_a", True, 300) + _fluorescente(FLUO_B, "fluo_b", False, 300)
    # detrás de ti: estantería de la pared del fondo (cajetillas genéricas) y un extintor
    for nivel in range(4):
        z = 1.25 + nivel * 0.3
        p.append(caja((-0.4, TD - 0.1, z), (2.6, 0.2, 0.025), "estante"))
        x = -1.6
        while x < 0.8:
            w = rnd.uniform(0.06, 0.1)
            p.append(caja((x + w / 2, TD - 0.1, z + 0.075), (w, 0.14, 0.13),
                          rnd.choice(("blanco", "rojo", "azul_osc", "dorado", "verde")), brillo=0.02))
            x += w + 0.012
    p.append(cil((2.6, TD - 0.2, 0.3), 0.07, 0.5, "rojo"))
    # un felpudo en la entrada y una papelera
    p.append(caja((0, 0.45, 0.036), (1.3, 0.6, 0.012), "zocalo"))
    p.append(mod(FK + "trashcan", (2.55, 0.4, 0), alto=0.6))
    return p


# =============================================================================
# LA HOJA DE REGLAS, arrugada sobre el mostrador entre tus manos, y el reloj rojo
# =============================================================================
HOJA_W, HOJA_H = 0.33, 0.47
_fi = math.radians(4)
HOJA = Plano((-0.1, 2.37, M_Z + 0.004), (0, 0, 1), (-math.cos(_fi), -math.sin(_fi), 0))
V_R3, V_R5, V_R7, V_MANO = 0.095, -0.02, -0.118, -0.182      # altura de cada regla en la hoja
REGLA_3 = "3. SI ENTRA ALGUIEN SIN REFLEJO EN EL CRISTAL, NO LO MIRES"
REGLA_5 = "5. SI EL SURTIDOR DEL FONDO SE ENCIENDE SOLO, NO SALGAS"
REGLA_7 = "7. NUNCA DEJES A UN CLIENTE SIN ATENDER"
RELOJ = (-0.06, 2.07, M_Z)


def _hoja():
    h = HOJA
    p = [h.rect(0, 0, HOJA_W, HOJA_H, "papel")]
    # arrugas: dobleces en cruz y dos pliegues torcidos
    p += [h.rect(0, 0.004, HOJA_W, 0.0014, "papel_sombra", capa=1), h.rect(0.002, 0, 0.0014, HOJA_H, "papel_sombra", capa=1)]
    for g, du, dv, largo in ((24, -0.07, 0.13, 0.13), (-32, 0.09, -0.15, 0.11), (58, 0.11, 0.1, 0.07)):
        p.append(h.girado(g, du, dv).rect(0, 0, largo, 0.0012, "papel_sombra", capa=1))
    p.append(h.girado(45, HOJA_W / 2 - 0.012, HOJA_H / 2 - 0.012).rect(0, 0, 0.05, 0.035, "papel_sombra", capa=1))  # esquina doblada
    p.append(h.texto("REGLAS DEL TURNO DE NOCHE", 0, 0.208, 0.019, TINTA, 1.0))
    p.append(h.rect(0, 0.192, 0.3, 0.002, "vacio", capa=1))
    for s, v in (("1. FICHA AL ENTRAR Y AL SALIR", 0.172), ("2. CUADRA LA CAJA ANTES DE LAS 6:00", 0.152),
                 ("4. REPÓN EL CAFÉ CADA HORA", 0.037), ("6. NO FUMES JUNTO A LOS SURTIDORES", -0.076)):
        p.append(h.texto(s, 0, v, 0.0125, TINTA_GRIS, 1.0))
    # regla 3: subrayada en rojo y con resaltador
    p += [h.rect(0, V_R3, 0.315, 0.086, "resaltador", capa=1),
          h.texto(REGLA_3, 0, V_R3, 0.0215, TINTA, 1.0, ancho=0.3),
          h.rect(0, V_R3 - 0.046, 0.28, 0.003, "rojo", capa=2)]
    p.append(h.texto(REGLA_5, 0, V_R5, 0.0215, TINTA, 1.0, ancho=0.3))
    p.append(h.texto(REGLA_7, 0, V_R7, 0.0215, TINTA, 1.0, ancho=0.3))
    # la nota a mano: torcida y en tinta azul
    nota = h.girado(-5, 0.005, V_MANO)
    p += [nota.texto("el almacén solo se", 0, 0.012, 0.021, TINTA_AZUL, 1.0),
          nota.texto("cierra por dentro", 0.01, -0.014, 0.021, TINTA_AZUL, 1.0),
          nota.rect(0.005, -0.029, 0.22, 0.002, "azul", capa=1)]
    return p


def _reloj():
    x, y, z = RELOJ
    cara = Plano((x, y + 0.036, z + 0.05), (0, 1, 0.25))
    return [caja((x, y, z + 0.045), (0.2, 0.07, 0.09), "caja_reg"),
            cara.rect(0, 0, 0.17, 0.065, "pantalla_off", capa=1),
            cara.texto("2:51", 0, 0, 0.056, ROJO_LED, 3.0),
            foco((x, y + 0.12, z + 0.08), (1.0, 0.1, 0.05), 2.5, 0.03)]


def _tus_manos():
    """Tus manos apoyadas en el mostrador, a los lados de la hoja (mangas del uniforme)."""
    p = []
    for s in (-1, 1):
        x = -0.1 + s * 0.27
        codo, muneca = (x + s * 0.06, 3.02, 1.16), (x, 2.66, 1.035)
        p += [tubo(codo, muneca, 0.045, "uniforme", brillo=0.02),
              cil(muneca, 0.047, 0.03, "blanco", (72, 0, 0)),
              bola((x, 2.58, 1.022), (0.09, 0.11, 0.032), "piel", brillo=0.03)]
        for k in range(4):                                                    # dedos
            dx = -0.033 + 0.022 * k
            largo = 0.075 - 0.012 * abs(k - 1.4)
            p.append(tubo((x + dx, 2.54, 1.018), (x + dx * 1.15, 2.54 - largo, 1.012), 0.0095, "piel", brillo=0.03))
        p.append(tubo((x - s * 0.04, 2.58, 1.018), (x - s * 0.085, 2.53, 1.012), 0.011, "piel", brillo=0.03))  # pulgar
    return p


# =============================================================================
# EL MONITOR de las cámaras: 4 cuadros con su rótulo. La CAM 3 mira al surtidor del fondo.
# =============================================================================
_inc = math.radians(22)
MON = Plano((1.3, 2.42, 0.75 + 0.2), (0, math.cos(_inc), math.sin(_inc)))
QW, QH = 0.2, 0.15                         # tamaño de cada cuadro
Q3 = (0.105, -0.08)                        # el cuadro de la CAM 3 (abajo a la derecha según se mira)


def _cuadro(m, cx, cy, n):
    return [m.rect(cx, cy, QW, QH, "cam_fondo", 1.0, 1),
            m.texto(f"CAM {n}", cx - 0.055, cy + 0.058, 0.017, (0.75, 1.0, 0.85), 1.6, 4),
            m.texto("02:5%d" % (1 + n % 2), cx + 0.066, cy - 0.062, 0.011, (0.6, 0.8, 0.7), 1.2, 4)]


def _monitor():
    m = MON
    p = [cubo(P(m.L(0, 0, -0.1)), (S * 0.5, S * 0.4, S * 0.2), "monitor", "ninguna", m.rot),
         m.rect(0, 0, 0.44, 0.34, "vacio", capa=0)]
    # CAM 1: el pasillo de la tienda
    cx, cy = -0.105, 0.08
    p += _cuadro(m, cx, cy, 1) + [m.rect(cx, cy - 0.045, QW, 0.06, "cam_medio", 1.0, 2),
                                  m.rect(cx - 0.055, cy, 0.035, 0.085, "cam_claro", 1.0, 3),
                                  m.rect(cx + 0.04, cy - 0.005, 0.05, 0.07, "cam_claro", 1.0, 3)]
    # CAM 2: la puerta de cristal
    cx, cy = 0.105, 0.08
    p += _cuadro(m, cx, cy, 2) + [m.rect(cx, cy - 0.05, QW, 0.05, "cam_medio", 1.0, 2),
                                  m.rect(cx - 0.025, cy - 0.005, 0.045, 0.1, "cam_osc", 1.0, 3),
                                  m.rect(cx + 0.025, cy - 0.005, 0.045, 0.1, "cam_osc", 1.0, 3),
                                  m.rect(cx, cy - 0.005, 0.004, 0.1, "cam_claro", 1.0, 4)]
    # CAM 4: la puerta del almacén
    cx, cy = -0.105, -0.08
    p += _cuadro(m, cx, cy, 4) + [m.rect(cx, cy - 0.05, QW, 0.05, "cam_medio", 1.0, 2),
                                  m.rect(cx + 0.01, cy - 0.005, 0.05, 0.1, "cam_osc", 1.0, 3),
                                  m.rect(cx + 0.045, cy - 0.005, 0.02, 0.1, "cam_claro", 1.0, 3)]
    # CAM 3: el surtidor del fondo bajo la marquesina (lo fijo) ...
    cx, cy = Q3
    p += _cuadro(m, cx, cy, 3) + [m.rect(cx, cy - 0.05, QW, 0.05, "cam_medio", 1.0, 2),
                                  m.rect(cx, cy + 0.04, QW, 0.012, "cam_claro", 1.0, 2),
                                  m.rect(cx + 0.035, cy - 0.01, 0.036, 0.07, "cam_claro", 1.0, 3),
                                  m.rect(cx + 0.035, cy + 0.012, 0.028, 0.016, "cam_osc", 1.0, 4)]
    p += [m.disco(-0.2, 0.158, 0.005, "led_rojo", 3.0, 3), m.texto("REC", -0.178, 0.158, 0.011, ROJO_LED, 2.0, 3)]
    # ... las rayas (dos dibujos que se alternan) ...
    for nombre in ("cam3_ruido_a", "cam3_ruido_b"):
        rayas, y = [], cy + QH / 2
        while y > cy - QH / 2 + 0.004:
            h = rnd.uniform(0.004, 0.014)
            h = min(h, y - (cy - QH / 2))
            rayas.append(m.rect(cx + rnd.uniform(-0.01, 0.01), y - h / 2, QW, h,
                                rnd.choice(("ruido_a", "ruido_b", "ruido_b", "cam_claro")), 1.3, 5))
            y -= h
        p += aparcar(agrupa(nombre, rayas, m.c))
    # ... y la silueta de pie junto al surtidor, mirando a la cámara
    fx = cx - 0.022
    fig = [m.rect(fx, cy - 0.022, 0.024, 0.066, "vacio", 0.0, 5), m.rect(fx, cy - 0.048, 0.018, 0.03, "vacio", 0.0, 5),
           m.disco(fx, cy + 0.02, 0.0105, "vacio", 0.0, 5), m.rect(fx, cy + 0.006, 0.034, 0.012, "vacio", 0.0, 5)]
    p += aparcar(agrupa("cam3_figura", fig, m.c))
    p.append(foco(m.L(0, 0.02, 0.25), (0.45, 1.0, 0.7), 5, 0.05))
    return p


# =============================================================================
# EL CLIENTE: un abrigo negro sin cara, parado delante del mostrador. Solo se le ve una mano pálida.
# =============================================================================
FIG = (-0.1, 1.58)
MANO0 = (0.2, 1.93, M_Z + 0.03)           # la mano pálida antes de adelantarse
MONEDA = (0.2, 2.2, M_Z + 0.004)          # donde deja la moneda, junto a la caja
AVANCE = MONEDA[1] - 2.0


def _figura():
    x, y = FIG
    N = "vacio"
    p = [caja((x, y, 0.75), (0.56, 0.3, 1.5), N), bola((x, y, 1.5), (0.68, 0.36, 0.3), N),
         bola((x, y + 0.04, 1.71), (0.3, 0.33, 0.34), N),                         # la capucha, caída
         tubo((x - 0.31, y, 1.45), (x - 0.33, y + 0.03, 0.8), 0.065, N),
         tubo((x + 0.31, y, 1.45), (0.24, 1.8, 1.16), 0.065, N),                    # el brazo hacia el mostrador
         tubo((0.24, 1.8, 1.16), (0.2, 1.99, 1.05), 0.058, N)]                      # la manga, en el borde
    return aparcar(agrupa("figura", p, (x, y, 0)))


def _mano_palida():
    x, y, z = MANO0
    p = [tubo((x + 0.02, y - 0.2, z + 0.1), (x, y - 0.03, z + 0.012), 0.05, "vacio"),          # la manga
         bola((x, y, z - 0.004), (0.085, 0.1, 0.03), "palida", brillo=0.06)]
    for k in range(4):                                                        # dedos largos y finos
        dx = -0.03 + 0.02 * k
        p.append(tubo((x + dx, y + 0.035, z - 0.008), (x + dx * 1.2, y + 0.115 - 0.01 * abs(k - 1.5), z - 0.018), 0.0075,
                      "palida", brillo=0.06))
    p.append(tubo((x + 0.04, y, z - 0.006), (x + 0.075, y + 0.05, z - 0.016), 0.009, "palida", brillo=0.06))
    moneda = [cil((MONEDA[0], 2.0, MONEDA[2]), 0.016, 0.004, "moneda", brillo=0.25)]
    return aparcar(agrupa("mano_palida", p, MANO0)) + aparcar(agrupa("moneda", moneda, (MONEDA[0], 2.0, MONEDA[2])))


# =============================================================================
# EL REFLEJO en el cristal de la puerta: la tienda vista al revés (mostrador, estantes del fondo y
# tú detrás, con la gorra del uniforme y la cabeza baja). El cliente NO está. Es un decorado
# detrás del cristal que se trae solo en esos planos.
# =============================================================================
R_YM, R_YT, R_YP = -1.15, -1.85, -2.7      # mostrador, tú y la pared del fondo, reflejados
R_X = 0.08
CUELLO = (R_X, R_YT, 1.5)
BAJA = 48                                  # grados que tiene la cabeza agachada


def _reflejo():
    p = [caja((0, R_YP, 1.4), (3.4, 0.05, 2.9), "refl_pared", brillo=0.1),
         caja((0, R_YP + 0.6, 2.86), (3.4, 2.4, 0.05), "refl_osc"),
         caja((0, -1.3, 0.004), (3.4, 2.9, 0.008), "refl_osc", brillo=0.02),
         caja((-1.72, -1.4, 1.4), (0.05, 2.7, 2.9), "refl_osc"), caja((1.72, -1.4, 1.4), (0.05, 2.7, 2.9), "refl_osc"),
         caja((0.5, R_YP + 0.9, 2.8), (1.2, 0.05, 0.03), "tubo_fluo", brillo=1.6)]             # el fluorescente
    for nivel in range(4):                                                   # la estantería de detrás
        z = 1.25 + nivel * 0.3
        p.append(caja((0.3, R_YP + 0.1, z), (2.4, 0.16, 0.02), "refl_osc"))
        p.append(caja((0.3, R_YP + 0.08, z + 0.08), (2.3, 0.1, 0.12), "refl_pared", brillo=0.2))
    p += [caja((0.2, R_YM - 0.35, 0.48), (2.45, 0.7, 0.96), "refl_mostrador", brillo=0.05),
          caja((0.2, R_YM - 0.35, 0.98), (2.5, 0.74, 0.04), "refl_pared", brillo=0.08),
          caja((-0.5, R_YM - 0.3, 1.07), (0.34, 0.36, 0.14), "refl_osc"),                       # la caja registradora
          caja((0.0, R_YM - 0.1, 1.05), (0.2, 0.07, 0.09), "refl_osc")]                         # el reloj, de espaldas
    # tú: torso, hombros y brazos hacia el mostrador
    p += [caja((R_X, R_YT, 1.2), (0.4, 0.22, 0.56), "refl_tu", brillo=0.03), bola((R_X, R_YT, 1.46), (0.5, 0.25, 0.16), "refl_tu", brillo=0.03),
          tubo((R_X, R_YT, 1.42), (R_X, R_YT, 1.52), 0.05, "refl_piel", brillo=0.05)]
    for s in (-1, 1):
        p += [tubo((R_X + s * 0.23, R_YT, 1.43), (R_X + s * 0.3, R_YT + 0.12, 1.16), 0.05, "refl_tu", brillo=0.03),
              tubo((R_X + s * 0.3, R_YT + 0.12, 1.16), (R_X + s * 0.27, R_YM - 0.52, 1.03), 0.045, "refl_tu", brillo=0.03)]
    p.append(foco((R_X, R_YM + 0.5, 2.2), (0.6, 0.75, 1.0), 18, 0.4))
    piezas = agrupa("reflejo", p, (0, R_YP, 0))
    # la cabeza va aparte: gira sobre el cuello. Se construye levantada (mirándote) y una acción
    # la agacha antes de que se vea. Cara en sombra; bajo la visera, dos puntos de luz.
    cx, cy, cz = R_X, R_YT, 1.64
    cab = [bola((cx, cy, cz), (0.23, 0.25, 0.27), "refl_piel", brillo=0.04),
           bola((cx, cy - 0.01, cz + 0.07), (0.25, 0.27, 0.17), "refl_tu", brillo=0.03),            # la gorra
           caja((cx, cy + 0.15, cz + 0.055), (0.2, 0.13, 0.018), "refl_tu", brillo=0.03),           # la visera
           caja((cx, cy + 0.118, cz + 0.02), (0.17, 0.02, 0.05), "refl_osc")]                       # la sombra de los ojos
    for s in (-1, 1):
        cab.append(bola((cx + s * 0.045, cy + 0.128, cz + 0.018), 0.017, "ojo_luz", brillo=2.2))
    return aparcar(piezas) + aparcar(agrupa("refl_cabeza", cab, CUELLO))


# =============================================================================
# FUERA: marquesina con 3 surtidores, patio, carretera, parada de autobús, pinos y niebla
# =============================================================================
SURT_X, SURT_Y = (-3.5, 0.0, 3.5), -5.0
X3 = SURT_X[2]                             # el surtidor del fondo
ROAD_Y, ROAD_W = -13.5, 7.0
LITROS = ("00.0", "00.6", "01.9", "03.4", "05.2", "07.8", "10.3", "13.6", "17.1", "21.5")
C_VENT = (X3 - 0.55, -1.95, 1.52)          # desde dónde «miras afuera» el surtidor del fondo
PARADA = (-9.4, -18.4)                     # el poste de la parada de autobús
C_AEREA = (-11.2, -25.2, 4.4)


def _pantalla_surtidor(x, lado, encendida=None):
    """El visor de un surtidor (lado = 1 mira a la tienda). Con `encendida`, las piezas de la
    pantalla encendida (grupo aparte) y los litros que van cambiando."""
    pl = Plano((x, SURT_Y + lado * 0.262, 1.62), (0, lado, 0))
    p = [pl.rect(0, 0, 0.74, 0.34, "pantalla_off", capa=1)]
    if not encendida:
        return p + [pl.texto("LITROS", -0.22, 0.11, 0.035, (0.05, 0.07, 0.06), 1.0)]
    on = [pl.rect(0, 0, 0.74, 0.34, "pantalla_on", 0.9, 2),
          pl.texto("LITROS", -0.2, 0.115, 0.04, VERDE_LED, 1.6, 3),
          pl.texto("SURTIDOR 3", 0.17, 0.115, 0.03, VERDE_LED, 1.2, 3),
          pl.rect(0, 0.08, 0.68, 0.006, "cam_claro", 1.5, 3)]
    if lado == 1:
        on.append(foco(pl.L(0, 0, 0.35), (0.3, 1.0, 0.5), 30, 0.1))
    p += aparcar(agrupa(f"p3_on{lado}", on, pl.c))
    if lado == 1:
        for k, s in enumerate(LITROS):
            p += aparcar(agrupa(f"p3_n{k}", [pl.texto(s, 0, -0.045, 0.17, VERDE_LED, 2.4, 3)], pl.c))
    return p


def _surtidor(x, n):
    y = SURT_Y
    p = [caja((x, y, 0.14 + 0.55), (0.78, 0.44, 1.1), "surtidor"),
         caja((x, y, 0.5), (0.8, 0.46, 0.14), "franja", brillo=0.04),
         caja((x, y, 1.24 + 0.36), (0.9, 0.5, 0.72), "surtidor_osc"),
         caja((x, y, 1.98), (0.94, 0.54, 0.05), "surtidor"),
         caja((x, y, 2.18), (0.34, 0.06, 0.3), "cartel_blanco", brillo=0.2)]
    for lado in (-1, 1):
        num = Plano((x, y + lado * 0.032, 2.18), (0, lado, 0))
        p.append(num.texto(str(n), 0, 0, 0.2, TINTA, 1.0))
        p += _pantalla_surtidor(x, lado, encendida=(n == 3))
        pl = Plano((x, y + lado * 0.232, 0.95), (0, lado, 0))
        p += [pl.rect(0, 0.1, 0.5, 0.012, "surtidor_osc", capa=1), pl.rect(0, -0.1, 0.5, 0.012, "surtidor_osc", capa=1)]
    # la manguera, colgada en su soporte
    for s in (-1, 1):
        xs = x + s * 0.4
        p += [caja((xs + s * 0.03, y, 1.12), (0.06, 0.16, 0.26), "surtidor_osc"),
              tubo((xs + s * 0.05, y - 0.05, 1.2), (xs + s * 0.16, y - 0.08, 0.62), 0.016, "vacio"),
              tubo((xs + s * 0.16, y - 0.08, 0.62), (xs + s * 0.13, y + 0.06, 0.4), 0.016, "vacio"),
              tubo((xs + s * 0.13, y + 0.06, 0.4), (xs + s * 0.07, y + 0.05, 1.02), 0.016, "vacio"),
              tubo((xs + s * 0.07, y + 0.05, 1.02), (xs + s * 0.11, y + 0.05, 1.2), 0.022, "aluminio"),
              tubo((xs + s * 0.11, y + 0.05, 1.2), (xs + s * 0.2, y + 0.05, 1.14), 0.014, "aluminio")]
    return p


def _marco_ventana():
    """El marco de la ventana de la tienda por el que «miras afuera» (delante de la cámara C_VENT)."""
    x, y, z = C_VENT
    yb = y - 0.62
    p = [caja((x - 0.27, yb, z + 0.1), (0.06, 0.06, 1.6), "aluminio"), caja((x + 0.27, yb, z + 0.1), (0.06, 0.06, 1.6), "aluminio"),
         caja((x, yb, z - 0.36), (0.7, 0.07, 0.05), "aluminio"), caja((x, yb, z - 0.62), (0.9, 0.12, 0.5), "zocalo"),
         tubo((x - 0.2, yb, z + 0.45), (x - 0.08, yb, z + 0.24), 0.004, "blanco", brillo=0.2)]
    return aparcar(agrupa("marco_falso", p, C_VENT))


def _coche():
    """El único coche: el del encargado, ya en la carretera. Solo se le ven las luces traseras."""
    x, y = -9.0, ROAD_Y + 1.6
    p = [mod("car-kit/sedan", (x, y, 0.02), largo=4.3, rumbo=-90)]
    for s in (-1, 1):
        p.append(caja((x - 2.16, y + s * 0.6, 0.72), (0.05, 0.34, 0.12), "trasera", brillo=9.0))
        p.append(foco((x + 2.3, y + s * 0.55, 0.6), (1.0, 0.95, 0.8), 150, 0.1))
    p.append(foco((x - 2.5, y, 0.7), (1.0, 0.06, 0.03), 260, 0.15))
    return agrupa("coche", p, (x, y, 0))


def _parada():
    """Parada de autobús al otro lado de la carretera: marquesina, banco y el cartel."""
    x, y = PARADA
    p = [caja((x + 2.2, y - 0.6, 2.35), (2.6, 1.3, 0.08), "surtidor_osc"), caja((x + 2.2, y - 1.2, 1.2), (2.6, 0.05, 2.3), "nevera"),
         caja((x + 2.2, y - 0.8, 0.45), (1.8, 0.4, 0.06), "estante")]
    for dx in (1.0, 3.4):
        p.append(cil((x + dx, y - 0.05, 1.17), 0.04, 2.35, "aluminio"))
    p.append(cil((x, y, 1.6), 0.045, 3.2, "aluminio"))
    d = _un((C_AEREA[0] - x, C_AEREA[1] - y, 0))
    car = Plano((x + d[0] * 0.06, y + d[1] * 0.06, 2.75), d)
    p += [cubo(P(car.L(0, 0, -0.025)), (S * 1.5, S * 0.9, S * 0.04), "cartel_bus", "ninguna", car.rot, brillo=0.5),
          car.rect(0, 0.3, 1.4, 0.2, "cartel_blanco", 0.6, 1), car.texto("PARADA DE BUS", 0, 0.3, 0.13, TINTA, 1.0),
          car.texto("PRIMER BUS", 0, 0.03, 0.2, BLANCO_T, 1.6), car.texto("6:00", 0, -0.24, 0.3, (1.0, 0.8, 0.08), 1.8)]
    p.append(foco((x + d[0] * 1.2, y + d[1] * 1.2, 3.3), (0.7, 0.85, 1.0), 60, 0.2))
    return p


def _exterior():
    p = [cubo((0, 0, -0.3), (2000, 2000, 0.5), "tierra_n", "ninguna"),
         caja((1.5, -5.0, 0.0), (26, 10.0, 0.04), "patio"),
         caja((0, ROAD_Y, 0.0), (700, ROAD_W, 0.03), "carretera")]
    for k in range(-30, 45):                                                 # línea discontinua y arcenes
        p.append(caja((k * 6.0, ROAD_Y, 0.02), (2.4, 0.14, 0.012), "linea", brillo=0.05))
    for s in (-1, 1):
        p.append(caja((0, ROAD_Y + s * (ROAD_W / 2 - 0.2), 0.02), (700, 0.12, 0.012), "linea", brillo=0.03))
    # la tienda por fuera: cubierta, rótulo genérico y un aplique
    p += [caja((0, TD / 2, TH + 0.3), (6.7, TD + 0.7, 0.36), "marquesina"),
          caja((0, -0.2, TH + 0.3), (6.72, 0.06, 0.38), "franja", brillo=0.12)]
    rot = Plano((0, -0.24, TH + 0.3), (0, -1, 0))
    p += [rot.texto("TIENDA 24 H", 0, 0, 0.3, (1.0, 0.92, 0.75), 1.8)]
    # marquesina de los surtidores: losa, franja, pilares y focos
    p += [caja((0, SURT_Y, 4.45), (12.6, 5.6, 0.4), "marquesina")]
    for s in (-1, 1):
        p.append(caja((0, SURT_Y + s * 2.81, 4.45), (12.64, 0.04, 0.42), "franja", brillo=0.12))
        p.append(caja((s * 6.31, SURT_Y, 4.45), (0.04, 5.6, 0.42), "franja", brillo=0.12))
        p.append(caja((s * 5.4, SURT_Y, 2.13), (0.34, 0.34, 4.25), "surtidor"))
    p.append(caja((0, SURT_Y, 0.07), (10.6, 1.3, 0.14), "bordillo"))
    focos = []
    for k, x in enumerate(SURT_X):
        p.append(caja((x, SURT_Y, 4.23), (1.5, 0.7, 0.04), "aluminio"))
        focos += [caja((x, SURT_Y, 4.2), (1.3, 0.5, 0.03), "luz_fria", brillo=4.0),
                  foco((x, SURT_Y, 3.9), (0.75, 0.87, 1.0), 900, 0.4)]
        p += _surtidor(x, k + 1)
    p += agrupa("focos_marq", focos, (0, SURT_Y, 4.2))
    # tótem de precios genérico, a la entrada
    p += [caja((8.6, -8.6, 2.4), (0.3, 0.3, 4.8), "surtidor_osc"), caja((8.6, -8.6, 4.2), (1.7, 0.34, 1.9), "surtidor_osc")]
    tot = Plano((8.6, -8.6 - 0.18, 4.2), (-0.35, -1, 0))
    tot = Plano((8.6 + tot.n[0] * 0.2, -8.6 + tot.n[1] * 0.2, 4.2), tot.n)
    p += [tot.rect(0, 0, 1.5, 1.7, "pantalla_off", capa=0), tot.texto("24 H", 0, 0.55, 0.36, (1.0, 0.92, 0.75), 1.6),
          tot.texto("GASOLINA", -0.3, 0.05, 0.13, BLANCO_T, 1.0), tot.texto("1.62", 0.42, 0.05, 0.2, ROJO_LED, 2.0),
          tot.texto("DIÉSEL", -0.38, -0.4, 0.13, BLANCO_T, 1.0), tot.texto("1.54", 0.42, -0.4, 0.2, ROJO_LED, 2.0)]
    # cartel de carretera, en primer término de la escena 1
    cart = Plano((-21.5, -8.9, 2.3), (-1, -0.12, 0))
    p += [cil((-21.5, -8.9, 1.15), 0.05, 2.3, "aluminio"),
          cubo(P(cart.L(0, 0, -0.03)), (S * 1.9, S * 1.0, S * 0.05), "cartel_bus", "ninguna", cart.rot, brillo=0.35),
          cart.texto("PRÓXIMA GASOLINERA", 0, 0.22, 0.13, BLANCO_T, 1.3), cart.texto("94 km", 0, -0.14, 0.3, BLANCO_T, 1.5)]
    # postes de luz a lo largo de la carretera y pinos en la niebla
    for k in range(-4, 9):
        p.append(mod(CR + "electricity-pole-single", (k * 22.0 + 6, ROAD_Y - ROAD_W / 2 - 2.2, 0), alto=7.5, rumbo=90))
    pinos = [NK + "tree-pinetalla", NK + "tree-pinetallb", NK + "tree-pinetallc", NK + "tree-pinetalld",
             NK + "tree-pinerounda", NK + "tree-pineroundc"]
    n = 0
    while n < 150:
        x = rnd.uniform(-80, 150)
        y = rnd.choice((rnd.uniform(ROAD_Y - 32, ROAD_Y - 9), rnd.uniform(8, 34)))
        if math.hypot(x - C_AEREA[0], y - C_AEREA[1]) < 9 or (abs(x + 6) < 14 and -34 < y < -17):
            continue
        p.append(mod(rnd.choice(pinos), (x, y, 0), alto=rnd.uniform(6.5, 12), rumbo=rnd.uniform(0, 360)))
        n += 1
    p += _parada() + _coche() + _marco_ventana()
    return p


ESCENARIO = (_tienda() + _hoja() + _reloj() + _tus_manos() + _monitor() + _figura() + _mano_palida()
             + _reflejo() + _exterior())


# =============================================================================
# SONIDOS propios de esta historia (sintetizados). Se registran en sonido.py al cargar la
# estructura desde pipeline.py; dentro de Blender no hace falta (allí no se genera audio).
# Si pones grabaciones reales en sonidos/<tipo>/, se usan esas.
# =============================================================================
FREC = 44100


def _filtra(muestras, a):
    out, y = [], 0.0
    for v in muestras:
        y += a * (v - y)
        out.append(y)
    return out


def _norma(muestras, pico=1.0):
    m = max((abs(v) for v in muestras), default=0.0) or 1.0
    return [v * pico / m for v in muestras]


def _s_zumbido(r):
    """Un fluorescente viejo: zumbido eléctrico que titubea (2,4 s)."""
    n = int(2.4 * FREC)
    out, am = [], 1.0
    for i in range(n):
        t = i / FREC
        if i % 2205 == 0:
            am = r.choice((1.0, 1.0, 0.9, 0.55, 1.0))
        s = math.sin(2 * math.pi * 100 * t)
        v = 0.6 * (1 if s > 0 else -1) + 0.4 * math.sin(2 * math.pi * 200 * t) + 0.25 * math.sin(2 * math.pi * 300 * t)
        out.append(v * am * min(1, t / 0.3) * min(1, (2.4 - t) / 0.5))
    return _norma(_filtra(out, 0.2))


def _s_chispa(r):
    """El fluorescente chisporrotea: tres chasquidos eléctricos secos."""
    n = int(0.5 * FREC)
    out = [0.0] * n
    for t0 in (0.0, 0.11, 0.27):
        i0 = int(t0 * FREC)
        for i in range(int(0.07 * FREC)):
            t = i / FREC
            out[i0 + i] += (r.uniform(-1, 1) + 0.6 * math.sin(2 * math.pi * 100 * t)) * math.exp(-t * 70)
    return _norma(out)


def _s_motor_lejos(r):
    """Un coche que arranca y se aleja: el motor baja de volumen y de tono (4 s)."""
    n = int(4.0 * FREC)
    out, fase = [], 0.0
    for i in range(n):
        t = i / FREC
        f = 70 + 35 * min(1.0, t / 1.2) - 12 * (t / 4.0)
        fase += 2 * math.pi * f / FREC
        v = 0.6 * math.sin(fase) + 0.3 * math.sin(2 * fase + 0.4 * math.sin(2 * math.pi * 6 * t)) + 0.12 * r.uniform(-1, 1)
        out.append(v * min(1, t / 0.3) * (1 - t / 4.0) ** 1.6)
    return _norma(_filtra(out, 0.1))


def _s_viento(r):
    """Viento flojo en campo abierto: un soplo que sube y baja (3,5 s)."""
    n = int(3.5 * FREC)
    out = [r.uniform(-1, 1) * (0.35 + 0.65 * math.sin(math.pi * i / n) ** 2) * (0.8 + 0.2 * math.sin(2 * math.pi * 0.7 * i / FREC))
           for i in range(n)]
    return _norma(_filtra(_filtra(out, 0.04), 0.08))


def _s_campanita(r):
    """La campanita de la puerta: dos toques agudos que se quedan sonando."""
    n = int(1.6 * FREC)
    out = [0.0] * n
    for t0, g in ((0.0, 1.0), (0.17, 0.7), (0.36, 0.4)):
        i0 = int(t0 * FREC)
        for i in range(n - i0):
            t = i / FREC
            out[i0 + i] += g * (math.sin(2 * math.pi * 2350 * t) + 0.6 * math.sin(2 * math.pi * 3520 * t)
                                + 0.35 * math.sin(2 * math.pi * 5270 * t)) * math.exp(-t * 4.5) * min(1.0, t * 900)
    return _norma(out)


def _s_pisada(r):
    """Un paso lento sobre las baldosas."""
    n = int(0.3 * FREC)
    out, fase = [], 0.0
    for i in range(n):
        t = i / FREC
        fase += 2 * math.pi * (70 + 60 * math.exp(-t * 45)) / FREC
        out.append(math.sin(fase) * math.exp(-t * 26) + 0.8 * r.uniform(-1, 1) * math.exp(-t * 60))
    return _norma(_filtra(out, 0.18))


def _s_respiracion(r):
    """Alguien respira despacio, muy cerca: una inspiración y una espiración más larga y grave."""
    n = int(3.2 * FREC)
    out = []
    for i in range(n):
        t = i / FREC
        if t < 1.1:
            env = 0.55 * math.sin(math.pi * t / 1.1) ** 2
        elif 1.3 < t < 3.0:
            env = math.sin(math.pi * (t - 1.3) / 1.7) ** 1.5
        else:
            env = 0.0
        out.append(r.uniform(-1, 1) * env)
    return _norma(_filtra(_filtra(out, 0.09), 0.3))


def _s_clic(r):
    """El relé del surtidor al encenderse: un clac seco."""
    n = int(0.12 * FREC)
    return _norma([(r.uniform(-1, 1) + math.sin(2 * math.pi * 1300 * i / FREC)) * math.exp(-i / FREC * 90) for i in range(n)])


def _s_pitido(r):
    """El surtidor cuenta: un pitido corto y agudo."""
    n = int(0.09 * FREC)
    return _norma([math.sin(2 * math.pi * 1760 * i / FREC) * min(1, i / 150) * min(1, (n - i) / 500) for i in range(n)])


def _s_moneda(r):
    """Una moneda que se deja sobre el mostrador: tintineo corto."""
    n = int(0.5 * FREC)
    out = [0.0] * n
    for t0, g in ((0.0, 1.0), (0.07, 0.5), (0.12, 0.3)):
        i0 = int(t0 * FREC)
        for i in range(n - i0):
            t = i / FREC
            out[i0 + i] += g * (math.sin(2 * math.pi * 4200 * t) + 0.7 * math.sin(2 * math.pi * 6100 * t)) * math.exp(-t * 22)
    return _norma(out)


# tipo: (generador, volumen, largo máximo de una grabación real, tipo y ganancia para Real SFX)
SONIDOS_PROPIOS = {
    "zumbido": (_s_zumbido, 0.13, 3.0, ("ambience", 0.5)),
    "chispa": (_s_chispa, 0.3, 0.8, ("glitch", 0.7)),
    "motor_lejos": (_s_motor_lejos, 0.3, 4.5, ("ambience", 0.7)),
    "viento": (_s_viento, 0.3, 4.0, ("ambience", 0.6)),
    "campanita": (_s_campanita, 0.5, 2.0, ("success", 1.0)),
    "pisada": (_s_pisada, 0.55, 0.8, ("thump", 0.7)),
    "respiracion": (_s_respiracion, 0.5, 4.0, ("ambience", 0.8)),
    "clic": (_s_clic, 0.4, 0.4, ("ui", 0.8)),
    "pitido": (_s_pitido, 0.2, 0.4, ("ui", 0.6)),
    "moneda": (_s_moneda, 0.4, 0.8, ("ui", 0.9)),
}


def _registrar_sonidos():
    son = sys.modules.get("sonido")
    if son is None or not hasattr(son, "GENERADORES"):
        return                                   # dentro de Blender: no se genera audio
    for tipo, (gen, vol, largo, _) in SONIDOS_PROPIOS.items():
        son.GENERADORES.setdefault(tipo, gen)
        son.VOLUMEN.setdefault(tipo, vol)
        son.REAL_GANANCIA.setdefault(tipo, 0.6)
        son.LARGO_MAX.setdefault(tipo, largo)
    real = getattr(sys.modules.get("__main__"), "TIPOS_REAL_SFX", None)
    if isinstance(real, dict):                   # la lista de cues para Real SFX (cues_es.json)
        for tipo, (_, _, _, cue) in SONIDOS_PROPIOS.items():
            real.setdefault(tipo, cue)


_registrar_sonidos()


# =============================================================================
# Dos ajustes que el sistema no trae (se hacen desde aquí, sin tocar creador/guion.py):
#   "opciones_cola": cuánto siguen en pantalla las tarjetas al acabar la escena (0 = se van en el corte).
#   "tomas": cortes de cámara dentro de una escena. Cada toma: {"tras": "palabra." (el corte cae
#            justo después de esa palabra de la voz), "t": fracción de reserva, "camara", "camara_fin"}.
#            En esas escenas los tiempos pueden darse como F(toma, fracción dentro de la toma).
# =============================================================================
def _crudo(it):
    return (it[3] if len(it) > 3 else it[0]).strip()


def _resolver(esc, seg):
    """Copia de la escena con los F(toma, x) pasados a fracciones de la escena, y los cortes."""
    D = max(0.01, seg["duracion"])
    cortes = []
    for tm in esc.get("tomas", []):
        f = tm.get("t", 0.5)
        for it in seg.get("palabras", []):
            if _crudo(it) == tm.get("tras"):
                f = min(0.95, (it[2] + 0.08) / D)
                break
        cortes.append(f)
    bordes = [0.0] + cortes + [1.0]

    def R(t):
        if isinstance(t, F):
            return bordes[t.toma] + t.x * (bordes[t.toma + 1] - bordes[t.toma])
        return t

    def largo(t):
        return t.x * (bordes[t.toma + 1] - bordes[t.toma]) if isinstance(t, F) else t

    e = dict(esc)
    e["acciones"] = [dict(a, t=R(a.get("t", 0.0)), **({"durf": largo(a["durf"])} if "durf" in a else {}))
                     for a in esc.get("acciones", [])]
    e["sonidos"] = [dict(s, t=R(s["t"])) for s in esc.get("sonidos", [])]
    e["avisos"] = [dict(a, t=tuple(R(x) for x in a.get("t", (0.3, 0.95)))) for a in esc.get("avisos", [])]
    return e, cortes


def _ajustar_plan():
    g = sys.modules.get("guion")
    if g is None or getattr(g.planificar, "_turno_noche", False):
        return
    original = g.planificar

    def planificar(est, lt, idioma):
        if not any("tomas" in e or "opciones_cola" in e for e in est.ESCENAS):
            return original(est, lt, idioma)
        resueltas = [_resolver(e, s) for e, s in zip(est.ESCENAS, lt["escenas"])]
        est2 = types.SimpleNamespace(**{k: getattr(est, k) for k in dir(est) if k.isupper()})
        est2.ESCENAS = [e for e, _ in resueltas]
        plan = original(est2, lt, idioma)
        con = [e for e in est.ESCENAS if e.get("opciones")]
        for esc, op in zip(con, plan.get("opciones", [])):
            if "opciones_cola" in esc:
                op["t1"] += esc["opciones_cola"] - 0.6
        claves = plan["camara"]
        for (esc, cortes), seg in zip(resueltas, lt["escenas"]):
            if not cortes:
                continue
            T, D = seg["inicio"], seg["duracion"]
            fin = T + D - 0.05
            mias = [k for k in claves if T - 1e-4 <= k["t"] <= fin + 1e-4]
            mias[-1]["t"] = T + D * cortes[0] - 0.05
            for j, tm in enumerate(esc["tomas"]):
                t0 = T + D * cortes[j]
                t1 = T + D * cortes[j + 1] - 0.05 if j + 1 < len(cortes) else fin
                claves.append({"t": t0, "pose": dict(tm["camara"]), "tramo": "lineal"})
                claves.append({"t": t1, "pose": dict(tm.get("camara_fin", tm["camara"])), "tramo": "lineal"})
                plan["sonidos"].append({"tipo": "paso", "t": t0})
        claves.sort(key=lambda k: k["t"])
        plan["sonidos"].sort(key=lambda s: s["t"])
        return plan

    planificar._turno_noche = True
    g.planificar = planificar


_ajustar_plan()


# =============================================================================
# TARJETAS A/B: recuadro de esquinas redondeadas, la letra en un círculo de color (A, brasa;
# B, verde frío) y el texto limpio. Igual que en «Autostop» y «Puerta por puerta».
# =============================================================================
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
        for op in opciones:
            n = len(op["items"])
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
                        texto(letra, 72 * px, LETRA_TARJETA, cam, (x_letra, y - 2 * px, -1.0)),
                        texto(resto, (58 if len(resto) <= 20 else 52) * px, TEXTO_TARJETA, cam,
                              (64 * px, y - 2 * px, -1.0), ancho=690 * px)]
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


# =============================================================================
# CÁMARAS (en metros reales) y pequeños movimientos
# =============================================================================
def en_hoja(v, du=0.0):
    return HOJA.L(du, v)


# 0 / 3 / 5: la hoja, desde tus ojos algo inclinado hacia delante
C_HOJA = (-0.1, 2.68, 1.4)
# 3b: por la ventana, el surtidor del fondo
M_SURT = (X3, SURT_Y + 0.26, 1.78)
# 4: el monitor
C_MON, M_MON = (1.22, 3.3, 1.42), MON.L(0, 0.06)
# 5b / 7c: la puerta del almacén desde detrás del mostrador
C_ALM, M_ALM = (1.45, 3.0, 1.52), (2.72, 1.55, 1.5)
# 6a: la campanita, desde abajo
C_CAMP = (0.42, 1.0, 1.72)
M_CAMP = (CAMPANA[0], CAMPANA[1], CAMPANA[2] + 0.12)
# 6b / 7a: tus manos (miras hacia abajo)
M_MANOS = (-0.1, 2.42, 1.0)
# 6b / 6c / final: el cristal de la puerta, con tu reflejo
C_CRISTAL, M_CRISTAL = (0.3, 1.25, 1.5), (R_X, R_YT, 1.78)
# 7b: la moneda junto a la caja
C_MONEDA, M_MONEDA = (0.02, 2.82, 1.44), (MONEDA[0], MONEDA[1] - 0.02, 1.2)


def _balancea(id, t, grados, paso=0.075, eje=1):
    """Lo que cuelga se queda oscilando tras la sacudida (los giros suman cero)."""
    out = []
    for k, f in enumerate((0.6, -1.1, 0.95, -0.8, 0.6, -0.4, 0.15)):
        giro = [0, 0, 0]
        giro[eje] = grados * f
        out.append({"id": id, "t": t + paso * k, "durf": paso, "girar": tuple(giro), "suave": "suave"})
    return out


def _litros(t0, t1):
    """Los litros del surtidor del fondo van cambiando entre t0 y t1 (fracciones de la toma 1)."""
    out = traer("p3_n0", t=F(1, t0))
    n = len(LITROS)
    for k in range(1, n):
        t = F(1, t0 + (t1 - t0) * k / (n - 1))
        out += llevar(f"p3_n{k - 1}", t=t) + traer(f"p3_n{k}", t=t)
    return out


def _rayas(t0, t1, paso=0.035):
    """La CAM 3 se llena de rayas entre t0 y t1 (dos dibujos que se alternan)."""
    out, t, k = [], t0, 0
    while t < t1:
        a, b = ("cam3_ruido_a", "cam3_ruido_b") if k % 2 == 0 else ("cam3_ruido_b", "cam3_ruido_a")
        out += traer(a, t=t) + (llevar(b, t=t) if k else [])
        t += paso
        k += 1
    ultimo = "cam3_ruido_a" if (k - 1) % 2 == 0 else "cam3_ruido_b"
    return out + llevar(ultimo, t=t1)


OPC_A = {"es": "A) Lo atiendes sin mirar", "en": "A) Serve him without looking"}
OPC_B = {"es": "B) Corres al almacén", "en": "B) Run to the storeroom"}

_h0 = viaje(C_HOJA, en_hoja(V_R3 + 0.1), (-0.1, 2.63, 1.36), en_hoja(V_R3 + 0.095))
_h5 = viaje(C_HOJA, en_hoja(V_R5 + 0.1), (-0.1, 2.64, 1.37), en_hoja(V_R5 + 0.095))
_h7 = viaje((-0.1, 2.76, 1.38), en_hoja(V_R7 + 0.1), (-0.1, 2.8, 1.36), en_hoja(V_MANO + 0.105))
_ext = viaje((-27.0, -9.4, 1.5), (0.0, -5.2, 3.6), (-23.5, -9.4, 1.5), (0.0, -5.4, 3.4))
_aer = viaje(C_AEREA, (-3.5, -6.0, 4.3), (C_AEREA[0] + 0.3, C_AEREA[1], C_AEREA[2] + 0.5), (-3.5, -6.0, 4.5))
_int = viaje((0.75, 3.95, 1.58), (-0.5, 0.0, 1.75), (0.65, 3.8, 1.58), (-0.5, 0.0, 1.72))
_vent = viaje(C_VENT, M_SURT, (C_VENT[0] + 0.03, C_VENT[1] - 0.12, C_VENT[2]), M_SURT)
_mon = viaje(C_MON, M_MON, (1.27, 3.12, 1.3), MON.L(Q3[0] * 0.55, Q3[1] * 0.4 + 0.07))
_alm5 = viaje(C_ALM, M_ALM, (C_ALM[0] + 0.1, C_ALM[1] - 0.12, C_ALM[2]), M_ALM)
_camp = viaje(C_CAMP, M_CAMP, (C_CAMP[0] - 0.05, C_CAMP[1] - 0.08, C_CAMP[2]), M_CAMP)
_manos = viaje(OJO, M_MANOS, (OJO[0], OJO[1] - 0.04, OJO[2] - 0.02), M_MANOS)
_cris = viaje(C_CRISTAL, M_CRISTAL, (0.27, 1.1, 1.5), M_CRISTAL)
_cris2 = viaje((0.27, 1.1, 1.5), M_CRISTAL, (0.18, 0.5, 1.52), (R_X, R_YT, 1.8))
_manos7 = viaje((OJO[0], OJO[1] - 0.04, OJO[2] - 0.02), M_MANOS, (OJO[0], OJO[1] - 0.1, OJO[2] - 0.05), M_MANOS)
_mon7 = viaje(C_MONEDA, M_MONEDA, (0.04, 2.78, 1.42), M_MONEDA)
_alm7 = viaje((C_ALM[0] - 0.25, C_ALM[1] + 0.1, C_ALM[2]), M_ALM, (C_ALM[0] - 0.05, C_ALM[1] - 0.05, C_ALM[2]), M_ALM)
_fin = viaje((0.18, 0.62, 1.52), (R_X, R_YT, 1.8), (0.15, 0.45, 1.52), (R_X, R_YT, 1.8))

ESCENAS = [
    # 0 ─ Gancho: la hoja de reglas bajo el fluorescente, la regla 3 subrayada y el reloj rojo ─
    {
        "es": "Son las 2:51 y en la hoja de reglas pone: si entra alguien sin reflejo en el cristal, no lo mires.",
        "en": "It's 2:51 and the rule sheet says: if someone walks in with no reflection in the glass, don't look at them.",
        "tono": "tenso",
        "camara": _h0[0],
        "camara_fin": _h0[1],
        "acciones": _parpadeo("fluo_b", 0.34, 0.39, 0.8),
        "avisos": [{"es": "REGLA 3", "en": "RULE 3", "t": (0.5, 0.97), "sonido": "golpe"}],
        "sonidos": _sonidos("zumbido", 0.0, 0.5) + _sonidos("latido", 0.25, 0.7) + _sonidos("chispa", 0.34),
    },
    # 1 ─ Fuera: la gasolinera en la niebla y el coche del encargado, que se va ───────────────
    {
        "es": "Es tu primera noche en una gasolinera en medio de la carretera, y el encargado se acaba de ir en el único coche que había.",
        "en": "It's your first night at a gas station in the middle of nowhere, and the manager just left in the only car there was.",
        "tono": "neutro",
        "camara": _ext[0],
        "corte": True,
        "camara_fin": _ext[1],
        "acciones": [{"id": "coche", "t": 0.0, "durf": 0.45, "mover": mv(16, 0, 0), "suave": "lineal"},
                     {"id": "coche", "t": 0.45, "durf": 0.47, "mover": mv(46, 0, 0), "suave": "lineal"}]
                    + llevar("coche", t=0.93),
        "sonidos": _sonidos("motor_lejos", 0.02, 0.45) + _sonidos("viento", 0.0, 0.5),
    },
    # 2 ─ Nada en kilómetros: la parada (primer bus, 6:00) y, dentro, tú solo tras el mostrador ─
    {
        "es": "No hay nada en kilómetros y el primer autobús pasa a las seis, así que estás solo hasta que amanezca.",
        "en": "There's nothing for miles and the first bus comes at six, so you're alone until dawn.",
        "tono": "intriga",
        "camara": _aer[0],
        "corte": True,
        "camara_fin": _aer[1],
        "tomas": [{"tras": "seis,", "t": 0.55, "camara": _int[0], "camara_fin": _int[1]}],
        "acciones": _parpadeo("fluo_a", F(1, 0.2), F(1, 0.27), F(1, 0.62), F(1, 0.7), apagada=0.05),
        "sonidos": _sonidos("viento", 0.0) + _sonidos("zumbido", F(1, 0.0)) + _sonidos("chispa", F(1, 0.2), F(1, 0.62))
                   + _sonidos("goteo", F(1, 0.4), F(1, 0.85)),
    },
    # 3 ─ Regla 5 en la hoja; miras afuera y el surtidor del fondo cuenta litros sin coche ─────
    {
        "es": "Regla cinco: si el surtidor del fondo se enciende solo, no salgas. Miras afuera y el surtidor está contando litros, pero no hay ningún coche.",
        "en": "Rule five: if the far pump turns on by itself, don't go outside. You look out and the pump is counting liters, but there's no car.",
        "tono": "tenso",
        "camara": _h5[0],
        "corte": True,
        "camara_fin": _h5[1],
        "tomas": [{"tras": "salgas.", "t": 0.47, "camara": _vent[0], "camara_fin": _vent[1]}],
        "acciones": traer("marco_falso", t=F(1, 0.0)) + traer("p3_on1", "p3_on-1", t=F(1, 0.1)) + _litros(0.1, 0.97)
                    + _parpadeo("focos_marq", F(1, 0.07), apagada=0.03),
        "avisos": [{"es": "NO SALGAS", "en": "DON'T GO OUT", "t": (F(1, 0.3), F(1, 0.97)), "sonido": "latido"}],
        "sonidos": _sonidos("latido", 0.2, F(1, 0.3), F(1, 0.55), F(1, 0.8)) + _sonidos("clic", F(1, 0.09))
                   + _sonidos("pitido", *[F(1, 0.1 + 0.87 * k / 9) for k in range(1, 10)]),
    },
    # 4 ─ El monitor: la CAM 3 se llena de rayas y, cuando vuelve, hay alguien junto al surtidor ─
    {
        "es": "En la pantalla de las cámaras, la tres se llena de rayas y, cuando vuelve, hay alguien de pie junto al surtidor, mirando hacia ti.",
        "en": "On the security monitor, camera three fills with static and, when it comes back, someone is standing by the pump, facing you.",
        "tono": "miedo",
        "camara": _mon[0],
        "corte": True,
        "camara_fin": _mon[1],
        "acciones": llevar("marco_falso") + _rayas(0.26, 0.5) + traer("cam3_figura", t=0.5),
        "avisos": [{"es": "CAM 3", "en": "CAM 3", "t": (0.56, 0.97), "sonido": "golpe"}],
        "sonidos": _sonidos("estatica", 0.26) + _sonidos("latido", 0.6, 0.85),
    },
    # 5 ─ Regla 7 y la nota a mano; al fondo, la puerta del almacén entreabierta ───────────────
    {
        "es": "Regla siete: nunca dejes a un cliente sin atender. Y abajo, escrito a mano: el almacén solo se cierra por dentro.",
        "en": "Rule seven: never leave a customer unattended. And below, handwritten: the storeroom only locks from the inside.",
        "tono": "susurro",
        "camara": _h7[0],
        "corte": True,
        "camara_fin": _h7[1],
        "tomas": [{"tras": "almacén", "t": 0.72, "camara": _alm5[0], "camara_fin": _alm5[1]}],
        "acciones": _parpadeo("fluo_b", 0.3, 0.36, apagada=0.03) + _parpadeo("fluo_a", F(1, 0.3), F(1, 0.45), apagada=0.06),
        "sonidos": _sonidos("susurro", 0.45) + _sonidos("chispa", 0.3, F(1, 0.3)) + _sonidos("latido", F(1, 0.2)),
    },
    # 6a ─ Suena la campanita de la puerta ─────────────────────────────────────────────────────
    {
        "es": "Suena la campanita de la puerta.",
        "en": "The little bell on the door rings.",
        "tono": "urgente",
        "camara": _camp[0],
        "corte": True,
        "camara_fin": _camp[1],
        "acciones": _balancea("campana", 0.06, 26)
                    + [{"id": "hoja_der", "t": 0.03, "durf": 0.3, "girar": (0, 0, -32), "suave": "suave"},
                       {"id": "hoja_der", "t": 0.5, "durf": 0.45, "girar": (0, 0, 32), "suave": "suave"}]
                    + _parpadeo("fluo_a", 0.1, 0.2, apagada=0.05)
                    # (aparcados) el cliente se coloca en la puerta y tu reflejo agacha la cabeza
                    + [{"id": "figura", "t": 0.5, "dur": 0.04, "mover": mv(0, -1.1, 0), "suave": "lineal"},
                       {"id": "refl_cabeza", "t": 0.5, "dur": 0.04, "girar": (-BAJA, 0, 0), "suave": "lineal"}],
        "sonidos": _sonidos("campanita", 0.05) + _sonidos("golpe", 0.04) + _sonidos("latido", 0.6),
    },
    # 6b ─ Pasos, alguien respira muy cerca; en el cristal no hay nadie, solo tú ───────────────
    {
        "es": "Oyes pasos que se paran justo delante de ti y alguien respira muy cerca, pero en el cristal no hay nadie, solo tú.",
        "en": "You hear footsteps stop right in front of you and someone breathing very close, but in the glass there's no one, only you.",
        "tono": "susurro",
        "camara": _manos[0],
        "corte": True,
        "camara_fin": _manos[1],
        "tomas": [{"tras": "cerca,", "t": 0.6, "camara": _cris[0], "camara_fin": _cris[1]}],
        "acciones": traer("figura", t=0.0)
                    + [{"id": "figura", "t": F(0, 0.06), "durf": F(0, 0.5), "mover": mv(0, 1.1, 0), "suave": "lineal"}]
                    + traer("reflejo", "refl_cabeza", t=F(1, 0.0)) + llevar("figura", t=F(1, 0.0)),
        "avisos": [{"es": "SIN REFLEJO", "en": "NO REFLECTION", "t": (F(1, 0.3), F(1, 0.97)), "sonido": "golpe"}],
        "sonidos": _sonidos("pisada", F(0, 0.05), F(0, 0.2), F(0, 0.35), F(0, 0.5)) + _sonidos("respiracion", F(0, 0.62))
                   + _sonidos("latido", F(0, 0.3), F(0, 0.8), F(1, 0.3), F(1, 0.75)),
    },
    # 6c ─ Tu reflejo levanta la cabeza despacio ───────────────────────────────────────────────
    {
        "es": "Y tu reflejo, en vez de mirar al suelo como tú, está levantando la cabeza despacio.",
        "en": "And your reflection, instead of looking at the floor like you, is slowly raising its head.",
        "tono": "miedo",
        "camara": _cris2[0],
        "camara_fin": _cris2[1],
        "corte": True,
        "acciones": [{"id": "refl_cabeza", "t": 0.3, "durf": 0.62, "girar": (BAJA + 4, 0, 0), "suave": "suave"}]
                    + _parpadeo("fluo_a", 0.5, 0.58, apagada=0.04),
        "sonidos": _sonidos("latido", 0.12, 0.4, 0.65, 0.88) + _sonidos("susurro", 0.3) + _sonidos("chispa", 0.5),
    },
    # 7a ─ ¿Qué haces? Tus manos, quietas; el fluorescente parpadea ────────────────────────────
    {
        "es": "¿Qué haces?",
        "en": "What do you do?",
        "tono": "pregunta",
        "camara": _manos7[0],
        "corte": True,
        "camara_fin": _manos7[1],
        "acciones": llevar("reflejo", "refl_cabeza") + traer("figura")
                    + _parpadeo("fluo_b", 0.25, 0.4, 0.75, apagada=0.07),
        "sonidos": _sonidos("latido", 0.1, 0.55) + _sonidos("chispa", 0.25),
    },
    # 7b ─ Opción A: una mano pálida deja una moneda junto a la caja ───────────────────────────
    {
        "es": "¿Lo atiendes sin mirarlo, aunque notas su aliento frío en la cara?",
        "en": "Do you serve him without looking, even though you feel his cold breath on your face?",
        "tono": "pregunta",
        "camara": _mon7[0],
        "corte": True,
        "camara_fin": _mon7[1],
        "acciones": traer("mano_palida", "moneda")
                    + [{"id": i, "t": 0.08, "durf": 0.3, "mover": mv(0, AVANCE, 0), "suave": "suave"}
                       for i in ("mano_palida", "moneda")]
                    + [{"id": "mano_palida", "t": 0.5, "durf": 0.35, "mover": mv(0, -AVANCE - 0.02, 0), "suave": "suave"}],
        "opciones": {"es": [OPC_A["es"]], "en": [OPC_A["en"]]},
        "opciones_t": 0.03,
        "opciones_cola": 0.0,
        "sonidos": _sonidos("moneda", 0.4) + _sonidos("respiracion", 0.45) + _sonidos("latido", 0.2, 0.75),
    },
    # 7c ─ Opción B: la puerta del almacén, entreabierta, y dentro oscuridad ───────────────────
    {
        "es": "¿O corres al almacén, aunque tengas que pasar justo a su lado?",
        "en": "Or do you run to the storeroom, even though you have to pass right next to him?",
        "tono": "pregunta",
        "camara": _alm7[0],
        "corte": True,
        "camara_fin": _alm7[1],
        "acciones": _parpadeo("fluo_a", 0.3, 0.5, apagada=0.06)
                    + [{"id": "puerta_alm", "t": 0.35, "durf": 0.5, "girar": (0, 0, 7), "suave": "suave"}],
        "opciones": {"es": [OPC_B["es"]], "en": [OPC_B["en"]]},
        "opciones_t": 0.03,
        "opciones_cola": 0.0,
        "sonidos": _sonidos("cruje", 0.35) + _sonidos("latido", 0.25, 0.75),
    },
    # 7d ─ Final: las dos tarjetas, y en el cristal tu reflejo, que ya te mira ─────────────────
    {
        "es": "Comenta A o B.",
        "en": "Comment A or B.",
        "tono": "neutro",
        "final": True,
        "camara": _fin[0],
        "corte": True,
        "camara_fin": _fin[1],
        "acciones": llevar("figura", "mano_palida") + traer("reflejo", "refl_cabeza")
                    + _parpadeo("fluo_a", 0.3, 0.45, 0.8, apagada=0.03),
        "opciones": {"es": [OPC_A["es"], OPC_B["es"]], "en": [OPC_A["en"], OPC_B["en"]]},
        "opciones_t": 0.03,
        "cierre": {"es": "ELIGE EN LOS\nCOMENTARIOS\nPARA LA PARTE 2", "en": "CHOOSE IN\nTHE COMMENTS\nFOR PART 2"},
        "cierre_t": 0.3,
        "celebrar": False,
        "sonidos": _sonidos("latido", 0.1, 0.5, 0.85) + _sonidos("susurro", 0.4),
    },
]
