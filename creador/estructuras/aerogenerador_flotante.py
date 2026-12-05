"""¿Cómo se hace un aerogenerador flotante? (Three Gorges Pilot, Yangjiang, 2026)

Historia de problema -> solución. Escala: 1 unidad ~ 10 m, estilizada para
que se lea en vertical (el mar real tiene unos 50 m de fondo; aquí se dibuja
más hondo para que quepan los amarres). Datos del guion aprobado: 16 MW,
rotor de 252 m, más de 270 m de altura, plataforma semisumergible de
24.100 t, amarres de cadena y poliéster de 1.300 t, 9 anclas de succión,
cable dinámico de 66 kV, a más de 70 km de la costa, olas de más de 20 m y
viento de 73 m/s. El spar de 78 m es el de Hywind Scotland.

Guion (11 escenas):
 1. Gancho: "Un molino más alto que un rascacielos, en un mar demasiado hondo
    para clavarlo. Así que flota. ¿Por qué no se vuelca?"
    Etiquetas: 270 M, SIN TOCAR FONDO.
 2. Balsa: "Fácil: lo pones sobre una balsa gigante. Pero el viento empuja
    allá arriba, la balsa se ladea... y adiós."  Aviso ¡SE VUELCA!  Etiqueta VIENTO.
 3. Spar: "Le cuelgas debajo un tubo larguísimo con lastre, como un
    tentetieso. En Escocia, ese tubo baja setenta y ocho metros."
    Etiquetas: SPAR, LASTRE, 78 M.
 4. Puerto: "Pero con ese tubo necesitas agua muy honda hasta para montarlo.
    ¡No cabe en el puerto! Mejor: tres columnas huecas, muy separadas."
    Aviso ¡TOCA FONDO!  Etiquetas: PUERTO, 3 COLUMNAS.
 5. Empuje: "Si se inclina, la columna que baja desplaza más agua y la empuja
    de vuelta. Plataforma semisumergible: veinticuatro mil toneladas."
    Etiquetas: SEMISUMERGIBLE, 24.100 T.
 6. Lastre activo: "Pero el viento empuja siempre y se queda torcido. Así que
    bombeas agua de una columna a otra: lastre activo. ¡Derecho!"
    Aviso ¡SE INCLINA!  Etiqueta LASTRE ACTIVO.
 7. Amarres: "Ya no vuelca... pero se va a la deriva. Lo amarras con cadenas y
    cabos de poliéster que aguantan mil trescientas toneladas."
    Aviso ¡A LA DERIVA!  Etiquetas: CADENA, POLIÉSTER, 1.300 T.
 8. Anclas: "¿Y a qué los atas? A anclas de succión: cubos gigantes boca
    abajo. Les sacas el agua y se clavan en el fondo. Nueve."
    Etiquetas: ANCLA DE SUCCIÓN, ×9.
 9. Cable: "Falta la electricidad. Un cable tenso se rompería con el vaivén,
    así que lo cuelgas en forma de ola."
    Aviso ¡SE ROMPE!  Etiquetas: CABLE DINÁMICO, 66 KV.
10. Tifón: "Lo remolcas a más de setenta kilómetros de la costa y llega el
    tifón: está hecho para olas de más de veinte metros. Se mece... y aguanta."
    Aviso ¡TIFÓN!  Etiquetas: 70 KM, OLAS 20 M, VIENTO 73 M/S.
11. Final: "¡Bien! Has construido un aerogenerador flotante que da luz a unos
    veinticuatro mil hogares. ¿Qué construimos mañana?"
    Etiquetas: 16 MW, ROTOR 252 M.

Cómo está montada la escena
- El mar es una maqueta cortada: detrás (y < PARED) hay un bloque de agua
  macizo y delante una lámina fina, el grupo "mar". En las tomas submarinas la
  lámina se aparta (mover +80 en y) y se ve el corte: fondo de arena, pared
  azul y todo lo que cuelga bajo la plataforma. En esas tomas la cámara va
  SIEMPRE a ras de agua (centro.z + altura ~ 0.4) para que la línea de
  flotación coincida con el horizonte. El viento sopla hacia +x.
- Lo que se usa solo un rato (puerto, remolcador, nubes de tormenta, olas)
  está guardado bajo el fondo (z - 80) y se sube de golpe en un corte.
- El puerto está partido en dos grupos: "costa" (y < CORTE_Y, la única parte
  que sale en la toma submarina, cortada como maqueta para ver el escalón
  donde choca el spar) y "costa2" (el resto, solo para el remolque).
- Las etiquetas son objetos 3D: lo que queda delante las tapa. Por eso
  varias apuntan a un punto adelantado hacia la cámara (o con "alto"
  negativo, por debajo), para que no las crucen palas, columnas ni amarras.
- Las inclinaciones mueven a la vez varios grupos (plataforma y rotor, que
  además gira): las calcula la clase Rig de este archivo.
"""
import math

from piezas import (arbol, barco, cadena, cilindro, cono, cubo, equis, esfera,
                    grupo, nube, segmento)

TITULO = {"es": "¿CÓMO SE HACE UN\nAEROGENERADOR\nFLOTANTE?",
          "en": "HOW DO YOU BUILD A\nFLOATING\nWIND TURBINE?"}
CAMARA = {"lente": 24}

FONDO = -11.0      # fondo del mar
PARED = -16.0      # el bloque de agua macizo queda detrás de este y
HUB = 15.0         # altura del buje
PALA = 9.0
XA = -16.0         # molino de los primeros intentos (balsa y spar)
XS = -4.0          # plataforma de tres columnas antes de amarrarla
X0 = 2.0           # sitio definitivo
RC = 4.2           # radio al que están las columnas
RA = 13.5          # radio al que están las anclas
OCULTO = -80.0     # almacén bajo el fondo
RAS = 0.4          # altura de la cámara en las tomas submarinas
CORTE_Y = 2.0      # el puerto se corta aquí en la toma submarina


# --- Utilidades ---------------------------------------------------------------
def _rot_y(v, grados):
    a = math.radians(grados)
    return (v[0] * math.cos(a) + v[2] * math.sin(a), v[1],
            -v[0] * math.sin(a) + v[2] * math.cos(a))


def _mas(a, b, k=1.0):
    return tuple(a[i] + k * b[i] for i in range(3))


def _desplazar(piezas, d):
    for p in piezas:
        p["pos"] = [p["pos"][i] + d[i] for i in range(3)]
        if "pivote" in p:
            p["pivote"] = [p["pivote"][i] + d[i] for i in range(3)]
    return piezas


CURVAS = {"suave": lambda u: (1 - math.cos(math.pi * u)) / 2, "lineal": lambda u: u,
          "frena": lambda u: math.sin(math.pi * u / 2), "acelera": lambda u: u * u}


class Rig:
    """Varios grupos que se inclinan y se mueven como un solo cuerpo rígido.

    grupos = {id: pivote inicial}. rotor = id del grupo que además gira sobre
    su eje (x). Cada escena se pide con escena(eventos, giros):
      eventos = [{"t", "durf", "inclinar": grados (eje y), "pivote": punto del
                  mundo (solo con el cuerpo derecho), "mover": (dx, dy, dz),
                  "suave", "sonido", "sonido_en"}]  sin solaparse
      giros   = [(t0, t1, grados)] vueltas del rotor en ese tramo de la escena
    """

    def __init__(self, grupos, rotor=None):
        self.g = dict(grupos)
        self.rotor = rotor
        self.D = (0.0, 0.0, 0.0)
        self.ang = 0.0
        self.P = (0.0, 0.0, 0.0)

    def _pos(self, G, ang, D):
        r = _rot_y(_mas(G, self.P, -1), ang)
        return _mas(_mas(r, self.P), D)

    def punto(self, X):
        """Dónde está ahora un punto dado en coordenadas iniciales."""
        return self._pos(X, self.ang, self.D)

    @staticmethod
    def _giro(giros, a, b):
        s = 0.0
        for t0, t1, g in giros:
            fa = min(1.0, max(0.0, (a - t0) / (t1 - t0)))
            fb = min(1.0, max(0.0, (b - t0) / (t1 - t0)))
            s += g * (fb - fa)
        return s

    def escena(self, eventos=(), giros=()):
        acc = []
        cortes = sorted({0.0, 1.0} | {t for g in giros for t in g[:2]})
        t = 0.0

        def hueco(a, b):
            if not self.rotor or b - a < 1e-6:
                return
            ps = [a] + [c for c in cortes if a < c < b] + [b]
            for c0, c1 in zip(ps, ps[1:]):
                g = self._giro(giros, c0, c1)
                if abs(g) > 1e-6:
                    acc.append({"id": self.rotor, "t": c0, "durf": c1 - c0,
                                "girar": (g, 0, 0), "suave": "lineal"})

        for ev in sorted(eventos, key=lambda e: e["t"]):
            t0, t1 = ev["t"], ev["t"] + ev["durf"]
            hueco(t, t0)
            if "pivote" in ev:
                assert abs(self.ang) < 1e-6, "el pivote solo se cambia con el cuerpo derecho"
                self.P = _mas(ev["pivote"], self.D, -1)
            inc = ev.get("inclinar", 0.0)
            mov = ev.get("mover", (0.0, 0.0, 0.0))
            suave = ev.get("suave", "suave")
            n = ev.get("pasos") or max(1, math.ceil(abs(inc) / 8.0))
            curva = CURVAS.get(suave, CURVAS["suave"]) if n > 1 else CURVAS["lineal"]
            ang0, D0 = self.ang, self.D
            for k in range(n):
                ua, ub = k / n, (k + 1) / n
                ang_a, ang_b = ang0 + inc * curva(ua), ang0 + inc * curva(ub)
                D_a, D_b = _mas(D0, mov, curva(ua)), _mas(D0, mov, curva(ub))
                ta, tb = t0 + (t1 - t0) * ua, t0 + (t1 - t0) * ub
                for i, (gid, G) in enumerate(self.g.items()):
                    pa, pb = self._pos(G, ang_a, D_a), self._pos(G, ang_b, D_b)
                    a = {"id": gid, "t": ta, "durf": tb - ta, "mover": _mas(pb, pa, -1),
                         "girar": (self._giro(giros, ta, tb) if gid == self.rotor else 0,
                                   ang_b - ang_a, 0),
                         "suave": suave if n == 1 else "lineal"}
                    if i == 0 and k == 0 and ev.get("sonido"):
                        a["sonido"] = ev["sonido"]
                        a["sonido_en"] = ev.get("sonido_en", 0.0) * n
                    acc.append(a)
            self.ang, self.D = ang0 + inc, _mas(D0, mov)
            t = t1
        hueco(t, 1.0)
        return acc


def _flecha(base, largo, eje, color, anim="aparecer", grosor=0.3, **extra):
    """Flecha recta desde `base` a lo largo de +x o +z."""
    u = (1, 0, 0) if eje == "x" else (0, 0, 1)
    fin = _mas(base, u, largo)
    punta = grosor * 3.2
    return [segmento(base, fin, grosor / 2, color, anim, tipo="cubo", **extra),
            cono(_mas(fin, u, punta / 2), grosor * 1.4, punta, color, anim,
                 (0, 90, 0) if eje == "x" else (0, 0, 0), **extra)]


def _molino(x, z_base, anim_torre="crecer", anim="aparecer", t=None, dt=0.0):
    """Devuelve (cuerpo, rotor, buje). El rotor mira al viento (hacia -x)."""
    t2 = None if t is None else t + dt
    buje = (x - 1.6, 0.0, HUB)
    cuerpo = [cilindro((x, 0, (z_base + HUB) / 2), 0.5, HUB - z_base, "blanco", anim_torre, t=t),
              cubo((x + 0.3, 0, HUB), (2.9, 1.4, 1.4), "blanco", anim, t=t2, mudo=True)]
    rotor = [esfera(buje, 1.5, "rojo", anim, t=t2, mudo=True)]
    for k in range(3):
        a = 25 + 120 * k
        u = (0.0, -math.sin(math.radians(a)), math.cos(math.radians(a)))
        rotor.append(cubo(_mas(buje, u, PALA / 2 + 0.4), (0.2, 1.0, PALA), "blanco", anim,
                          (a, 0, 0), t=t2, mudo=True))
        rotor.append(cubo(_mas(buje, u, PALA - 0.2), (0.24, 1.04, 1.2), "rojo", anim,
                          (a, 0, 0), t=t2, mudo=True))
    return cuerpo, rotor, buje


def _col(k, x=X0, r=RC, z=0.0, giro=0.0):
    a = math.radians(120 * k + giro)
    return (x + r * math.cos(a), r * math.sin(a), z)


# --- Escenario ---------------------------------------------------------------
def _puerto():
    """El puerto, construido en su sitio (muelle en x > 4.5, escalón en x = -9).

    Devuelve (atras, frente): la parte de atrás (y < CORTE_Y) es la única que se
    ve en la toma submarina del puerto, cortada como una maqueta; la de delante
    solo sale en el remolque, vista desde arriba.
    """
    def losas(y0, y1):
        cy, dy = (y0 + y1) / 2, y1 - y0
        return [cubo((25.5, cy, (FONDO - 3.5) / 2), (69, dy, FONDO * -1 - 3.5), "roca", "ninguna"),
                cubo((32.25, cy, -1.05), (55.5, dy, 4.9), "concreto", "ninguna"),
                cubo((40, cy, 1.45), (40, dy, 0.2), "pasto", "ninguna"),
                cubo((12, cy, 1.42), (15, dy, 0.1), "asfalto", "ninguna")]
    atras = losas(-16, CORTE_Y)
    frente = losas(CORTE_Y, 60)
    atras += [
         # grúa
         cubo((7.0, 2.0, 4.9), (0.6, 0.6, 7.0), "acero", "ninguna"),
         cubo((7.0, -2.0, 4.9), (0.6, 0.6, 7.0), "acero", "ninguna"),
         cubo((4.6, 0, 8.6), (9.5, 0.7, 0.7), "naranja", "ninguna"),
         cubo((7.0, 0, 8.3), (1.6, 4.6, 0.6), "naranja", "ninguna"),
         cubo((7.6, 0, 9.5), (1.6, 1.4, 1.2), "amarillo", "ninguna"),
         cubo((0.8, 0, 7.2), (0.12, 0.12, 2.2), "negro", "ninguna"),
         # nave y contenedores
         cubo((17, -7, 3.6), (9, 8, 4.4), "blanco", "ninguna"),
         cubo((17, -7, 6.0), (9.6, 8.6, 0.5), "rojo", "ninguna")]
    for cx, cy, cz, c in ((9, 7, 2.0, "azul"), (9, 8.6, 2.0, "rojo"), (9, 7.8, 3.1, "amarillo"),
                          (12.5, 8, 2.0, "verde"), (12.5, 8, 3.1, "turquesa"), (9, -4, 2.0, "morado"),
                          (10.5, -12, 2.0, "naranja"), (10.5, -13.4, 2.0, "azul")):
        (atras if cy < CORTE_Y else frente).append(cubo((cx, cy, cz), (2.8, 1.2, 1.1), c, "ninguna"))
    for ax, ay, e in ((26, 4, 1.6), (30, -8, 1.9), (34, 9, 1.5), (27, 14, 1.7), (38, -2, 1.6),
                      (25, -13, 1.5), (34, -12, 1.8)):
        (atras if ay < CORTE_Y else frente).extend(arbol((ax, ay, 1.5), e))
    return atras, frente


def _pez(x, y, z, color):
    return [esfera((x, y, z), (1.0, 0.3, 0.55), color, "ninguna"),
            cono((x + 0.62, y, z), 0.26, 0.5, color, "ninguna", (0, -90, 0))]


def _escenario():
    p = [cubo((0, -1, FONDO - 1), (320, 270, 2), "arena", "ninguna"),
         cubo((0, (PARED - 136) / 2, FONDO / 2), (320, 136 + PARED, -FONDO), "agua", "ninguna")]
    p += grupo("mar", [cubo((0, 58.75, -0.18), (320, 150.5, 0.4), "agua", "ninguna")], (0, 0, 0))
    # fondo con algo de vida
    for rx, ry, d in ((-27, -12, 2.6), (-6, -14, 2.0), (17, -13.5, 3.0), (25, -9, 1.8),
                      (-21, 12, 1.6), (-33, 3, 2.2), (22, 15, 1.7)):
        p.append(esfera((rx, ry, FONDO + 0.1), (d * 1.5, d, d * 0.8), "roca", "ninguna"))
    for ax, ay, h in ((-25, -13, 2.6), (-24, -12.2, 1.8), (-8, -14.6, 2.2), (19.5, -13, 2.8),
                      (20.4, -12.4, 1.9), (-31, 4.5, 2.0), (24, 14, 1.6)):
        p.append(cono((ax, ay, FONDO + h / 2), 0.35, h, "verde", "ninguna"))
    peces = []
    for i, x0 in enumerate((-22, -2, 18, 44, 62, 80)):
        for j, (dx, dy, dz) in enumerate(((0, 0, 0), (1.6, 0.5, 0.7), (2.4, -0.4, -0.5), (3.9, 0.2, 0.3))):
            peces += _pez(x0 + dx, -14.6 + dy, -2.2 + dz - (i % 2) * 0.5,
                          ("naranja", "amarillo", "rosa")[(i + j) % 3])
    p += grupo("peces", peces, (0, 0, 0))
    p += grupo("nubes", nube((-40, -60, 36), 2.0) + nube((-5, -85, 42), 2.6) + nube((30, -55, 34), 1.8)
               + nube((65, -90, 40), 2.4) + nube((-80, -95, 38), 2.2))
    p += grupo("carguero", barco((-75, -55, 0), 0, "ninguna", 1.7), (-75, -55, 0))

    # Molino A: el de los dos primeros intentos (está desde el principio)
    cuerpo, rotor, buje = _molino(XA, -0.3, "ninguna", "ninguna")
    p += grupo("molA", cuerpo, (XA, 0, 0)) + grupo("rotA", rotor, buje)

    # Almacén bajo el fondo
    atras, frente = _puerto()
    p += grupo("costa", _desplazar(atras, (0, 0, OCULTO)), (0, 0, OCULTO))
    p += grupo("costa2", _desplazar(frente, (0, 0, OCULTO)), (0, 0, OCULTO))
    rem = [cubo((X0 - 13.5, 0, 0.4), (4.2, 1.8, 1.1), "rojo", "ninguna"),
           cubo((X0 - 14.3, 0, 1.45), (1.5, 1.4, 1.0), "blanco", "ninguna"),
           cilindro((X0 - 13.2, 0, 1.6), 0.3, 1.3, "amarillo", "ninguna"),
           cubo((X0 - 12.0, 0, 1.1), (0.4, 0.4, 0.5), "negro", "ninguna")]
    p += grupo("remolcador", _desplazar(rem, (0, 0, OCULTO)), (X0 - 13.5, 0, OCULTO))
    tormenta = []
    for cx, cy, cz, d in ((-16, -20, 35, 26), (2, -10, 33, 30), (20, -24, 36, 28), (-6, -40, 38, 34),
                          (30, -4, 34, 22), (-30, -2, 36, 22), (12, -48, 40, 36), (-24, 30, 44, 44)):
        tormenta.append(esfera((X0 + cx, cy, cz), (d, d * 0.7, d * 0.3), "azul_osc", "ninguna"))
    p += grupo("tormenta", _desplazar(tormenta, (70, 0, OCULTO - 30)), (X0 + 70, 0, OCULTO - 30))
    olas = []
    for i in range(8):
        x = X0 - 44 + 11 * i
        olas += [esfera((x, 10, -2.5), (5.0, 110, 4.6), "agua", "ninguna"),
                 esfera((x + 0.5, 10, -0.55), (1.1, 96, 0.5), "blanco", "ninguna")]
    p += grupo("olas", _desplazar(olas, (0, 0, OCULTO)), (X0, 0, OCULTO))
    return p


ESCENARIO = _escenario()

HUB_A = (XA - 1.6, 0.0, HUB)
rigA = Rig({"molA": (XA, 0, 0), "rotA": HUB_A}, rotor="rotA")
rigB = Rig({"molB": (XA, 0, 0), "rotB": HUB_A}, rotor="rotB")
HUB_S = (XS - 1.6, 0.0, HUB)
COL_A = (XS + RC, 0.0, 0.0)             # la columna de sotavento (la que baja)
rigS = Rig({"plat": (XS, 0, 0), "rot": HUB_S, "anillo": COL_A}, rotor="rot")


def _mar(fuera, t=0.995, durf=None):
    a = {"id": "mar", "t": t, "mover": (0, 80 if fuera else -80, 0)}
    a.update({"durf": durf, "suave": "acelera"} if durf else {"dur": 0.01})
    return a


def _salto(gid, d, t=0.995):
    """Mueve un grupo de golpe (para hacerlo justo en un corte de cámara)."""
    return {"id": gid, "t": t, "dur": 0.01, "mover": d}


# --- Piezas de cada escena -----------------------------------------------------
def _pilote():
    return (grupo("pilote", [segmento((XA, 0, 0), (XA, 0, -6.4), 0.55, "amarillo", "crecer", t=0.46)],
                  (XA, 0, 0))
            + grupo("x0", equis((XA, 0.9, -8.7), 2.4, t=0.6), (XA, 0.9, -8.7))
            + grupo("molA", [cilindro((XA, 0, 0), 1.3, 1.3, "naranja", "aparecer", t=0.86)], (XA, 0, 0)))


def _viento(gid, x0, t, n=6):
    p = []
    for i in range(n):
        x = x0 - 7.5 * i
        z = (17, 12, 20, 14.5, 18.5, 10.5)[i % 6]
        y = (1.5, -1.5, 0.5, -0.5, 2.0, -2.0)[i % 6]
        p += _flecha((x, y, z), 3.2, "x", "turquesa", t=t, mudo=i > 0)
    return grupo(gid, p, (x0, 0, 15))


def _balsa():
    p = grupo("molA", [cubo((XA, 0, 0.15), (9, 6.5, 0.9), "naranja", "subir", t=0.03, desde_abajo=3)],
              (XA, 0, 0))
    p += _viento("vientoA", XA - 9, 0.24)
    gotas = [esfera((XA + 19.5 + dx, dy, 0.5 + dz), d, "blanco", "aparecer", t=0.775 + 0.01 * i, mudo=True)
             for i, (dx, dy, dz, d) in enumerate(((-3, 0.5, 0, 1.8), (0, -1.2, 0.5, 2.3), (2.5, 1.0, 0.2, 1.9),
                                                  (-1.2, 1.8, 1.2, 1.4), (1.2, -0.4, 1.6, 1.5),
                                                  (-6, -0.8, 0.1, 1.5), (-9, 0.6, 0, 1.3)))]
    p += grupo("salpica", gotas, (XA + 19, 0, 0))
    return p


def _spar():
    cuerpo, rotor, buje = _molino(XA, 1.0, t=0.02, dt=0.05)
    cuerpo += [segmento((XA, 0, 1.0), (XA, 0, -7.8), 0.95, "amarillo", "crecer", t=0.13)]
    cuerpo += [cilindro((XA, 0, z), 1.25, 0.72, "roca", "caer", t=0.38 + 0.06 * i, altura_caida=7)
               for i, z in enumerate((-7.4, -6.6, -5.8))]
    return grupo("molB", cuerpo, (XA, 0, 0)) + grupo("rotB", rotor, buje)


def _plataforma(t):
    """Semisumergible: tres columnas huecas, vigas en triángulo y torre al centro."""
    c = [_col(k, XS) for k in range(3)]
    p = [cilindro((XS, 0, -0.1), 0.8, 4.6, "amarillo", "caer", t=t, altura_caida=6)]
    for k in range(3):
        p.append(cilindro((c[k][0], c[k][1], -0.1), 1.1, 4.6, "amarillo", "caer",
                          t=t + 0.02 + 0.025 * k, altura_caida=6))
        p.append(cilindro((c[k][0], c[k][1], 2.3), 1.18, 0.22, "naranja", "aparecer", t=t + 0.11, mudo=True))
    t2 = t + 0.1
    for k in range(3):
        a, b = c[k], c[(k + 1) % 3]
        p += [segmento((XS, 0, -2.0), (a[0], a[1], -2.0), 0.36, "naranja", "aparecer", tipo="cubo", t=t2, mudo=k > 0),
              segmento((a[0], a[1], -2.0), (b[0], b[1], -2.0), 0.3, "naranja", "aparecer", tipo="cubo", t=t2 + 0.015, mudo=True),
              segmento((XS, 0, 1.7), (a[0], a[1], 1.7), 0.2, "acero", "aparecer", t=t2 + 0.03, mudo=True),
              segmento((a[0], a[1], 1.7), (b[0], b[1], 1.7), 0.2, "acero", "aparecer", t=t2 + 0.03, mudo=True)]
    cuerpo, rotor, buje = _molino(XS, 2.2, t=t + 0.15, dt=0.06)
    return grupo("plat", p + cuerpo, (XS, 0, 0)) + grupo("rot", rotor, buje)


def _puerto_escena():
    return (grupo("x4", equis((-9.5, 1.3, -6.6), 2.6, t=0.385), (-9.5, 1.3, -6.6))
            + _plataforma(0.6))


def _empuje():
    anillo = grupo("anillo", [cilindro((COL_A[0], 0, -1.0), 1.32, 2.9, "turquesa", "aparecer", t=0.2)], COL_A)
    return anillo


def _lastre_activo():
    c = [_col(k, XS) for k in range(3)]
    p = []
    for k in range(3):
        p.append(cilindro((c[k][0], c[k][1], -1.3), 1.17, 1.8, "azul", "aparecer", t=0.42, mudo=k > 0))
    p.append(segmento((c[0][0], 0, -0.38), (c[0][0], 0, -1.5), 1.2, "amarillo", "crecer", t=0.62))
    for k in (1, 2):
        p.append(segmento((c[k][0], c[k][1], -0.42), (c[k][0], c[k][1], 0.9), 1.2, "azul", "crecer",
                          t=0.62, mudo=True))
    return grupo("plat", p, (XS, 0, 0)) + _viento("vientoB", XS - 9, 0.02)


def _gotas():
    """Agua que pasa por las vigas de la columna que baja a las otras dos."""
    p, acc = [], []
    for k in (1, 2):
        a = rigS.punto((COL_A[0], 0, 2.05))
        b = rigS.punto(_col(k, XS, z=2.05))
        d = _mas(b, a, -1)
        gid = f"gotas{k}"
        p += grupo(gid, [esfera(_mas(a, d, 0.12 * i), 0.62, "azul", "aparecer", t=0.5, mudo=True)
                         for i in range(3)], a)
        acc += [{"id": gid, "t": 0.52, "durf": 0.2, "mover": _mas((0, 0, 0), d, 0.72), "suave": "lineal"},
                {"id": gid, "t": 0.73, "durf": 0.03, "quitar": True}]
    return p, acc


def _amarre(k, j):
    """Línea j (-1, 0, 1) de la columna k: (arriba, cambio de cabo a cadena, ancla)."""
    f = _col(k, X0, z=-1.8)
    a = math.radians(120 * k + 18 * j)
    e = (X0 + (RA - 0.9) * math.cos(a), (RA - 0.9) * math.sin(a), FONDO + 0.15)
    return f, _mas(f, _mas(e, f, -1), 0.55), e


LINEAS = [(k, j) for k in range(3) for j in (-1, 0, 1)]


def _amarres():
    p = []
    for i, (k, j) in enumerate(LINEAS):
        f, m, e = _amarre(k, j)
        p.append(segmento(f, m, 0.1, "blanco", "crecer", t=0.42 + 0.012 * i, mudo=i % 3 > 0))
    for i, (k, j) in enumerate(LINEAS):
        f, m, e = _amarre(k, j)
        p.append(segmento(m, e, 0.19, "acero", "crecer", t=0.53 + 0.012 * i, mudo=i % 3 > 0))
    return p


def _pos_ancla(k, j):
    a = math.radians(120 * k + 18 * j)
    return (X0 + RA * math.cos(a), RA * math.sin(a), FONDO - 1.05)


def _ancla(c, anim, **extra):
    return [cilindro(c, 0.9, 3.0, "naranja", anim, **extra),
            cilindro((c[0], c[1], c[2] + 1.55), 0.97, 0.16, "naranja_osc", anim, mudo=True, **extra),
            cubo((c[0], c[1], c[2] + 1.9), (0.6, 0.6, 0.55), "amarillo", anim, mudo=True, **extra)]


ANCLA1 = _pos_ancla(1, 0)      # la que se ve de cerca
SUBE1 = 7.0                    # aparece esta altura por encima de su sitio final


def _anclas():
    alta = _mas(ANCLA1, (0, 0, SUBE1))
    p = grupo("ancla1", _ancla(alta, "aparecer", t=0.1), alta)
    # burbujas: el agua que saca la bomba
    burb = []
    for i in range(6):
        ti = 0.56 + 0.045 * i
        z = ANCLA1[2] + 1.95 + 2.3 - 9.0 * (ti - 0.55) / 0.33
        burb.append(esfera((ANCLA1[0] + (0.25, -0.2, 0.1)[i % 3], ANCLA1[1], z),
                           (0.5, 0.42, 0.62)[i % 3], "blanco", "aparecer", t=ti, mudo=True))
    p += grupo("burbujas", burb, ANCLA1)
    resto = [(k, j) for (k, j) in LINEAS if (k, j) != (1, 0)]
    orden = sorted(resto, key=lambda kj: (kj[0] != 1, kj[0], kj[1]))
    for i, (k, j) in enumerate(orden):
        p += _ancla(_pos_ancla(k, j), "subir", t=0.76 + 0.022 * i, desde_abajo=-6.0)
    return p


C_ARRIBA = (X0, 0.0, -2.4)                     # donde sale el cable de la plataforma
C_FONDO = (X0 - 9.0, 0.0, FONDO)               # cable tenso: punto del fondo
C_MEDIO = _mas(C_ARRIBA, _mas(C_FONDO, C_ARRIBA, -1), 0.5)
OLA = [(0, -2.4), (-0.8, -4.5), (-2.2, -6.5), (-4.0, -7.5), (-5.8, -6.9), (-7.2, -5.9), (-8.6, -5.6),
       (-10.0, -6.4), (-11.2, -8.2), (-12.2, -10.1), (-13.0, -10.75), (-17.0, -10.75), (-24.0, -10.75)]
C_APOYO = (X0 - 13.0, 0.0, -10.75)             # donde el cable en ola toca el fondo
VAIVEN = _mas((0, 0, 0), _mas(C_ARRIBA, C_APOYO, -1), 0.06)


def _cable():
    p = grupo("tensoA", [segmento(C_ARRIBA, C_MEDIO, 0.2, "negro", "crecer", t=0.03)], C_ARRIBA)
    p += grupo("tensoB", [segmento(C_MEDIO, C_FONDO, 0.2, "negro", "crecer", t=0.1, mudo=True)], C_FONDO)
    p += grupo("x9", equis(_mas(C_MEDIO, (0, 1.0, 0)), 2.6, t=0.37), C_MEDIO)
    ola = cadena([(X0 + x, 0, z) for x, z in OLA], 0.2, "negro", "aparecer")
    for i, s in enumerate(ola):
        s["t"] = 0.62 + 0.012 * i
        s["mudo"] = i % 3 > 0
    boyas = [esfera((X0 + x, 0, z), 0.85, "amarillo", "aparecer", t=0.76 + 0.012 * i)
             for i, (x, z) in enumerate(((-6.5, -6.4), (-7.2, -5.9), (-7.9, -5.7), (-8.6, -5.6), (-9.3, -5.95)))]
    return p + grupo("ola", ola + boyas, C_APOYO)


def _remolque():
    p = grupo("cabo", [segmento((X0 - 11.8, 0, 1.2), (X0 - 0.5, 0, 1.2), 0.09, "blanco", "aparecer", t=0.0)],
              (X0 - 11.8, 0, 1.2))
    estela = []
    for i in range(14):
        x = X0 - 30 + 5.2 * i
        y = (5.5, -5.0, 8.0, -2.6, 3.0, -8.5, 10.5)[i % 7]
        estela.append(cubo((x, y, 0.06), (2.6, 0.22, 0.06), "blanco", "aparecer", t=0.0, mudo=True))
    return p + grupo("estela", estela, (X0, 0, 0))


# --- Escenas ---------------------------------------------------------------------
B_LINEA = _amarre(0, 1)        # amarre de la columna de sotavento, lado de la cámara
B_LINEA2 = _amarre(1, 1)

_gotas_p, _gotas_a = [], []


def _escenas():
    E = []

    # 1 — gancho: bajas por el molino hasta el fondo; el pilote no llega
    E.append({
        "es": "Un molino más alto que un rascacielos, en un mar demasiado hondo para clavarlo. Así que flota. ¿Por qué no se vuelca?",
        "en": "A windmill taller than a skyscraper, in a sea too deep to pin it down. So it floats. Why doesn't it tip over?",
        "camara": {"centro": (XA, 0, 17), "distancia": 30, "altura": 3, "angulo": 128},
        "camara_fin": {"centro": (XA, 0, -5), "distancia": 30, "altura": 5 + RAS, "angulo": 98},
        "piezas": _pilote(),
        "acciones": [
            {"id": "nubes", "t": 0.0, "hasta_fin": True, "velocidad": (0.5, 0, 0)},
            {"id": "carguero", "t": 0.0, "hasta_fin": True, "velocidad": (1.3, 0, 0)},
            {"id": "peces", "t": 0.0, "hasta_fin": True, "velocidad": (-0.8, 0, 0)},
            _mar(True, 0.36, 0.07),
            {"id": "pilote", "t": 0.8, "durf": 0.05, "quitar": True},
            {"id": "x0", "t": 0.8, "durf": 0.05, "quitar": True},
        ] + rigA.escena([{"t": 0.88, "durf": 0.06, "mover": (0, 0, 0.35)},
                         {"t": 0.94, "durf": 0.06, "mover": (0, 0, -0.35)}],
                        giros=[(0, 1, 620)]) + [_mar(False)],
        "etiquetas": [
            {"es": "270 M", "en": "270 M", "pos": (XA - 4.4, 4.1, HUB + 1.5), "t": (0.04, 0.24), "alto": 3.0},
            {"es": "SIN TOCAR FONDO", "en": "CAN'T REACH THE BOTTOM", "pos": (XA - 1.2, 4.7, -9.6), "t": (0.6, 0.71), "alto": -1.6},
        ],
    })

    # 2 — la balsa: el viento empuja arriba y vuelca
    E.append({
        "es": "Fácil: lo pones sobre una balsa gigante. Pero el viento empuja allá arriba, la balsa se ladea... y adiós.",
        "en": "Easy: you put it on a giant raft. But the wind pushes way up there, the raft tilts... and it's gone.",
        "corte": True,
        "camara": {"centro": (XA + 2, 0, 9), "distancia": 46, "altura": 9, "angulo": 124},
        "camara_fin": {"centro": (XA + 8, 0, 6), "distancia": 44, "altura": 11, "angulo": 114},
        "piezas": _balsa(),
        "acciones": [
            {"id": "vientoA", "t": 0.27, "durf": 0.6, "velocidad": (8, 0, 0), "suave": "lineal"},
            {"id": "vientoA", "t": 0.88, "durf": 0.04, "quitar": True},
            {"id": "salpica", "t": 0.86, "durf": 0.08, "mover": (0, 0, 1.5), "quitar": True},
        ] + rigA.escena([
            {"t": 0.42, "durf": 0.2, "inclinar": 13, "pivote": (XA + 4.5, 0, -0.3), "suave": "frena"},
            {"t": 0.65, "durf": 0.14, "inclinar": 75, "suave": "acelera", "sonido": "splash", "sonido_en": 0.85},
            {"t": 0.82, "durf": 0.08, "mover": (0, 0, -3.5)},
        ], giros=[(0, 0.42, 320)]) + [
            {"id": "molA", "t": 0.91, "durf": 0.06, "mover": (0, 0, -8), "quitar": True},
            {"id": "rotA", "t": 0.91, "durf": 0.06, "mover": (0, 0, -8), "quitar": True},
            _mar(True),
        ],
        "avisos": [{"es": "¡SE VUELCA!", "en": "IT TIPS OVER!", "t": (0.5, 0.96)}],
        "etiquetas": [{"es": "VIENTO", "en": "WIND", "pos": (XA - 7, 0, 17.5), "t": (0.28, 0.49), "alto": 4}],
    })

    # 3 — spar: un tubo larguísimo con lastre, como un tentetieso
    E.append({
        "es": "Le cuelgas debajo un tubo larguísimo con lastre, como un tentetieso. En Escocia, ese tubo baja setenta y ocho metros.",
        "en": "You hang a very long tube with ballast underneath, like a roly-poly toy. In Scotland, that tube goes down seventy-eight metres.",
        "corte": True,
        "camara": {"centro": (XA, 0, 1), "distancia": 36, "altura": RAS - 1, "angulo": 101},
        "camara_fin": {"centro": (XA, 0, -1), "distancia": 30, "altura": RAS + 1, "angulo": 96},
        "piezas": _spar(),
        "acciones": rigB.escena([
            {"t": 0.68, "durf": 0.07, "inclinar": 10, "pivote": (XA, 0, -5.0), "suave": "frena"},
            {"t": 0.75, "durf": 0.08, "inclinar": -16},
            {"t": 0.83, "durf": 0.07, "inclinar": 9},
            {"t": 0.90, "durf": 0.06, "inclinar": -3},
        ], giros=[(0.1, 1, 480)]) + [_salto("costa", (0, 0, -OCULTO))],
        "etiquetas": [
            {"es": "SPAR", "en": "SPAR", "pos": (XA, 0, -7.85), "t": (0.2, 0.42), "alto": -2.2},
            {"es": "LASTRE", "en": "BALLAST", "pos": (XA, 0, -7.85), "t": (0.44, 0.68), "alto": -2.2},
            {"es": "78 M", "en": "78 M", "pos": (XA, 0, -7.85), "t": (0.72, 1.0), "alto": -2.2},
        ],
    })

    # 4 — no cabe en el puerto; mejor tres columnas
    E.append({
        "es": "Pero con ese tubo necesitas agua muy honda hasta para montarlo. ¡No cabe en el puerto! Mejor: tres columnas huecas, muy separadas.",
        "en": "But with that tube you need very deep water just to assemble it. It doesn't fit in the port! Better: three hollow columns, set far apart.",
        "corte": True,
        "camara": {"centro": (-7.5, 0, 0.5), "distancia": 38, "altura": RAS - 0.5, "angulo": 95},
        "camara_fin": {"centro": (XS - 0.5, 0, 3), "distancia": 36, "altura": RAS - 3, "angulo": 99},
        "piezas": _puerto_escena(),
        "acciones": rigB.escena([
            {"t": 0.05, "durf": 0.31, "mover": (6.05, 0, 0), "suave": "acelera"},
            {"t": 0.36, "durf": 0.05, "inclinar": 7, "pivote": (-9.0, 0, -7.8), "suave": "frena",
             "sonido": "crash"},
            {"t": 0.41, "durf": 0.1, "inclinar": -7, "suave": "atras"},
        ], giros=[(0, 0.36, 260)]) + [
            {"id": "molB", "t": 0.54, "durf": 0.05, "mover": (0, 0, -4), "quitar": True},
            {"id": "rotB", "t": 0.54, "durf": 0.05, "mover": (0, 0, -4), "quitar": True},
            {"id": "x4", "t": 0.54, "durf": 0.05, "quitar": True},
        ] + rigS.escena(giros=[(0.84, 1, 90)]) + [_salto("costa", (0, 0, OCULTO))],
        "avisos": [{"es": "¡TOCA FONDO!", "en": "IT HITS BOTTOM!", "t": (0.38, 0.6)}],
        "etiquetas": [
            {"es": "PUERTO", "en": "PORT", "pos": (5.5, 0, 9.0), "t": (0.05, 0.3), "alto": 3},
            {"es": "3 COLUMNAS", "en": "3 COLUMNS", "pos": _col(0, XS, r=RC + 1.6, z=2.4), "t": (0.82, 1.0), "alto": 2.6},
        ],
    })

    # 5 — por qué no vuelca: la columna que baja desplaza más agua
    E.append({
        "es": "Si se inclina, la columna que baja desplaza más agua y la empuja de vuelta. Plataforma semisumergible: veinticuatro mil toneladas.",
        "en": "If it tilts, the column that sinks pushes aside more water, and the water pushes it back. A semi-submersible platform: twenty-four thousand tonnes.",
        "corte": True,
        "camara": {"centro": (XS + 1.5, 0, -0.6), "distancia": 18, "altura": RAS + 0.6, "angulo": 100},
        "camara_fin": {"centro": (XS, 0, 6.5), "distancia": 42, "altura": RAS - 6.5, "angulo": 104},
        "piezas": _empuje(),
        "etiquetas": [
            {"es": "SEMISUMERGIBLE", "en": "SEMI-SUBMERSIBLE", "pos": _col(0, XS, z=-2.5), "t": (0.6, 0.81), "alto": -2.6},
            {"es": "24.100 T", "en": "24,100 T", "pos": _col(0, XS, z=-2.5), "t": (0.82, 1.0), "alto": -2.6},
        ],
    })
    E[-1]["acciones"] = rigS.escena([
        {"t": 0.05, "durf": 0.13, "inclinar": 10, "pivote": (XS, 0, -0.4)},
        {"t": 0.42, "durf": 0.12, "inclinar": -10, "suave": "atras"},
    ], giros=[(0, 1, 500)]) + [
        {"id": "empuje", "t": 0.42, "durf": 0.12, "mover": (0, 0, 0.9), "suave": "atras"},
        {"id": "empuje", "t": 0.56, "durf": 0.04, "quitar": True},
        {"id": "anillo", "t": 0.57, "durf": 0.04, "quitar": True},
    ]
    # la flecha de empuje sale bajo la columna ya hundida
    ang = 10
    bajo = _mas(_rot_y(_mas((COL_A[0], 0, -2.4), (XS, 0, -0.4), -1), ang), (XS, 0, -0.4))
    E[-1]["piezas"] += grupo("empuje", _flecha((bajo[0] + 0.2, 0, bajo[2] - 4.3), 2.6, "z", "verde", "subir",
                                               grosor=0.8, t=0.26, desde_abajo=2.5), bajo)

    # 6 — lastre activo
    piezas6 = _lastre_activo()
    acc6 = rigS.escena([{"t": 0.1, "durf": 0.14, "inclinar": 6, "pivote": (XS, 0, -0.4), "suave": "frena"}],
                       giros=[(0, 0.5, 300)])
    gp, ga = _gotas()                         # se calculan con la plataforma ya torcida
    acc6b = rigS.escena([{"t": 0.78, "durf": 0.12, "inclinar": -6, "suave": "atras"}], giros=[(0.5, 1, 300)])
    acc6 = [a for a in acc6 if a["t"] < 0.5] + acc6b
    E.append({
        "es": "Pero el viento empuja siempre y se queda torcido. Así que bombeas agua de una columna a otra: lastre activo. ¡Derecho!",
        "en": "But the wind never stops pushing, so it stays crooked. So you pump water from one column to another: active ballast. Straight!",
        "camara": {"centro": (XS - 2, 0, 6), "distancia": 38, "altura": RAS - 6, "angulo": 108},
        "camara_fin": {"centro": (XS, 0, 0.2), "distancia": 18, "altura": RAS - 0.2, "angulo": 99},
        "piezas": piezas6 + gp,
        "acciones": [
            {"id": "vientoB", "t": 0.04, "durf": 0.4, "velocidad": (8, 0, 0), "suave": "lineal"},
            {"id": "vientoB", "t": 0.45, "durf": 0.04, "quitar": True},
        ] + acc6 + ga,
        "avisos": [{"es": "¡SE INCLINA!", "en": "IT LEANS!", "t": (0.13, 0.42)}],
        "etiquetas": [{"es": "LASTRE ACTIVO", "en": "ACTIVE BALLAST", "pos": _col(1, XS, z=2.5),
                       "t": (0.64, 0.92), "alto": 2.6}],
    })

    # 7 — amarres: cadena y poliéster
    f, m, e = B_LINEA
    f2, m2, e2 = B_LINEA2
    E.append({
        "es": "Ya no vuelca... pero se va a la deriva. Lo amarras con cadenas y cabos de poliéster que aguantan mil trescientas toneladas.",
        "en": "It no longer tips... but it drifts away. You moor it with chains and polyester ropes that hold thirteen hundred tonnes.",
        "camara": {"centro": (XS + 2, 0, 1), "distancia": 32, "altura": RAS - 1, "angulo": 96},
        "camara_fin": {"centro": (X0 + 1.5, 0, -1.5), "distancia": 36, "altura": RAS + 1.5, "angulo": 92},
        "piezas": _amarres(),
        "acciones": rigS.escena([
            {"t": 0.03, "durf": 0.35, "mover": (X0 - XS - 0.5, 0, 0), "suave": "lineal"},
            {"t": 0.38, "durf": 0.1, "mover": (0.5, 0, 0), "suave": "frena"},
        ], giros=[(0, 1, 500)]),
        "avisos": [{"es": "¡A LA DERIVA!", "en": "ADRIFT!", "t": (0.08, 0.4)}],
        "etiquetas": [
            {"es": "POLIÉSTER", "en": "POLYESTER", "pos": _mas(_mas(f, _mas(m, f, -1), 0.6), (-1.0, 6.0, 0)), "t": (0.47, 0.62), "alto": -2.4},
            {"es": "CADENA", "en": "CHAIN", "pos": _mas(m, _mas(e, m, -1), 0.85), "t": (0.68, 0.84), "alto": 2.0},
            {"es": "1.300 T", "en": "1,300 T", "pos": _mas(f2, _mas(m2, f2, -1), 0.8), "t": (0.85, 1.0), "alto": 3.5},
        ],
    })

    # 8 — anclas de succión
    E.append({
        "es": "¿Y a qué los atas? A anclas de succión: cubos gigantes boca abajo. Les sacas el agua y se clavan en el fondo. Nueve.",
        "en": "And what do you tie them to? Suction anchors: giant upside-down buckets. You pump the water out and they dig into the seabed. Nine.",
        "corte": True,
        "camara": {"centro": (ANCLA1[0], ANCLA1[1], FONDO + 2), "distancia": 12, "altura": RAS - FONDO - 2, "angulo": 100},
        "camara_fin": {"centro": (X0 - 3.5, 7, FONDO + 1), "distancia": 27, "altura": RAS - FONDO - 1, "angulo": 106},
        "piezas": _anclas(),
        "acciones": rigS.escena(giros=[(0, 1, 500)]) + [
            {"id": "ancla1", "t": 0.13, "durf": 0.16, "mover": (0, 0, -(SUBE1 - 2.55))},
            {"id": "ancla1", "t": 0.3, "durf": 0.08, "mover": (0, 0, -0.6), "suave": "frena"},
            {"id": "ancla1", "t": 0.55, "durf": 0.3, "mover": (0, 0, -1.95), "suave": "lineal"},
            {"id": "burbujas", "t": 0.55, "durf": 0.33, "mover": (0, 0, 9.0), "suave": "lineal"},
            {"id": "burbujas", "t": 0.88, "durf": 0.03, "quitar": True},
        ],
        "etiquetas": [
            {"es": "ANCLA DE SUCCIÓN", "en": "SUCTION ANCHOR", "pos": (ANCLA1[0], ANCLA1[1], FONDO + 2.6),
             "t": (0.3, 0.54), "alto": 2.4},
            {"es": "×9", "en": "×9", "pos": (ANCLA1[0], ANCLA1[1], FONDO - 0.6), "t": (0.87, 1.0), "alto": -2.4},
        ],
        "sonidos": [{"tipo": "golpe", "t": 0.29}],
    })

    # 9 — el cable: tenso se rompe; en forma de ola aguanta
    E.append({
        "es": "Falta la electricidad. Un cable tenso se rompería con el vaivén, así que lo cuelgas en forma de ola.",
        "en": "Now the electricity. A tight cable would snap as it sways, so you hang it in the shape of a wave.",
        "camara": {"centro": (X0 - 4.5, 0, -5.5), "distancia": 34, "altura": RAS + 5.5, "angulo": 93},
        "camara_fin": {"centro": (X0 - 6, 0, -6), "distancia": 28, "altura": RAS + 6, "angulo": 88},
        "piezas": _cable(),
        "acciones": rigS.escena([
            {"t": 0.3, "durf": 0.06, "mover": (0.9, 0, 0.5)},
            {"t": 0.52, "durf": 0.06, "mover": (-0.9, 0, -0.5)},
            {"t": 0.84, "durf": 0.07, "mover": VAIVEN},
            {"t": 0.91, "durf": 0.07, "mover": _mas((0, 0, 0), VAIVEN, -1)},
        ], giros=[(0, 1, 460)]) + [
            {"id": "tensoA", "t": 0.3, "durf": 0.06, "mover": (0.9, 0, 0.5)},
            {"id": "tensoA", "t": 0.36, "durf": 0.1, "girar": (0, -46, 0), "suave": "rebote",
             "sonido": "crash"},
            {"id": "tensoB", "t": 0.36, "durf": 0.1, "girar": (0, 43.5, 0), "suave": "rebote"},
            {"id": "tensoA", "t": 0.52, "durf": 0.05, "quitar": True},
            {"id": "tensoB", "t": 0.52, "durf": 0.05, "quitar": True},
            {"id": "x9", "t": 0.52, "durf": 0.05, "quitar": True},
            {"id": "ola", "t": 0.84, "durf": 0.07, "escala": 1.06},
            {"id": "ola", "t": 0.91, "durf": 0.07, "escala": 1 / 1.06},
            _mar(False), _salto("costa", (16, 0, -OCULTO)), _salto("costa2", (16, 0, -OCULTO)), _salto("remolcador", (0, 0, -OCULTO)),
            _salto("olas", (0, 0, -OCULTO)),
        ],
        "avisos": [{"es": "¡SE ROMPE!", "en": "IT SNAPS!", "t": (0.37, 0.6)}],
        "etiquetas": [
            {"es": "66 KV", "en": "66 KV", "pos": _mas(_mas(C_ARRIBA, _mas(C_FONDO, C_ARRIBA, -1), 0.7), (0, 8.0, 0)), "t": (0.1, 0.3), "alto": 2.2},
            {"es": "CABLE DINÁMICO", "en": "DYNAMIC CABLE", "pos": (X0 - 8.0, 6.0, -5.2), "t": (0.74, 1.0), "alto": 3.4},
        ],
    })

    # 10 — remolque y tifón
    E.append({
        "es": "Lo remolcas a más de setenta kilómetros de la costa y llega el tifón: está hecho para olas de más de veinte metros. Se mece... y aguanta.",
        "en": "You tow it more than seventy kilometres offshore and the typhoon hits: it's built for waves over twenty metres. It rocks... and it holds.",
        "corte": True,
        "camara": {"centro": (X0 - 3, 0, 7), "distancia": 48, "altura": 12, "angulo": 140},
        "camara_fin": {"centro": (X0, 0, 8.5), "distancia": 46, "altura": 7, "angulo": 122},
        "piezas": _remolque(),
        "acciones": [
            {"id": "costa", "t": 0.0, "durf": 0.32, "mover": (75, 0, 0), "suave": "lineal"},
            {"id": "costa", "t": 0.33, "dur": 0.01, "mover": (0, 0, OCULTO)},
            {"id": "costa2", "t": 0.0, "durf": 0.32, "mover": (75, 0, 0), "suave": "lineal"},
            {"id": "costa2", "t": 0.33, "dur": 0.01, "mover": (0, 0, OCULTO)},
            {"id": "estela", "t": 0.0, "durf": 0.3, "velocidad": (9, 0, 0), "suave": "lineal"},
            {"id": "estela", "t": 0.3, "durf": 0.04, "quitar": True},
            {"id": "cabo", "t": 0.31, "durf": 0.03, "quitar": True},
            {"id": "remolcador", "t": 0.34, "durf": 0.2, "mover": (-50, 12, 0), "suave": "acelera"},
            {"id": "remolcador", "t": 0.55, "dur": 0.01, "mover": (0, 0, OCULTO)},
            {"id": "tormenta", "t": 0.3, "dur": 0.01, "mover": (0, 0, 30 - OCULTO)},
            {"id": "tormenta", "t": 0.32, "durf": 0.16, "mover": (-70, 0, 0), "suave": "frena"},
            {"id": "olas", "t": 0.38, "durf": 0.1, "mover": (0, 0, 2.0)},
            {"id": "olas", "t": 0.48, "durf": 0.52, "velocidad": (2.4, 0, 0), "suave": "lineal"},
        ] + rigS.escena([
            {"t": 0.42, "durf": 0.08, "inclinar": 6, "pivote": (X0, 0, -0.4)},
            {"t": 0.50, "durf": 0.1, "inclinar": -11},
            {"t": 0.60, "durf": 0.1, "inclinar": 10},
            {"t": 0.70, "durf": 0.1, "inclinar": -9},
            {"t": 0.80, "durf": 0.09, "inclinar": 6},
            {"t": 0.89, "durf": 0.08, "inclinar": -2},
        ], giros=[(0, 0.36, 300), (0.36, 0.46, 30)]),
        "avisos": [{"es": "¡TIFÓN!", "en": "TYPHOON!", "t": (0.34, 0.56)}],
        "etiquetas": [
            {"es": "70 KM", "en": "70 KM", "pos": (X0 - 7, 0, 1.3), "t": (0.1, 0.3), "alto": 6},
            {"es": "OLAS 20 M", "en": "20 M WAVES", "pos": (X0 - 11, 16, 4.5), "t": (0.52, 0.74), "alto": -1.5},
            {"es": "VIENTO 73 M/S", "en": "WIND 73 M/S", "pos": (X0 - 1.6, 0, HUB + 1), "t": (0.76, 0.98), "alto": 5},
        ],
    })

    # 11 — final
    E.append({
        "es": "¡Bien! Has construido un aerogenerador flotante que da luz a unos veinticuatro mil hogares. ¿Qué construimos mañana?",
        "en": "Nice! You just built a floating wind turbine that powers about twenty-four thousand homes. What should we build next?",
        "final": True,
        "camara": {"centro": (X0, 0, 9), "distancia": 40, "altura": 7, "angulo": 126},
        "deriva": 24,
        "piezas": grupo("barco2", barco((X0 - 34, -30, 0), 0, "aparecer", 1.5, t=0.0, mudo=True, color="azul"),
                        (X0 - 34, -30, 0)),
        "acciones": [
            {"id": "barco2", "t": 0.02, "hasta_fin": True, "velocidad": (3.0, 0, 0)},
            {"id": "olas", "t": 0.0, "durf": 0.3, "mover": (3.0, 0, -3.2), "suave": "frena"},  # el mar se calma
            {"id": "olas", "t": 0.31, "dur": 0.01, "mover": (0, 0, OCULTO)},
            {"id": "tormenta", "t": 0.0, "durf": 0.3, "mover": (110, -40, 0), "suave": "acelera"},
            {"id": "tormenta", "t": 0.31, "dur": 0.01, "mover": (0, 0, OCULTO - 30)},
        ] + rigS.escena([
            {"t": 0.02, "durf": 0.1, "inclinar": -4},
            {"t": 0.12, "durf": 0.1, "inclinar": 2},
        ], giros=[(0.05, 1, 640)]),
        "etiquetas": [
            {"es": "16 MW", "en": "16 MW", "pos": (X0 + 0.3, 0, HUB + 0.8), "t": (0.22, 0.56), "alto": 12},
            {"es": "ROTOR 252 M", "en": "252 M ROTOR", "pos": (X0 - 1.6, 0, HUB + 0.8), "t": (0.58, 1.0), "alto": 10.5},
        ],
        "confeti": (X0, 0, 17),
    })
    return E


ESCENAS = _escenas()
