"""¿Cómo se hace un rascacielos? (el Burj Khalifa, Dubái)

Cadena de pruebas (haces algo -> ¿y si...? -> se ve el fallo -> arreglo con su
nombre). Maqueta estilizada, 1 unidad = 20 m (la torre mide 41,4 unidades).
Cinco "decorados" separados en el eje X; todas las cámaras miran hacia -Y, así
que nunca se ven entre sí (ojo: con la cámara en +Y, +X queda a la IZQUIERDA):

  x = 0     el corte del suelo (arena sobre roca blanda): gancho y cimientos
  x = 300   el núcleo: tubo hexagonal solo y luego las tres alas en Y
  x = 600   la obra baja: losa recién vertida, sol, termómetro y la noche
  x = 900   la obra alta: la bomba, el tubo de subida y los 600 m
  x = 1200  la ciudad: torre recta, retranqueos, prueba final y cierre

Guion aprobado por el usuario (voz exacta · aviso · etiquetas):

 0. Gancho. "¿Cómo levantas una torre de ochocientos veintiocho metros en pleno
    desierto, sobre arena y roca blanda?"  Título: ¿CÓMO SE HACE UN RASCACIELOS?
    Etiquetas: ARENA, ROCA BLANDA, 828 M.
 1A. "Apoyas la torre en la arena. ¿Y si cargas ciento sesenta y tres pisos
    encima? Se hunde y se ladea."  Aviso: ¡SE HUNDE!  Etiqueta: 163 PISOS.
 1B. "Entonces clavas casi doscientos pilotes de casi cincuenta metros bajo una
    losa gruesa: el suelo los agarra por rozamiento."
    Etiquetas: PILOTES, ~50 M, LOSA 3,7 M, ROZAMIENTO.
 2A. "Subes un tubo de hormigón en el centro. ¿Y si el viento lo empuja de lado?
    Se dobla como una caña."  Aviso: ¡SE DOBLA!  Etiqueta: VIENTO.
 2B. "Entonces le añades tres alas en Y que lo apuntalan: núcleo con
    contrafuertes."  Etiquetas: NÚCLEO HEXAGONAL, CONTRAFUERTES, PLANTA EN Y.
 3A. "Viertes el hormigón a mediodía. ¿Y si hace más de cuarenta grados? Fragua
    demasiado rápido y se agrieta."  Aviso: ¡SE AGRIETA!  Etiqueta: +40 °C.
 3B. "Entonces lo viertes de noche, con hielo en la mezcla: llega a veintiocho
    grados."  Etiquetas: VERTIDO NOCTURNO, HIELO, 28 °C.
 4A. "Lo subes con una bomba normal. ¿Y si tiene que llegar a seiscientos
    metros? Le falta fuerza y el hormigón se atasca."
    Aviso: ¡SE ATASCA!  Etiqueta: 600 M.
 4B. "Entonces pones una bomba de altísima presión: récord mundial, seiscientos
    seis metros."  Etiquetas: BOMBA DE ALTA PRESIÓN, RÉCORD: 606 M.
 5A. "La subes igual de ancha hasta arriba. ¿Y si sopla viento fuerte? Se forman
    remolinos a cada lado, por turnos, y la torre se mece."
    Aviso: ¡SE BALANCEA!  Etiqueta: REMOLINOS.
 5B. "Entonces la estrechas en escalones en espiral: los remolinos ya no se
    ponen de acuerdo."  Etiquetas: RETRANQUEOS EN ESPIRAL, CONFUNDE AL VIENTO.
 6. Prueba final. "¿Y ahora? Sopla el viento... y la punta solo se mece metro y
    medio. Para rematar, subes la aguja de acero desde dentro."
    Aviso: ¡AGUANTA!  Etiquetas: 1,5 M, AGUJA DE ACERO, 828 M.
 7. Cierre. "¡Bien! Has construido el Burj Khalifa. ¿Qué construimos mañana?"
    Etiqueta: BURJ KHALIFA – 828 M.

La torre (función _torre): núcleo hexagonal, tres alas a 120° con la punta
redondeada y 27 retranqueos (9 por ala) que se turnan de ala en ala al subir,
de modo que dibujan una espiral; encima, la corona del núcleo en tres escalones
y la aguja. Las alas acaban a 600 m (z = 30) y la punta está a 828 m (z = 41,4).

Trucos de esta escena:
 - La torre va troceada en tramos (grupos pref_0 ... pref_8, corona pref_9).
   La clase Cuerpo mueve todos los grupos a la vez para inclinarla, hundirla o
   curvarla como una caña (cada tramo gira un poco más que el de abajo).
 - La torre "recta" de 5A es la torre real más unos "sobrantes" (lo que le
   falta a cada ala para llegar al ancho de la base). En 5B los sobrantes se
   quitan de abajo arriba, de ala en ala: aparece la espiral.
 - El hormigón que sube por el tubo es una funda gris que estaba enterrada y
   sube; la aguja estaba escondida dentro de la corona.
 - La "noche" es un telón y un suelo azul oscuro (grupos noche_c y noche_e) que
   estaban bajo tierra y suben; el sol de Blender no cambia.
 - Colores propios (desierto, roca_b, cristal, hormigon, viento...): se añaden a
   COLORES al cargar este archivo, sin tocar piezas.py. El viento va en azul
   marino porque el blanco no se distingue del cielo.
 - Gancho: la cámara casi no sube (plano general fijo que gira un poco) para que
   la punta no se meta en el título y el corte del suelo se vea todo el rato.
"""
import math
import random

from piezas import COLORES, cadena, cilindro, cono, cubo, esfera, grupo, modelo, nube, segmento

# Colores propios de este video (se añaden a la paleta solo al cargar esta estructura).
# Con el sol y el cielo de la maqueta, la "arena" de la paleta sale casi blanca.
COLORES.update({
    "desierto": (0.74, 0.47, 0.23),     # arena del desierto
    "roca_b":   (0.40, 0.22, 0.12),     # roca blanda (arenisca)
    "veta":     (0.24, 0.12, 0.06),
    "cristal":  (0.21, 0.28, 0.38),     # fachada de vidrio y acero
    "hormigon": (0.44, 0.42, 0.38),
    "mojado":   (0.30, 0.31, 0.33),     # hormigón fresco
    "seco":     (0.80, 0.74, 0.62),
    "noche":    (0.015, 0.035, 0.13),
    "camino":   (0.50, 0.31, 0.15),     # camino de tierra de la obra
    "viento":   (0.05, 0.11, 0.30),     # flechas, rachas y remolinos (el blanco no se ve en el cielo)
})

TITULO = {"es": "¿CÓMO SE HACE\nUN RASCACIELOS?"}
CAMARA = {"lente": 24}

rnd = random.Random(828)

# --- Medidas (1 unidad = 20 m) ---------------------------------------------------------
XA, XB, XC, XD, XE = 0.0, 300.0, 600.0, 900.0, 1200.0
ZP = 0.7                         # alto del podio
DZ = 1.08                        # alto de cada retranqueo
N_RET = 27                       # retranqueos (9 por ala)
Z_ALAS = ZP + N_RET * DZ         # 29,86: donde acaban las alas (~600 m)
R0, R_FIN = 4.4, 2.0             # alcance de un ala en la base y arriba
W = 1.4                          # ancho de un ala
A_NUC = 1.3                      # apotema del núcleo hexagonal
CORONA = [(Z_ALAS, 32.4, 1.0), (32.4, 34.6, 0.72), (34.6, 36.4, 0.46)]
Z_AG, Z_PUNTA = 36.4, 41.4       # la aguja: de 36,4 a 41,4 (828 m)
NIV = [0.0] + [ZP + 3 * DZ * k for k in range(1, 10)]     # límites de los 9 tramos
NIV_TODO = NIV + [Z_AG, Z_PUNTA]

YC = 5.0                         # cara del corte del suelo (decorado A)
Z_ARENA, Z_FOSO = -1.9, -9.0
PILOTES = [-4.5 + 0.9 * k for k in range(11)]
ZT = ZP + 6 * DZ                 # losa de la obra baja (decorado C)
TERMO = (XC - 6.4, 0.5)          # termómetro
SOL = (XC + 6.0, -30.0, 20.0)
HORMI = (XC - 5.2, 5.6)          # dónde para la hormigonera
TUBO = (XD, 1.55)                # tubo de subida (decorado D)
BOMBA1 = (XD - 6.4, 3.2)
BOMBA2 = (XD - 7.5, 4.6)
OFF = 300.0                      # lo que suben los telones de noche
REM_X = 7.2                      # los remolinos, a cada lado de la torre


# --- La torre -------------------------------------------------------------------------
def _alcance(j):
    return R_FIN + (R0 - R_FIN) * (1 - j / 9.0) ** 1.1


def _j(n, i):
    """Escalón del ala i en la rebanada n (cada ala se estrecha cada 3 rebanadas)."""
    return (n - i + 2) // 3


def _hex(x, y, z0, z1, a, color, anim, giro=0, **e):
    """Prisma hexagonal: tres cajas giradas 60°."""
    s = 2 * a / math.sqrt(3)
    m = dict(e, mudo=True)
    return [cubo((x, y, (z0 + z1) / 2), (2 * a, s, z1 - z0), color, anim, (0, 0, giro + g),
                 **(e if g == 0 else m)) for g in (0, 60, 120)]


def _ala(x0, y0, ang, r_in, r_out, z0, z1, color, anim, ancho=W, punta=True, **e):
    """Un trozo de ala: caja radial con la punta redondeada."""
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    rc = r_out - ancho / 2 if punta else r_out
    m = (r_in + rc) / 2
    p = [cubo((x0 + ca * m, y0 + sa * m, (z0 + z1) / 2), (rc - r_in, ancho, z1 - z0), color, anim,
              (0, 0, ang), **e)]
    if punta:
        p.append(cilindro((x0 + ca * rc, y0 + sa * rc, (z0 + z1) / 2), ancho / 2, z1 - z0, color, anim,
                          **dict(e, mudo=True)))
    return p


def _planta(x0, y0, giro, n, z0, z1, color, anim, mas=0.0, **e):
    """Una losa con la forma en Y de la rebanada n."""
    p = _hex(x0, y0, z0, z1, A_NUC + mas, color, anim, (90 + giro) % 60, **e)
    for i in range(3):
        if _j(n, i) <= 8:
            p += _ala(x0, y0, 90 + giro + 120 * i, 0.6, _alcance(_j(n, i)) + mas, z0, z1, color, anim,
                      W + 2 * mas, **dict(e, mudo=True))
    return p


SW = W + 0.26                    # ancho de los sobrantes (tapan bandas, remates y montantes)
TECNICOS = (5, 11, 17, 23)       # rebanadas con piso técnico (franja oscura)


def _torre(x0, y0, giro, pref, color="cristal", nucleo="cristal", podio="blanco", anim="ninguna", t=None,
           n_max=N_RET, corona=True, aguja=True, sobrantes=False, banda="vidrio"):
    """Devuelve (piezas, {grupo: pivote}, [sobrantes en orden de espiral])."""
    P, G, S = [], {}, []
    z_max = ZP + n_max * DZ
    hg = (90 + giro) % 60

    def ex(z, suena=False):
        return {} if t is None else {"t": t(z), "mudo": not suena}

    def reg(gid, piv, piezas):
        G[gid] = piv
        P.extend(grupo(gid, piezas, piv))

    for k in range(9):
        z0, z1 = NIV[k], min(NIV[k + 1], z_max)
        if z1 <= z0:
            break
        reg(f"{pref}_{k}", (x0, y0, NIV[k]), _hex(x0, y0, z0, z1, A_NUC, nucleo, anim, hg, **ex(z0, True)))
    lob = []
    for i in range(3):
        lob += _ala(x0, y0, 90 + giro + 120 * i, 0.0, R0 + 0.7, 0.0, ZP, podio, anim, W + 1.0, **ex(0.0))
    reg(f"{pref}_0", (x0, y0, 0.0), lob)

    for i in range(3):
        ang = 90 + giro + 120 * i
        ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        for j in range(9):
            na, nb = max(0, 3 * j + i - 2), 3 * j + i
            if na >= n_max:
                break
            za, zb = ZP + na * DZ, min(ZP + (nb + 1) * DZ, z_max)
            r = _alcance(j)
            k = na // 3
            trozo = _ala(x0, y0, ang, 0.6, r, za, zb, color, anim, **ex(za))
            fino = color == "cristal"
            for q in (0.3, 0.68):                      # franjas de ventanas / cantos de forjado
                zc = za + (zb - za) * q
                trozo += _ala(x0, y0, ang, 0.7, r + 0.03, zc - 0.09, zc + 0.09, banda, anim, W + 0.06, **ex(za))
            if fino:                                   # remate claro del retranqueo y montantes de acero
                trozo += _ala(x0, y0, ang, 0.7, r + 0.05, zb - 0.1, zb, "blanco", anim, W + 0.1, **ex(za))
                trozo.append(cubo((x0 + ca * (r + 0.02), y0 + sa * (r + 0.02), (za + zb) / 2),
                                  (0.14, 0.18, zb - za), "acero", anim, (0, 0, ang), **ex(za)))
                if r - W / 2 > 1.7:
                    rm = 0.5 * (1.3 + r - W / 2)
                    for lado in (-1, 1):
                        d = lado * (W / 2 + 0.02)
                        trozo.append(cubo((x0 + ca * rm - sa * d, y0 + sa * rm + ca * d, (za + zb) / 2),
                                          (0.16, 0.1, zb - za), "acero", anim, (0, 0, ang), **ex(za)))
            reg(f"{pref}_{k}", (x0, y0, NIV[k]), trozo)
            if sobrantes and j > 0:
                ri = r - W / 2 - 0.02
                gid = f"{pref}_s{i}_{j}"
                sob = _ala(x0, y0, ang, ri, R0, za, zb, color, anim, SW, **ex(za))
                for q in (0.3, 0.68):
                    zc = za + (zb - za) * q
                    sob += _ala(x0, y0, ang, ri + 0.1, R0 + 0.03, zc - 0.09, zc + 0.09, banda, anim, SW + 0.06,
                                **ex(za))
                reg(gid, (x0 + ca * ri, y0 + sa * ri, za), sob)
                S.append((za, i, gid))
        na = 3 * 8 + i + 1                     # por encima del último escalón del ala
        if sobrantes and na < n_max:
            za = ZP + na * DZ
            gid = f"{pref}_s{i}_9"
            reg(gid, (x0 + ca * 0.9, y0 + sa * 0.9, za),
                _ala(x0, y0, ang, 0.6, R0, za, z_max, color, anim, SW, **ex(za)))
            S.append((za, i, gid))
    if color == "cristal":
        for n in TECNICOS:                             # pisos técnicos: franja oscura que da la vuelta
            if n < n_max:
                z = ZP + n * DZ
                reg(f"{pref}_{n // 3}", (x0, y0, NIV[n // 3]),
                    _planta(x0, y0, giro, n, z + 0.36, z + 0.74, "noche", anim, 0.045, **ex(z)))
    if corona:
        c = []
        for z0, z1, a in CORONA:
            c += _hex(x0, y0, z0, z1, a, color, anim, hg, **ex(z0, True))
            c += _corona_detalle(x0, y0, z0, z1, a, hg, anim, **ex(z0))
        reg(f"{pref}_9", (x0, y0, Z_ALAS), c)
    if aguja:
        reg(f"{pref}_aguja", (x0, y0, Z_AG), _aguja(x0, y0, 0.0, anim, **ex(Z_AG, True)))
    return P, G, [g for _, _, g in sorted(S)]


def _corona_detalle(x0, y0, z0, z1, a, hg, anim, **e):
    """Entramado de acero en zigzag y aro claro arriba de un escalón de la corona."""
    e = dict(e, mudo=True)
    p = _hex(x0, y0, z1 - 0.1, z1, a + 0.05, "blanco", anim, hg, **e)
    rv = (a + 0.03) * 2 / math.sqrt(3)
    for q in range(6):
        a0, a1 = math.radians(hg + 30 + 60 * q), math.radians(hg + 90 + 60 * q)
        p.append(segmento((x0 + rv * math.cos(a0), y0 + rv * math.sin(a0), z0 + 0.05),
                          (x0 + rv * math.cos(a1), y0 + rv * math.sin(a1), z1 - 0.12), 0.045, "acero", anim, **e))
    return p


def _aguja(x0, y0, baja, anim, **e):
    zc = Z_PUNTA - 1.8
    anillos = [cilindro((x0, y0, Z_AG + dz - baja), 0.36, 0.12, "blanco", anim, **dict(e, mudo=True))
               for dz in (0.8, 1.7, 2.6)]
    return anillos + [cilindro((x0, y0, (Z_AG + zc) / 2 - baja), 0.24, zc - Z_AG, "acero", anim, **e),
            cono((x0, y0, zc + 0.9 - baja), 0.24, 1.8, "acero", anim, **dict(e, mudo=True))]


class Cuerpo:
    """Torre hecha de grupos que se inclina, se hunde o se curva como una sola pieza."""

    def __init__(self, base, niveles, grupos):
        self.b, self.n, self.g = base, niveles, dict(grupos)
        self.e = {g: (tuple(p), 0.0) for g, p in self.g.items()}

    def _meta(self, p, incl, hundir, curva):
        b, n = self.b, self.n
        dx, dz = p[0] - b[0], p[2] - b[2]
        px = pz = 0.0
        for k in range(len(n) - 1):
            th = math.radians(incl + curva * k)
            if dz < n[k + 1] - 1e-6 or k == len(n) - 2:
                d = dz - n[k]
                return ((b[0] + px + dx * math.cos(th) + d * math.sin(th), p[1],
                         b[2] + pz - dx * math.sin(th) + d * math.cos(th) - hundir), incl + curva * k)
            h = n[k + 1] - n[k]
            px += h * math.sin(th)
            pz += h * math.cos(th)

    def a(self, t, durf, incl=0.0, hundir=0.0, curva=0.0, suave="suave", **sonido):
        """Acciones para llegar a esa postura (grados; curva = grados de más por tramo)."""
        out = []
        for i, (gid, p) in enumerate(self.g.items()):
            pos, ang = self._meta(p, incl, hundir, curva)
            act, a0 = self.e[gid]
            acc = {"id": gid, "t": t, "durf": durf, "mover": [pos[c] - act[c] for c in range(3)],
                   "girar": (0, ang - a0, 0), "suave": suave}
            if i == 0:
                acc.update(sonido)
            out.append(acc)
            self.e[gid] = (pos, ang)
        return out


# --- Ayudas: viento, remolinos, vehículos ------------------------------------------------
def _flecha(gid, p, t, s=-1, largo=3.2, e=1.0, color="viento"):
    """Flecha de viento a lo largo de X. p = la cola; s = hacia dónde apunta."""
    x, y, z = p
    m = {"t": t, "mudo": True}
    return grupo(gid, [
        cubo((x + s * largo / 2, y, z), (largo, 0.38 * e, 0.38 * e), color, "aparecer", **m),
        cono((x + s * (largo + 0.55 * e), y, z), 0.6 * e, 1.1 * e, color, "aparecer", (0, 90 * s, 0), **m),
        cubo((x - s * 1.3, y, z + 0.55 * e), (1.5, 0.14 * e, 0.14 * e), color, "aparecer", **m),
        cubo((x - s * 0.9, y, z - 0.55 * e), (1.1, 0.14 * e, 0.14 * e), color, "aparecer", **m)], p)


def _racha(gid, x, z, t, y=26.0, largo=8.0):
    """Racha de viento que se aleja de la cámara (hacia -Y)."""
    return grupo(gid, [cubo((x, y, z), (0.3, largo, 0.3), "viento", "aparecer", t=t, mudo=True),
                       cono((x, y - largo / 2 - 0.7, z), 0.7, 1.4, "viento", "aparecer", (90, 0, 0), t=t,
                            mudo=True)], (x, y, z))


def _acc_rachas(pref, n, t0, t1, durf=0.11):
    return [{"id": f"{pref}{k}", "t": t0 + (t1 - t0) * k / n, "durf": durf, "mover": (0, -58, 0),
             "suave": "lineal"} for k in range(n)] + \
           [{"id": f"{pref}{k}", "t": t0 + (t1 - t0) * k / n + durf + 0.003, "dur": 0.0, "quitar": True}
            for k in range(n)]


def _rachas(pref, x0, n, t0, t1):
    p = []
    for k in range(n):
        lado = 1 if k % 2 == 0 else -1
        p += _racha(f"{pref}{k}", x0 + lado * rnd.uniform(3.4, 10.5), rnd.uniform(5, 31),
                    t0 + (t1 - t0) * k / n)
    return p


def _espiral(gid, c, radio, t, mano=1, grosor=0.2, color="viento"):
    """Remolino: una espiral plana de cara a la cámara."""
    pts = []
    for q in range(15):
        f = q / 14.0
        a = f * 2 * math.pi * 1.6
        r = radio * (0.12 + 0.88 * f)
        pts.append((c[0] + mano * r * math.cos(a), c[1], c[2] + r * math.sin(a)))
    return grupo(gid, cadena(pts, grosor, color, "aparecer", t=t, mudo=True), c)


def _acc_espiral(gid, t, durf, deriva, giro, sonido=None):
    a = {"id": gid, "t": t, "durf": durf, "mover": deriva, "girar": (0, giro, 0), "suave": "frena"}
    if sonido:
        a["sonido"] = sonido
    return [a, {"id": gid, "t": t + durf + 0.003, "durf": 0.02, "quitar": True}]


def _hormigonera(gid, x, y, t=None):
    """Camión hormigonera mirando a +X (izquierda de la pantalla). Grupos: gid y gid_t."""
    an = "ninguna" if t is None else "aparecer"
    m = {} if t is None else {"t": t, "mudo": True}
    p = [cubo((x, y, 0.62), (4.6, 1.5, 0.3), "negro", an, **m),
         cubo((x + 1.75, y, 1.35), (1.1, 1.5, 1.2), "naranja", an, **m),
         cubo((x + 2.0, y, 1.6), (0.65, 1.3, 0.5), "azul_osc", an, **m),
         cono((x - 2.1, y, 2.75), 0.55, 0.7, "acero", an, (180, 0, 0), **m),
         cubo((x - 1.9, y, 1.6), (0.25, 0.9, 1.7), "acero", an, **m)]
    for dx in (-1.6, -0.5, 1.6):
        p.append(cilindro((x + dx, y, 0.42), 0.42, 1.7, "asfalto", an, (90, 0, 0), **m))
    c = (x - 0.45, y, 1.85)
    tam = [cilindro(c, 0.95, 2.7, "blanco", an, (0, 90, 0), **m),
           cilindro((c[0] - 1.5, y, c[2]), 0.62, 0.5, "blanco", an, (0, 90, 0), **m)]
    for g in (0, 60, 120):
        tam.append(cubo(c, (2.2, 0.16, 1.98), "naranja", an, (g, 0, 0), **m))
    return grupo(gid, p, (x, y, 0)) + grupo(gid + "_t", tam, c)


def _grua(x, y, h, brazo=8.0, rumbo=0):
    """Grúa torre amarilla."""
    ca, sa = math.cos(math.radians(rumbo)), math.sin(math.radians(rumbo))
    return [cubo((x, y, h / 2), (0.5, 0.5, h), "amarillo", "ninguna"),
            cubo((x + ca * brazo * 0.3, y + sa * brazo * 0.3, h + 0.2), (brazo * 1.4, 0.34, 0.34), "amarillo",
                 "ninguna", (0, 0, rumbo)),
            cubo((x - ca * brazo * 0.3, y - sa * brazo * 0.3, h - 0.25), (1.3, 0.8, 0.7), "concreto", "ninguna",
                 (0, 0, rumbo)),
            cubo((x, y, h + 0.95), (0.3, 0.3, 1.3), "amarillo", "ninguna"),
            cubo((x + ca * 0.5, y + sa * 0.5, h - 0.5), (0.7, 0.7, 0.7), "blanco", "ninguna", (0, 0, rumbo)),
            cilindro((x + ca * brazo * 0.8, y + sa * brazo * 0.8, h - 1.1), 0.04, 2.4, "negro", "ninguna"),
            cubo((x + ca * brazo * 0.8, y + sa * brazo * 0.8, h - 2.4), (0.3, 0.3, 0.3), "rojo", "ninguna")]


# --- Modelos 3D (Kenney, CC0; ver modelos/catalogo.json). En los vehículos, rumbo 0 = morro hacia -Y. ---
def _obrero(x, y, z=0.0, rumbo=0, alto=1.0):
    """Obrero con chaleco y casco. (El modelo mini-characters/character-worker no sirve: al importarlo
    Blender le añade una esfera de control y el sistema la dibuja como una bola blanca.)"""
    k, r = alto, (0, 0, rumbo)
    return [cubo((x, y, z + 0.2 * k), (0.26 * k, 0.2 * k, 0.4 * k), "azul_osc", "ninguna", r),
            cubo((x, y, z + 0.58 * k), (0.36 * k, 0.24 * k, 0.38 * k), "naranja", "ninguna", r),
            esfera((x, y, z + 0.87 * k), 0.24 * k, "piel", "ninguna"),
            esfera((x, y, z + 0.96 * k), (0.3 * k, 0.3 * k, 0.16 * k), "amarillo", "ninguna")]


def _cono(x, y):
    return modelo("city-kit-roads/construction-cone", (x, y, 0), alto=0.55, anim="ninguna")


def _palmera(x, y, h=3.0):
    return [modelo("nature-kit/tree-palmdetailedtall" if h > 2.6 else "nature-kit/tree-palmtall", (x, y, 0),
                   alto=h, rumbo=rnd.uniform(0, 360), anim="ninguna")]


def _desierto(x0, n=6):
    """Cactus y rocas sueltos por la arena, lejos del centro."""
    p = []
    for k in range(n):
        s = 1 if k % 2 == 0 else -1
        x, y = x0 + s * rnd.uniform(27, 46), rnd.uniform(-34, 2)
        if k % 3 == 2:
            p.append(modelo("nature-kit/rock-large" + "abc"[k % 3], (x, y, 0), largo=rnd.uniform(1.6, 2.8),
                            rumbo=rnd.uniform(0, 360), anim="ninguna"))
        else:
            p.append(modelo("nature-kit/cactus-tall" if k % 2 else "nature-kit/cactus-short", (x, y, 0),
                            alto=rnd.uniform(1.3, 2.3), rumbo=rnd.uniform(0, 360), anim="ninguna"))
    return p


def _dunas(x0, y_cerca=-55):
    p = []
    for k in range(9):
        p.append(esfera((x0 - 150 + 38 * k + rnd.uniform(-8, 8), rnd.uniform(y_cerca - 70, y_cerca), -0.6),
                        (rnd.uniform(38, 70), rnd.uniform(22, 36), rnd.uniform(5, 11)), "desierto", "ninguna"))
    return p


def _noche(gid, x0, luna, y=-38.0):
    """Telón, suelo, estrellas y luna que estaban bajo tierra."""
    p = [cubo((x0, y, 80 - OFF), (520, 1, 320), "noche", "ninguna"),
         cubo((x0, y + 150, 0.045 - OFF), (520, 300, 0.05), "noche", "ninguna"),
         esfera((x0 + luna[0], y + 1.5, luna[1] - OFF), (5.6, 1.2, 5.6), "blanco", "ninguna"),
         esfera((x0 + luna[0] - 0.9, y + 2.1, luna[1] + 0.8 - OFF), (1.3, 0.3, 1.3), "concreto", "ninguna"),
         esfera((x0 + luna[0] + 1.0, y + 2.1, luna[1] - 0.9 - OFF), (0.9, 0.3, 0.9), "concreto", "ninguna")]
    for _ in range(70):
        e = rnd.uniform(0.22, 0.5)
        p.append(cubo((x0 + rnd.uniform(-48, 48), y + 0.6, rnd.uniform(5, 70) - OFF), (e, 0.1, e),
                      rnd.choice(("blanco", "blanco", "amarillo")), "ninguna", (0, 45, 0)))
    return grupo(gid, p, (x0, 0, -OFF))


# --- La obra alrededor de la torre (decorados A, B, C y D) ---------------------------------
Y_CAMINO, Y_VALLA = -14.5, -18.5


def _materiales(x, y):
    """Palés con sacos, barras de acero, tubos y montones de arena y grava."""
    p = []
    for k in range(2):
        p += [cubo((x + 1.5 * k, y, 0.12), (1.2, 1.2, 0.24), "madera", "ninguna"),
              cubo((x + 1.5 * k, y, 0.5), (1.0, 1.0, 0.5), "seco" if k else "concreto", "ninguna")]
    for k in range(5):
        p.append(cilindro((x - 2.4, y - 0.45 + 0.22 * k, 0.1), 0.07, 3.2, "naranja_osc", "ninguna", (0, 90, 0)))
    for dy, dz in ((-0.32, 0.3), (0.32, 0.3), (0, 0.84)):
        p.append(cilindro((x + 0.6, y + 1.9 + dy, dz), 0.3, 2.6, "acero", "ninguna", (0, 90, 0)))
    p += [esfera((x + 3.8, y + 0.5, 0), (2.8, 2.5, 1.6), "desierto", "ninguna"),
          esfera((x + 4.6, y - 1.7, 0), (2.1, 2.0, 1.1), "concreto", "ninguna")]
    return p


def _andamio(x, y):
    p = []
    for dx in (-1.2, 0, 1.2):
        for dy in (-0.4, 0.4):
            p.append(cilindro((x + dx, y + dy, 1.7), 0.05, 3.4, "acero", "ninguna"))
    for z in (1.1, 2.2, 3.3):
        p.append(cubo((x, y, z), (2.7, 0.95, 0.08), "madera", "ninguna"))
    return p


def _obra(x0, s, frente=True):
    """Solar de obra. s = lado de la grúa baja (+1 = izquierda de la pantalla); las casetas van al otro."""
    p = []
    # valla azul por detrás y a los lados (delante queda abierto hacia la cámara)
    for cx, cy, lx, ly in ((0, Y_VALLA, 50, 0.12), (25, Y_VALLA / 2 + 1, 0.12, -Y_VALLA + 2),
                           (-25, Y_VALLA / 2 + 1, 0.12, -Y_VALLA + 2)):
        p += [cubo((x0 + cx, cy, 0.55), (lx, ly, 1.1), "azul", "ninguna"),
              cubo((x0 + cx, cy, 1.15), (lx + 0.06, ly + 0.06, 0.12), "blanco", "ninguna")]
    # casetas: contenedores apilados de dos en dos
    for k, (cx, cy, r, pisos) in enumerate(((-s * 15, -9, 90, 2), (-s * 20, -3.5, 0, 2), (s * 20.5, -5, 0, 1),
                                            (-s * 10.2, -10.5, 90, 1))):
        for piso in range(pisos):
            p.append(modelo("city-kit-industrial/shipping-container-" + "abc"[(k + piso) % 3],
                            (x0 + cx, cy, 1.71 * piso), largo=4.0, rumbo=r, anim="ninguna"))
    p += _andamio(x0 - s * 15, -6.9)
    # depósito de agua, tanque, segunda grúa más baja y materiales
    p += [modelo("city-kit-industrial/water-tower", (x0 - s * 21, -13.5, 0), alto=6.5, anim="ninguna"),
          modelo("city-kit-industrial/detail-tank-large", (x0 + s * 12.5, -9.5, 0), largo=3.2, anim="ninguna")]
    p += _grua(x0 + s * 17, -12, 8.5, 5.5, 200 if s > 0 else -20)
    p += _materiales(x0 + s * 7.5 - 1, -11) + _materiales(x0 - s * 14 - 1, -13.2)
    if frente:
        p += _materiales(x0 + 16, 3.6)
        p += [modelo("city-kit-roads/construction-barrier", (x0 + 14.5 + 2.0 * k, 7.2, 0), largo=1.9, anim="ninguna")
              for k in range(3)]
    # obreros repartidos y dos que caminan (grupos and_<x0>_0 y _1)
    for dx, y, r in ((s * 9.5, -8.6, 30), (-s * 12.5, -6.4, 200), (s * 14.5, -4.0, 120), (-s * 17.5, -1.2, 60),
                     (s * 20, -9.5, 0), (-s * 8.5, -12.2, 90)):
        p += _obrero(x0 + dx, y, rumbo=r)
    for k, (dx, y) in enumerate(((s * 10.5, 2.6), (-s * 11, -3.6))):
        p += grupo(f"and_{int(x0)}_{k}", _obrero(x0 + dx, y, rumbo=90), (x0 + dx, y, 0))
    for k in range(7):                                  # conos y postes de luz
        p.append(_cono(x0 - 21 + 7 * k, Y_CAMINO + 2.2))
        p.append(modelo("city-kit-roads/electricity-pole", (x0 - 45 + 15 * k, Y_VALLA - 2.5, 0), alto=4.4,
                        anim="ninguna"))
    # la ciudad a lo lejos
    for k in range(5):
        p.append(modelo("city-kit-industrial/building-" + "ahpdk"[k], (x0 - 58 + 29 * k + rnd.uniform(-5, 5),
                                                                       rnd.uniform(-96, -82), 0),
                        largo=rnd.uniform(13, 19), rumbo=rnd.choice((0, 90, 180)), anim="ninguna"))
    for k in range(9):
        a, h = rnd.uniform(7, 12), rnd.uniform(10, 34)
        p.append(cubo((x0 - 90 + 22 * k + rnd.uniform(-6, 6), rnd.uniform(-155, -125), h / 2), (a, a, h),
                      rnd.choice(("concreto", "blanco", "vidrio", "acero")), "ninguna"))
    return p


def _camiones():
    """Camino de tierra por detrás de las obras, con camiones que no paran (grupo camiones)."""
    p = [cubo((350, Y_CAMINO, 0.02), (1400, 3.6, 0.04), "camino", "ninguna")]
    fila = []
    for k in range(30):
        x = -270 + 40 * k + rnd.uniform(-6, 6)
        fila.append(modelo("car-kit/" + ("truck", "truck-flat", "truck", "tractor-shovel")[k % 4],
                           (x, Y_CAMINO + (0.7 if k % 2 else -0.7), 0.04), largo=3.4 if k % 4 != 3 else 2.6,
                           rumbo=90, anim="ninguna"))
        for q in range(3):                              # polvo que levantan
            e = 0.9 - 0.22 * q
            fila.append(esfera((x - 2.4 - 0.9 * q, Y_CAMINO, 0.3 + 0.12 * q), (e, e, e * 0.8), "desierto",
                               "ninguna"))
    return p + grupo("camiones", fila, (0, 0, 0))


def _andar(x0, hacia):
    """Los dos obreros que caminan en ese decorado, durante una escena."""
    return [{"id": f"and_{int(x0)}_{k}", "t": 0.02, "durf": 0.95, "mover": (hacia * (4.5 if k == 0 else -3.5), 0, 0),
             "suave": "lineal"} for k in range(2)]


# --- Escenario ----------------------------------------------------------------------------
def _suelo():
    fondo = 600.0
    p = [   # decorado A: arena sobre roca, cortado en y = YC; delante, el foso
        cubo((XA, (YC - fondo) / 2, Z_ARENA / 2), (300, fondo + YC, -Z_ARENA), "desierto", "ninguna"),
        cubo((XA, (YC - fondo) / 2, (Z_ARENA - 30) / 2), (300, fondo + YC, 30 + Z_ARENA), "roca_b", "ninguna"),
        cubo((XA, YC + 150, Z_FOSO - 0.5), (300, 300, 1), "roca_b", "ninguna"),
        # el resto del mundo
        cubo((XA - 350, 0, -0.5), (400, 1200, 1), "desierto", "ninguna"),
        cubo((XA + 1050, 0, -0.5), (1800, 1200, 1), "desierto", "ninguna"),
    ]
    # vetas y piedras en la roca del corte
    for z, largo, x in ((-3.0, 26, -9), (-4.0, 30, 12), (-5.2, 44, -4), (-6.6, 36, 9), (-7.9, 50, -2)):
        p.append(cubo((XA + x, YC + 0.02, z), (largo, 0.1, 0.1), "veta", "ninguna"))
    for _ in range(26):
        e = rnd.uniform(0.22, 0.5)
        p.append(esfera((XA + rnd.uniform(-22, 22), YC, rnd.uniform(Z_FOSO + 0.5, Z_ARENA - 0.5)),
                        (e * 1.5, 0.3, e), "veta", "ninguna"))
    for _ in range(14):
        e = rnd.uniform(0.12, 0.2)
        p.append(esfera((XA + rnd.uniform(-22, 22), YC, rnd.uniform(Z_ARENA + 0.15, -0.2)),
                        (e, 0.2, e), "dorado", "ninguna"))
    for _ in range(9):
        e = rnd.uniform(0.8, 1.8)
        p.append(esfera((XA + rnd.uniform(-24, 24), YC + rnd.uniform(3, 16), Z_FOSO), (e * 1.4, e, e * 0.8),
                        "roca_b", "ninguna"))
    return p


def _decorado_a():
    p = _dunas(XA) + _desierto(XA, 12) + _obra(XA, -1, frente=False)
    p += _palmera(XA - 19, -15, 4.2) + _palmera(XA - 22.5, -17, 3.4) + _palmera(XA + 23, -20, 4.0)
    for s in (-1, 1):       # bultos de arena que saldrán a los lados de la base
        p += grupo(f"bulto_{'i' if s > 0 else 'd'}",
                   [esfera((XA + s * 6.4, 2.2, -1.25), (5.4, 5.6, 2.2), "desierto", "ninguna")],
                   (XA + s * 6.4, 2.2, -1.25))
    return p


def _decorado_b():
    p = _dunas(XB)
    p += [cubo((XB, 0, 0.12), (13, 13, 0.24), "hormigon", "ninguna")]          # la losa de cimentación
    p += _grua(XB - 9.5, -5, 12, 7, 200)
    p += [modelo("car-kit/truck", (XB + 10, 4.5, 0), largo=3.6, rumbo=60, anim="ninguna"),
          modelo("car-kit/tractor-shovel", (XB - 10.5, 5.5, 0), largo=2.8, rumbo=-70, anim="ninguna"),
          modelo("car-kit/truck-flat", (XB + 11.5, -4, 0), largo=3.8, rumbo=120, anim="ninguna"),
          *_obrero(XB + 7.6, 5.6, rumbo=40), *_obrero(XB - 7.4, 7.2, rumbo=-30), *_obrero(XB + 4.8, 7.4),
          modelo("city-kit-roads/construction-barrier", (XB + 2.6, 7.6, 0), largo=1.9, anim="ninguna"),
          modelo("city-kit-roads/construction-barrier", (XB - 2.6, 7.6, 0), largo=1.9, anim="ninguna")]
    for dx, y in ((6.9, 6.9), (-6.9, 6.9), (0, 7.5), (7.2, 0)):
        p.append(_cono(XB + dx, y))
    p += _desierto(XB, 8) + _obra(XB, 1)
    return p


def _decorado_c():
    p = _dunas(XC)
    t, _, _ = _torre(XC, 0, -45, "c", "hormigon", "hormigon", "hormigon", n_max=6, corona=False, aguja=False,
                     banda="seco")
    p += t
    p += _planta(XC, 0, -45, 5, ZT - 0.85, ZT - 0.1, "amarillo", "ninguna", 0.09)        # encofrado
    for i in range(3):      # armaduras que asoman
        ang = math.radians(45 + 120 * i)
        for r in (1.2, 2.2, 3.1):
            for lado in (-0.45, 0.45):
                x = XC + math.cos(ang) * r - math.sin(ang) * lado
                y = math.sin(ang) * r + math.cos(ang) * lado
                p.append(cilindro((x, y, ZT + 0.7), 0.035, 1.0, "naranja_osc", "ninguna"))
    p += _grua(XC + 7.5, -3.5, 13.5, 8, 168)
    # sol con rayos (gira)
    sx, sy, sz = SOL
    sol = [esfera(SOL, (6.4, 1.6, 6.4), "amarillo", "ninguna")]
    for g in range(0, 360, 45):
        a = math.radians(g)
        sol.append(cubo((sx + 4.5 * math.cos(a), sy, sz + 4.5 * math.sin(a)), (1.7, 0.4, 0.5), "amarillo", "ninguna",
                        (0, -g, 0)))
    p += grupo("sol_c", sol, SOL)
    # termómetro
    tx, ty = TERMO
    p += [cubo((tx, ty, 9.3), (1.7, 0.25, 7.6), "blanco", "ninguna"),
          esfera((tx, ty + 0.2, 6.3), (1.3, 0.5, 1.3), "rojo", "ninguna"),
          cubo((tx, ty + 0.2, 7.3), (0.42, 0.14, 1.6), "rojo", "ninguna")]
    for k in range(8):
        p.append(cubo((tx - 0.52, ty + 0.16, 7.2 + 0.72 * k), (0.42 if k % 2 == 0 else 0.26, 0.06, 0.08), "negro",
                      "ninguna"))
    # casetas, palés y un camión parado
    p += [cubo((XC + 9.5, 4.5, 0.6), (3.0, 1.4, 1.2), "blanco", "ninguna"),
          cubo((XC + 9.5, 4.5, 1.25), (3.2, 1.6, 0.12), "azul", "ninguna"),
          cubo((XC + 6.2, 6.5, 0.3), (1.2, 1.2, 0.6), "madera", "ninguna")]
    p += [modelo("car-kit/truck", (XC + 12.5, 8.0, 0), largo=3.6, rumbo=100, anim="ninguna"),
          modelo("car-kit/tractor-shovel", (XC + 8.6, 9.0, 0), largo=2.8, rumbo=200, anim="ninguna"),
          modelo("city-kit-industrial/detail-tank", (XC + 12.0, -1.5, 0), largo=3.0, rumbo=90, anim="ninguna"),
          modelo("city-kit-industrial/detail-tank", (XC + 12.0, 1.2, 0), largo=3.0, rumbo=90, anim="ninguna"),
          *_obrero(XC + 1.9, 1.9, ZT + 0.26, 150, 0.9), *_obrero(XC - 2.4, 0.7, ZT + 0.26, 30, 0.9),
          *_obrero(XC + 5.2, 6.4, rumbo=20), *_obrero(XC - 0.8, 8.0, rumbo=-20), *_obrero(XC + 10.6, 6.6, rumbo=70)]
    for dx, y in ((3.6, 7.0), (1.4, 7.6), (-8.6, 7.4), (6.8, 2.8)):
        p.append(_cono(XC + dx, y))
    for k in range(3):
        p.append(modelo("city-kit-roads/construction-fence", (XC + 6.0 + 2.3 * k, -6.5, 0), largo=2.3,
                        anim="ninguna"))
    p += _desierto(XC, 8) + _obra(XC, -1, frente=False)
    p += _noche("noche_c", XC, (-9.5, 26.0))
    return p


def _decorado_d():
    p = _dunas(XD)
    t, _, _ = _torre(XD, 0, -60, "d", "hormigon", "hormigon", "hormigon", corona=False, aguja=False,
                     banda="seco")
    p += t
    p += _planta(XD, 0, -60, 26, Z_ALAS - 0.95, Z_ALAS - 0.1, "amarillo", "ninguna", 0.09)   # encofrado
    p += _grua(XD + 0.6, -0.4, Z_ALAS + 4.2, 6, 160)
    # tubo de subida: tramo por el suelo y tramo vertical
    tx, ty = TUBO
    p += [segmento((BOMBA1[0] + 0.9, BOMBA1[1], 0.4), (tx, ty, 0.4), 0.15, "rojo", "ninguna"),
          cilindro((tx, ty, 15.25), 0.15, 30.5, "rojo", "ninguna")]
    for z in range(3, 30, 3):
        p.append(cubo((tx, ty - 0.12, z), (0.6, 0.3, 0.16), "negro", "ninguna"))
    # el hormigón que subirá (enterrado)
    p += grupo("flujo1", [cilindro((tx, ty, -8.0), 0.3, 15.2, "mojado", "ninguna")], (tx, ty, 0))
    p += grupo("flujo2", [cilindro((tx, ty, -8.4), 0.33, 15.9, "mojado", "ninguna")], (tx, ty, 0))
    # bomba normal
    bx, by = BOMBA1
    b = [cubo((bx, by, 0.75), (1.9, 1.2, 0.9), "naranja", "ninguna"),
         cubo((bx - 0.3, by, 1.4), (0.8, 0.8, 0.5), "acero", "ninguna"),
         cono((bx + 0.55, by, 1.5), 0.45, 0.6, "acero", "ninguna", (180, 0, 0)),
         cilindro((bx - 0.75, by, 1.5), 0.09, 0.9, "negro", "ninguna")]
    for dx in (-0.6, 0.6):
        b.append(cilindro((bx + dx, by, 0.3), 0.3, 1.4, "asfalto", "ninguna", (90, 0, 0)))
    p += grupo("bomba1", b, (bx, by, 0))
    # obra: casetas y camiones
    p += [cubo((XD + 9, 5, 0.6), (3.0, 1.4, 1.2), "blanco", "ninguna"),
          cubo((XD + 9, 5, 1.25), (3.2, 1.6, 0.12), "rojo", "ninguna"),
          modelo("car-kit/truck", (XD + 12.5, 2.5, 0), largo=3.6, rumbo=20, anim="ninguna"),
          modelo("car-kit/tractor-shovel", (XD + 6.2, 7.2, 0), largo=2.8, rumbo=210, anim="ninguna"),
          modelo("city-kit-industrial/detail-tank", (XD + 12.5, 7.5, 0), largo=3.0, rumbo=90, anim="ninguna"),
          *_obrero(XD - 4.6, 6.6, rumbo=20), *_obrero(XD - 9.6, 7.0, rumbo=-30), *_obrero(XD + 3.4, 5.6, rumbo=60)]
    for dx, y in ((-2.0, 4.2), (2.6, 3.8), (-3.0, 7.2), (-12.2, 6.4)):
        p.append(_cono(XD + dx, y))
    p += _desierto(XD, 8) + _obra(XD, 1)
    p += _hormigonera("hormi_d", XD - 13.5, 7.5)
    return p


EDIFICIOS = [  # (dx, y, ancho, fondo, alto, color)
    (-27, -10, 5, 5, 11, "blanco"), (-20, -22, 6, 5, 8, "vidrio"), (-14, -30, 5, 5, 13, "concreto"),
    (-33, -26, 6, 6, 16, "turquesa"), (-12, -14, 4, 4, 5, "blanco"), (-22, 0, 5, 4, 6, "concreto"),
    (13, -15, 4, 4, 6, "vidrio"), (20, -26, 6, 5, 12, "blanco"), (27, -12, 5, 5, 9, "concreto"),
    (34, -28, 6, 6, 17, "vidrio"), (22, -1, 5, 4, 5, "blanco"), (8, -32, 5, 5, 9, "turquesa"),
    (-5, -33, 5, 4, 7, "blanco"), (40, -8, 5, 5, 7, "blanco"), (-40, -6, 5, 5, 8, "vidrio"),
]


def _decorado_e():
    p = _dunas(XE, -75)
    for dx, y, a, f, h, c in EDIFICIOS:
        p += [cubo((XE + dx, y, h / 2), (a, f, h), c, "ninguna"),
              cubo((XE + dx, y, h + 0.15), (a * 0.7, f * 0.7, 0.3), "acero", "ninguna")]
    # lago, paseo, carretera con tráfico y palmeras
    p += [cubo((XE + 1, 15.5, 0.03), (34, 9, 0.06), "agua", "ninguna"),
          cubo((XE + 1, 15.5, 0.02), (35.2, 10.2, 0.04), "blanco", "ninguna"),
          cubo((XE, 8.2, 0.03), (240, 2.4, 0.06), "asfalto", "ninguna"),
          cubo((XE, 0, 0.03), (13.5, 12, 0.06), "concreto", "ninguna")]
    fila = []
    for k in range(34):
        if k % 7 == 3:
            fila.append(modelo("car-kit/truck", (XE - 60 + 11 * k, 8.7, 0.06), largo=2.3, rumbo=-90,
                               anim="ninguna"))
        else:
            coche = ("taxi", "sedan", "suv", "sedan-sports", "taxi", "suv-luxury")[k % 6]
            fila.append(modelo("car-kit/" + coche, (XE - 60 + 11 * k + rnd.uniform(-2, 2),
                                                    8.7 if k % 2 else 7.7, 0.06), largo=1.6, rumbo=-90,
                               anim="ninguna"))
    p += grupo("trafico", fila, (0, 0, 0))
    for dx in (-16, -11, -6, 6, 11, 16):
        p += _palmera(XE + dx, 10.3)
    for dx in (-21, -13.5, -3.5, 3.5, 13.5, 21):                        # farolas del paseo
        p.append(modelo("city-kit-roads/light-curved", (XE + dx, 6.6, 0), alto=2.5, rumbo=180, anim="ninguna"))
    for dx, y in ((-9.5, 3.5), (9.5, 3.5), (-8, -4), (8.5, -4.5)):
        p += _palmera(XE + dx, y, 2.2)
    p += _noche("noche_e", XE, (13.0, 37.0))
    return p


def _nubes():
    p = []
    for x0 in (XA, XB, XC, XD, XE):
        p += (nube((x0 - 30, -62, 38), 2.4) + nube((x0 + 12, -70, 47), 2.8) + nube((x0 + 44, -58, 30), 2.0)
              + nube((x0 - 66, -66, 26), 2.4) + nube((x0 + 80, -64, 42), 2.6))
    return grupo("nubes", p, (0, 0, 0))


TORRE_A, G_A, _ = _torre(XA, 0, -48, "a", anim="crecer", t=lambda z: 0.01 + 0.26 * z / Z_PUNTA)
C_A = Cuerpo((XA, 0, 0), NIV, {g: v for g, v in G_A.items() if g not in ("a_9", "a_aguja")})

ESCENARIO = (_suelo() + _decorado_a() + _decorado_b() + _decorado_c() + _decorado_d() + _decorado_e()
             + _camiones() + _nubes())


# --- Escena 1A: sin cimientos ------------------------------------------------------------
ALTO_CAE = 70.0


def _acc_hunde():
    a = [{"id": g, "t": 0.0, "dur": 0.0, "mover": (0, 0, 500)} for g in ("a_9", "a_aguja")]
    a += [{"id": f"a_{k}", "t": 0.0, "dur": 0.0, "mover": (0, 0, ALTO_CAE)} for k in range(3, 9)]
    for k in range(3, 9):
        a.append({"id": f"a_{k}", "t": 0.1 + 0.05 * (k - 3), "durf": 0.048, "mover": (0, 0, -ALTO_CAE),
                  "suave": "acelera", "sonido": "golpe", "sonido_en": 1.0})
    a += C_A.a(0.635, 0.13, incl=-4.5, hundir=1.0, suave="acelera", sonido="crash")
    a += C_A.a(0.775, 0.07, incl=-3.6, hundir=1.05)
    a += C_A.a(0.855, 0.1, incl=-6.0, hundir=1.3)
    for g, s in (("bulto_i", 1), ("bulto_d", -1)):
        a.append({"id": g, "t": 0.65, "durf": 0.14, "mover": (s * 0.4, 0, 1.15), "suave": "frena"})
        a.append({"id": g, "t": 0.86, "durf": 0.1, "mover": (s * 0.2, 0, 0.3)})
    return a


# --- Escena 1B: pilotes y losa -------------------------------------------------------------
def _cimientos():
    p = []
    for k, x in enumerate(PILOTES):
        p.append(cilindro((XA + x, YC, -2.2), 0.2, 3.3, "concreto", "caer", altura_caida=6.5,
                          t=0.1 + 0.022 * k, mudo=k % 2 == 1))
    p.append(cubo((XA, YC - 4.2, -0.28), (11.6, 8.8, 0.6), "concreto", "crecer", t=0.5))
    p.append(cubo((XA, YC + 0.14, -0.28), (11.6, 0.12, 0.6), "blanco", "crecer", t=0.5, mudo=True))
    roz = []
    for k, x in enumerate(PILOTES):
        if k % 2:
            continue
        for s in (-1, 1):
            for q, z in enumerate((-1.3, -2.2, -3.1)):
                roz.append(cono((XA + x + s * 0.36, YC + 0.2, z), 0.13, 0.42, "amarillo", "aparecer",
                                t=0.74 + 0.012 * q + 0.006 * k, mudo=not (s == 1 and k % 4 == 0 and q == 0)))
    p += grupo("roz", roz, (XA, YC, -2.2))
    return p


def _acc_cimientos():
    a = C_A.a(0.0, 0.07, incl=0, hundir=0)
    for g, s in (("bulto_i", 1), ("bulto_d", -1)):
        a.append({"id": g, "t": 0.0, "durf": 0.07, "mover": (-s * 0.6, 0, -1.45)})
    for q in range(3):
        a.append({"id": "roz", "t": 0.84 + 0.05 * q, "durf": 0.025, "mover": (0, 0, 0.22), "suave": "frena"})
        a.append({"id": "roz", "t": 0.866 + 0.05 * q, "durf": 0.022, "mover": (0, 0, -0.22)})
    return a


# --- Escenas 2A y 2B: el núcleo y las alas ----------------------------------------------------
N_TUBO, H_TUBO = 10, 3.0
G_B = {f"b_{k}": (XB, 0, H_TUBO * k) for k in range(N_TUBO)}
C_B = Cuerpo((XB, 0, 0), [H_TUBO * k for k in range(N_TUBO + 1)], dict(G_B, b_alas=(XB, 0, 0)))
VIENTO_Z = (5.5, 10.5, 15.5, 20.5, 25.5)


def _tubo():
    p = []
    for k in range(N_TUBO):
        p += grupo(f"b_{k}", _hex(XB, 0, H_TUBO * k, H_TUBO * (k + 1), A_NUC, "hormigon", "crecer", 30,
                                  t=0.02 + 0.027 * k)
                   + _hex(XB, 0, H_TUBO * (k + 1) - 0.16, H_TUBO * (k + 1), A_NUC + 0.05, "seco", "crecer", 30,
                          t=0.02 + 0.027 * k, mudo=True), G_B[f"b_{k}"])
    for q, z in enumerate(VIENTO_Z):
        p += _flecha(f"v{q}", (XB + 19.0 + 0.8 * (q % 2), 0.3, z), 0.27)
    return p


def _acc_tubo():
    a = []
    for q in range(5):
        a.append({"id": f"v{q}", "t": 0.3 + 0.012 * q, "durf": 0.17, "mover": (-13.0 - 0.8 * (q % 2), 0, 0),
                  "suave": "frena"})
        a.append({"id": f"v{q}", "t": 0.53, "durf": 0.09, "mover": (-1.6 - 0.9 * q, 0, 0)})
    a += C_B.a(0.5, 0.13, curva=-4.3, sonido="crash", sonido_en=0.6)
    for t, c in ((0.64, -3.3), (0.72, -4.5), (0.8, -3.8), (0.88, -4.3)):
        a += C_B.a(t, 0.075, curva=c)
        for q in range(5):
            a.append({"id": f"v{q}", "t": t, "durf": 0.075, "mover": (0.5 if c > -4 else -0.5, 0, 0)})
    return a


def _alas_b():
    p = []
    for i, ang in enumerate((90, 210, 330)):
        ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        m = A_NUC + (R0 - A_NUC) / 2
        t = 0.08 + 0.1 * i
        p.append(cubo((XB + ca * m, sa * m, Z_ALAS / 2 + 0.07), (Z_ALAS - 0.14, W, R0 - A_NUC), "hormigon",
                      "crecer", (0, 90, ang), t=t))
        for q in range(10):                             # cantos de forjado: crecen con el ala
            p.append(cubo((XB + ca * (m + 0.02), sa * (m + 0.02), Z_ALAS - 0.08 - 3.0 * q),
                          (0.16, W + 0.06, R0 - A_NUC + 0.04), "seco", "crecer", (0, 90, ang), t=t, mudo=True))
    return grupo("b_alas", p, (XB, 0, 0))


def _acc_alas():
    a = C_B.a(0.0, 0.08, curva=0)
    for q in range(5):
        a.append({"id": f"v{q}", "t": 0.0, "durf": 0.08, "mover": (17.6 + 0.9 * q, 0, 0)})
        # el viento vuelve y empuja en oleadas: llega, rebota un poco y vuelve a empujar
        a.append({"id": f"v{q}", "t": 0.4 + 0.012 * q, "durf": 0.13, "mover": (-10.4 - 0.8 * (q % 2), 0, 0),
                  "suave": "frena", **({"sonido": "golpe", "sonido_en": 1.0} if q == 0 else {})})
        for w in range(4):
            a.append({"id": f"v{q}", "t": 0.6 + 0.1 * w, "durf": 0.045, "mover": (1.5, 0, 0)})
            a.append({"id": f"v{q}", "t": 0.65 + 0.1 * w, "durf": 0.045, "mover": (-1.5, 0, 0), "suave": "acelera",
                      **({"sonido": "golpe", "sonido_en": 1.0} if q == 0 else {})})
    for w in range(4):                                  # la torre apenas tiembla con cada empujón
        a += C_B.a(0.7 + 0.1 * w, 0.03, incl=-0.5)
        a += C_B.a(0.735 + 0.1 * w, 0.045, incl=0.0)
    return a


# --- Escenas 3A y 3B: el calor y la noche -------------------------------------------------------
GIRO_C = -45


def _losa_calor():
    p = _planta(XC, 0, GIRO_C, 5, ZT, ZT + 0.26, "mojado", "crecer", 0.12, t=0.04)
    tx, ty = TERMO
    alto = [cubo((tx, ty + 0.2, 8.1 + 1.45 / 2 + 1.45 * q), (0.42, 0.14, 1.45), "rojo", "crecer",
                 t=0.3 + 0.085 * q) for q in range(3)]
    p += grupo("termo_alto", alto, (tx, ty + 0.2, 8.1))
    seco, grietas = [], []
    for i in range(3):
        ang = 45 + 120 * i
        ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        r_max = _alcance(_j(5, i)) - 0.5
        for q, r in enumerate((1.6, 2.5, 3.3)):
            if r > r_max:
                continue
            lado = rnd.uniform(-0.25, 0.25)
            seco.append(cubo((XC + ca * r - sa * lado, sa * r + ca * lado, ZT + 0.27),
                             (rnd.uniform(0.7, 1.0), rnd.uniform(0.7, 1.1), 0.05), "seco", "aparecer",
                             (0, 0, ang + rnd.uniform(-20, 20)), t=0.5 + 0.03 * q + 0.02 * i, mudo=q > 0))
        pts, r = [], 0.3
        while r < r_max + 0.3:
            lado = 0.42 * (1 if len(pts) % 2 else -1) * rnd.uniform(0.5, 1.0)
            pts.append((XC + ca * r - sa * lado, sa * r + ca * lado, ZT + 0.33))
            r += rnd.uniform(0.5, 0.8)
        grietas += cadena(pts, 0.055, "negro", "aparecer", t=0.7 + 0.03 * i, mudo=True)
    seco.append(cubo((XC, 0, ZT + 0.27), (1.5, 1.3, 0.05), "seco", "aparecer", (0, 0, 20), t=0.56, mudo=True))
    p += grupo("seco", seco, (XC, 0, ZT + 0.2)) + grupo("grietas", grietas, (XC, 0, ZT + 0.2))
    return p


def _noche_obra():
    hx, hy = HORMI
    p = _hormigonera("hormi_c", hx - 24, hy, t=0.0)
    # focos de obra
    for x, y in ((XC + 6.6, 4.4), (XC + 0.6, 8.6)):
        p += [modelo("city-kit-roads/construction-light", (x, y, 0), alto=2.4, anim="aparecer", t=0.1,
                     mudo=x < XC + 1),
              esfera((x, y, 2.5), 0.42, "amarillo", "aparecer", t=0.13, mudo=True)]
    p += [cubo((XC + 7.5 - 3.0, -3.5 + 0.6, 13.3), (0.9, 0.4, 0.4), "amarillo", "aparecer", t=0.12, mudo=True)]
    # hielo que cae al tambor
    hielo = []
    for q in range(7):
        hielo.append(cubo((hx - 0.5 + rnd.uniform(-0.9, 0.7), hy + rnd.uniform(-0.3, 0.3), 3.0 + 0.36 * (q // 3)),
                          (0.44, 0.44, 0.44), "vidrio" if q % 2 else "blanco", "caer", altura_caida=7,
                          rot=(0, 0, rnd.uniform(0, 60)), t=0.37 + 0.03 * q, mudo=q % 2 == 1))
    p += grupo("hielo", hielo, (hx - 0.5, hy, 2.6))
    # la manguera sube y la losa sale lisa
    p += [segmento((hx + 0.3, hy - 0.4, 2.8), (XC - 1.8, 1.5, ZT + 2.5), 0.13, "rojo", "crecer", t=0.56),
          segmento((XC - 1.8, 1.5, ZT + 2.5), (XC - 1.2, 0.8, ZT + 0.6), 0.13, "rojo", "crecer", t=0.62,
                   mudo=True)]
    p += _planta(XC, 0, GIRO_C, 5, ZT + 0.2, ZT + 0.42, "hormigon", "crecer", 0.14, t=0.68)
    tx, ty = TERMO
    p += [cubo((tx, ty + 0.24, 8.1 + 0.9), (0.44, 0.14, 1.8), "azul", "crecer", t=0.72, mudo=True),
          cubo((tx, ty + 0.24, 7.3), (0.46, 0.16, 1.62), "azul", "aparecer", t=0.72, mudo=True),
          esfera((tx, ty + 0.24, 6.3), (1.34, 0.52, 1.34), "azul", "aparecer", t=0.72, mudo=True)]
    return p


def _acc_noche_obra():
    hx, hy = HORMI
    a = [{"id": "noche_c", "t": 0.0, "durf": 0.09, "mover": (0, 0, OFF), "suave": "frena"},
         {"id": "sol_c", "t": 0.0, "durf": 0.08, "mover": (0, 0, -70), "suave": "acelera"},
         {"id": "termo_alto", "t": 0.66, "durf": 0.05, "quitar": True},
         {"id": "seco", "t": 0.6, "durf": 0.04, "quitar": True},
         {"id": "grietas", "t": 0.6, "durf": 0.04, "quitar": True},
         {"id": "hielo", "t": 0.62, "durf": 0.05, "quitar": True, "sonido": "splash"}]
    for g in ("hormi_c", "hormi_c_t"):
        a.append({"id": g, "t": 0.07, "durf": 0.22, "mover": (24, 0, 0), "suave": "frena"})
    a.append({"id": "hormi_c_t", "t": 0.3, "hasta_fin": True, "girar": (360 * 30, 0, 0)})
    return a


# --- Escenas 4A y 4B: la bomba ------------------------------------------------------------------
Z_ATASCO = 15.0
Z_CAMA = 1.25                    # altura de la caja del camión plataforma


def _humo():
    bx, by = BOMBA1
    h = []
    for q in range(6):
        e = rnd.uniform(0.7, 1.2)
        h.append(esfera((bx - 0.75 + rnd.uniform(-0.5, 0.5), by + rnd.uniform(-0.3, 0.3), 2.3 + 0.75 * q),
                        (e, e, e), "asfalto" if q % 2 else "acero", "aparecer", t=0.66 + 0.04 * q, mudo=q % 2 == 1))
    return grupo("humo", h, (bx - 0.75, by, 2.0))


def _acc_atasco():
    a = [{"id": "noche_c", "t": 0.0, "dur": 0.0, "mover": (0, 0, -OFF)},      # se guarda el telón de la noche
         {"id": "flujo1", "t": 0.2, "durf": 0.36, "mover": (0, 0, Z_ATASCO + 0.3), "suave": "frena",
          "sonido": "subida"},
         {"id": "humo", "t": 0.66, "durf": 0.33, "mover": (0, 0, 2.6)}]
    for q in range(12):
        s = 1 if q % 2 == 0 else -1
        a.append({"id": "bomba1", "t": 0.58 + 0.034 * q, "durf": 0.03, "mover": (0.22 * s, 0, 0.12 * s),
                  "girar": (0, 5 * s, 0), "suave": "lineal", **({"sonido": "golpe"} if q % 3 == 0 else {})})
        a.append({"id": "flujo1", "t": 0.6 + 0.034 * q, "durf": 0.03, "mover": (0, 0, 0.18 * s)})
    return a


def _bomba_grande():
    bx, by = BOMBA2
    x = bx - 34          # entra desde la derecha de la pantalla
    m = {"t": 0.0, "mudo": True}
    zc = Z_CAMA                                     # la bomba va sobre la caja de un camión plataforma
    p = [modelo("car-kit/truck-flat", (x, by, 0), largo=5.8, rumbo=90, anim="aparecer", **m),
         cubo((x - 1.5, by, zc + 0.85), (3.0, 1.5, 1.7), "rojo", "aparecer", **m),
         cubo((x - 1.5, by, zc + 1.77), (3.2, 1.7, 0.16), "blanco", "aparecer", **m),
         cilindro((x - 3.0, by - 0.4, zc + 0.4), 0.28, 1.5, "acero", "aparecer", (0, 90, 0), **m),
         cilindro((x - 3.0, by + 0.4, zc + 0.4), 0.28, 1.5, "acero", "aparecer", (0, 90, 0), **m),
         cilindro((x - 0.6, by - 0.4, zc + 2.4), 0.13, 1.2, "negro", "aparecer", **m),
         cono((x - 3.3, by, zc + 1.3), 0.55, 0.75, "acero", "aparecer", (180, 0, 0), **m)]
    p = grupo("bomba2", p, (x, by, 0))
    # manguera de la bomba al tubo, y la losa de arriba
    p += [segmento((bx - 3.2, by - 0.5, Z_CAMA + 0.4), (BOMBA1[0] + 0.9, BOMBA1[1], 0.4), 0.17, "rojo", "crecer", t=0.33)]
    p += _planta(XD, 0, -60, 26, Z_ALAS, Z_ALAS + 0.3, "mojado", "crecer", 0.1, t=0.68)
    tx, ty = TUBO                                   # el hormigón rebosa arriba
    for q, (dx, dy, e) in enumerate(((0, -0.5, 2.0), (0.9, 0.1, 1.1), (-0.9, 0.0, 1.2), (0.3, 0.5, 0.9))):
        p.append(esfera((tx + dx, ty + dy, Z_ALAS + 0.45), (e, e, e * 0.5), "mojado", "aparecer",
                        t=0.66 + 0.02 * q, mudo=True))
    return p


def _acc_bomba_grande():
    a = [{"id": "bomba1", "t": 0.0, "dur": 0.0, "quitar": True},
         {"id": "humo", "t": 0.0, "dur": 0.0, "quitar": True},
         {"id": "bomba2", "t": 0.03, "durf": 0.25, "mover": (34, 0, 0), "suave": "frena"},
         {"id": "flujo2", "t": 0.5, "durf": 0.16, "mover": (0, 0, Z_ALAS + 0.5 + 16.35 - 15.9), "suave": "acelera",
          "sonido": "subida"}]
    for q in range(10):
        s = 1 if q % 2 == 0 else -1
        a.append({"id": "bomba2", "t": 0.42 + 0.03 * q, "durf": 0.027, "mover": (0, 0, 0.07 * s),
                  "suave": "lineal"})
    return a


# --- Escenas 5A y 5B: los remolinos ---------------------------------------------------------------
GIRO_E = -48
TORRE_E, G_E, SOBRANTES = _torre(XE, 0, GIRO_E, "e", anim="crecer", t=lambda z: 0.01 + 0.2 * z / Z_ALAS,
                                 corona=False, aguja=False, sobrantes=True)
C_E = Cuerpo((XE, 0, 0), NIV, G_E)
C_E2 = Cuerpo((XE, 0, 0), NIV_TODO, dict({g: v for g, v in G_E.items() if "_s" not in g},
                                         e_9=(XE, 0, Z_ALAS)))
PULSOS = [(0.41 + 0.094 * q, 0.086, 1 if q % 2 == 0 else -1, c)
          for q, c in enumerate((0.3, 0.55, 0.8, 1.0, 1.2, 1.35))]
REM_Z = (9.0, 17.5, 26.0)


def _recta():
    p = list(TORRE_E)
    p += _rachas("r5_", XE, 10, 0.24, 0.9)
    for q, (t, _, s, _) in enumerate(PULSOS):
        for h, z in enumerate(REM_Z):
            p += _espiral(f"rem_{q}_{h}", (XE + s * REM_X, -0.5, z), 2.3, t, mano=s)
    return p


def _acc_recta():
    a = _acc_rachas("r5_", 10, 0.24, 0.9)
    for q, (t, d, s, c) in enumerate(PULSOS):
        for h in range(3):
            a += _acc_espiral(f"rem_{q}_{h}", t, d, (s * 2.2, 0, 0), s * 420,
                              "subida" if h == 0 else None)
        a += C_E.a(t, d, curva=-s * c)
    return a


def _escalones():
    p = []
    for q, (z0, z1, a) in enumerate(CORONA):
        p += grupo("e_9", _hex(XE, 0, z0, z1, a, "cristal", "crecer", (90 + GIRO_E) % 60, t=0.56 + 0.035 * q),
                   (XE, 0, Z_ALAS))
    for q in range(8):
        s = rnd.choice((-1, 1))
        p += _espiral(f"chico_{q}", (XE + s * rnd.uniform(4.2, 7.5), -0.5, rnd.uniform(6, 31)),
                      rnd.uniform(1.0, 1.5), 0.6 + 0.045 * q + rnd.uniform(0, 0.02), mano=s, grosor=0.15)
    return p


def _acc_escalones():
    a = C_E.a(0.0, 0.07, curva=0)
    n = len(SOBRANTES)
    for q, g in enumerate(SOBRANTES):
        a.append({"id": g, "t": 0.09 + 0.46 * q / n, "durf": 0.04, "quitar": True,
                  **({"sonido": "pop"} if q % 2 == 0 else {})})
    for q in range(8):
        t = _escalones_t[q]
        a += _acc_espiral(f"chico_{q}", t, 0.07, (rnd.uniform(-1, 1), 0, rnd.uniform(-0.6, 0.6)),
                          rnd.choice((-1, 1)) * 300)
    return a


ESCALONES = _escalones()
_escalones_t = {}
for _p in ESCALONES:
    if _p.get("id", "").startswith("chico_"):
        _escalones_t[int(_p["id"].split("_")[1])] = _p["t"]


# --- Escena 6: prueba final y aguja ------------------------------------------------------------------
LARGO_AGUJA = Z_PUNTA - Z_AG


def _prueba():
    p = _rachas("r6_", XE, 9, 0.03, 0.44)
    for q in range(6):
        s = 1 if q % 2 == 0 else -1
        p += _espiral(f"fin_{q}", (XE + s * rnd.uniform(4.0, 7.0), -0.5, rnd.uniform(8, 30)),
                      rnd.uniform(1.0, 1.4), 0.1 + 0.06 * q, mano=s, grosor=0.15)
    p += grupo("e_aguja", _aguja(XE, 0, LARGO_AGUJA, "aparecer", t=0.5, mudo=True), (XE, 0, Z_AG))
    return p


def _acc_prueba():
    a = _acc_rachas("r6_", 9, 0.03, 0.44)
    for q in range(6):
        a += _acc_espiral(f"fin_{q}", 0.1 + 0.06 * q, 0.07, (rnd.uniform(-1, 1), 0, rnd.uniform(-0.5, 0.5)),
                          (1 if q % 2 else -1) * 300)
    for t, c in ((0.12, 0.09), (0.2, -0.09), (0.28, 0.07), (0.36, -0.05), (0.44, 0.0)):
        a += C_E2.a(t, 0.075, curva=c)
    for q in range(4):
        a.append({"id": "e_aguja", "t": 0.6 + 0.07 * q, "durf": 0.04, "mover": (0, 0, LARGO_AGUJA / 4),
                  "suave": "frena", "sonido": "subida"})
    return a


# --- Escena 7: de noche ---------------------------------------------------------------------------------
def _luces():
    p = []
    for n in range(N_RET):
        z = ZP + n * DZ
        for dz in (0.3, 0.78):
            p += _planta(XE, 0, GIRO_E, n, z + dz - 0.07, z + dz + 0.07, "amarillo", "aparecer", 0.075,
                         t=0.02 + 0.3 * z / Z_ALAS, mudo=not (n % 5 == 0 and dz < 0.5))
    for q, (z0, z1, a) in enumerate(CORONA):
        for f in (0.3, 0.7):
            z = z0 + (z1 - z0) * f
            p += _hex(XE, 0, z - 0.06, z + 0.06, a + 0.03, "amarillo", "aparecer", (90 + GIRO_E) % 60,
                      t=0.33 + 0.02 * q, mudo=True)
    p.append(esfera((XE, 0, Z_PUNTA + 0.1), 0.5, "rojo", "aparecer", t=0.4))
    for dx, y, a, f, h, c in EDIFICIOS:            # ventanas de la ciudad
        for z in [1.2 + 1.5 * k for k in range(int((h - 1) / 1.5))]:
            if rnd.random() < 0.75:
                p.append(cubo((XE + dx, y + f / 2 + 0.03, z), (a * 0.8, 0.06, 0.4), "amarillo", "aparecer",
                              t=0.05 + 0.3 * rnd.random(), mudo=True))
    for k in range(9):                              # la fuente del lago
        h = 2.2 + 2.6 * math.sin(math.pi * k / 8)
        p.append(cilindro((XE - 9 + 2.5 * k, 15.5, h / 2), 0.14, h, "blanco", "crecer", t=0.2 + 0.03 * k,
                          mudo=k % 3 != 0))
    return p


# --- Guion ---------------------------------------------------------------------------------------------
ESCENAS = [
    {   # 0 — gancho: la torre crece sobre el corte del suelo
        "es": "¿Cómo levantas una torre de ochocientos veintiocho metros en pleno desierto, sobre arena "
              "y roca blanda?",
        "camara": {"centro": (XA, 2, 25), "distancia": 52, "altura": 3, "angulo": 76},
        "camara_fin": {"centro": (XA, 2, 26), "distancia": 52, "altura": 2, "angulo": 98},
        "piezas": TORRE_A,
        "acciones": [
            {"id": "nubes", "t": 0.0, "hasta_fin": True, "velocidad": (-0.7, 0, 0)},
            {"id": "trafico", "t": 0.0, "hasta_fin": True, "velocidad": (-2.6, 0, 0)},
            {"id": "camiones", "t": 0.0, "hasta_fin": True, "velocidad": (2.4, 0, 0)},
        ],
        "etiquetas": [
            {"es": "828 M", "pos": (XA, 0, Z_PUNTA), "t": (0.3, 0.66), "alto": 3.4},
            {"es": "ARENA", "pos": (XA + 9.5, YC, -0.9), "t": (0.66, 1.0)},
            {"es": "ROCA BLANDA", "pos": (XA - 8.5, YC, -3.6), "t": (0.74, 1.0)},
        ],
    },
    {   # 1A — sin cimientos: se hunde y se ladea
        "es": "Apoyas la torre en la arena. ¿Y si cargas ciento sesenta y tres pisos encima? Se hunde y "
              "se ladea.",
        "camara": {"centro": (XA, 2, 18), "distancia": 44, "altura": 2, "angulo": 101},
        "camara_fin": {"centro": (XA - 1, 2, 18), "distancia": 42, "altura": 2, "angulo": 91},
        "corte": True,
        "acciones": _acc_hunde(),
        "avisos": [{"es": "¡SE HUNDE!", "t": (0.68, 0.97)}],
        "etiquetas": [{"es": "163 PISOS", "pos": (XA, 1, Z_ALAS), "t": (0.41, 0.64), "alto": 3.3}],
    },
    {   # 1B — pilotes de rozamiento bajo una losa
        "es": "Entonces clavas casi doscientos pilotes de casi cincuenta metros bajo una losa gruesa: el "
              "suelo los agarra por rozamiento.",
        "camara": {"centro": (XA, YC, -3.4), "distancia": 15, "altura": 1, "angulo": 85},
        "camara_fin": {"centro": (XA, YC, -3.3), "distancia": 14, "altura": 1, "angulo": 94},
        "corte": True,
        "piezas": _cimientos(),
        "acciones": _acc_cimientos(),
        "etiquetas": [
            {"es": "PILOTES", "pos": (XA + PILOTES[1], YC + 0.2, -1.4), "t": (0.2, 0.48)},
            {"es": "~50 M", "pos": (XA + PILOTES[7], YC + 0.2, -2.6), "t": (0.36, 0.6)},
            {"es": "LOSA 3,7 M", "pos": (XA + 3.6, YC + 0.2, -0.25), "t": (0.56, 0.8)},
            {"es": "ROZAMIENTO", "pos": (XA + PILOTES[4] - 0.36, YC + 0.3, -1.3), "t": (0.78, 1.0)},
        ],
    },
    {   # 2A — el núcleo solo se dobla con el viento
        "es": "Subes un tubo de hormigón en el centro. ¿Y si el viento lo empuja de lado? Se dobla como "
              "una caña.",
        "camara": {"centro": (XB - 2, 0, 17), "distancia": 41, "altura": 3, "angulo": 96},
        "camara_fin": {"centro": (XB - 4.5, 0, 17), "distancia": 39, "altura": 3, "angulo": 88},
        "corte": True,
        "piezas": _tubo(),
        "acciones": _acc_tubo(),
        "avisos": [{"es": "¡SE DOBLA!", "t": (0.66, 0.97)}],
        "etiquetas": [{"es": "VIENTO", "pos": (XB + 5.0, 0.3, 21.2), "t": (0.36, 0.62)}],
    },
    {   # 2B — tres alas en Y: núcleo con contrafuertes
        "es": "Entonces le añades tres alas en Y que lo apuntalan: núcleo con contrafuertes.",
        "camara": {"centro": (XB, 0.6, Z_ALAS), "distancia": 1.5, "altura": 12, "angulo": 90},
        "camara_fin": {"centro": (XB, 0.6, 28.5), "distancia": 8, "altura": 12.5, "angulo": 83},
        "piezas": _alas_b(),
        "acciones": _acc_alas(),
        "etiquetas": [
            {"es": "NÚCLEO HEXAGONAL", "pos": (XB, 0, Z_ALAS + 0.1), "t": (0.1, 0.38), "alto": 1.3, "tam": 0.6},
            {"es": "CONTRAFUERTES", "pos": (XB - 2.6, -1.5, Z_ALAS + 0.1), "t": (0.4, 0.66), "alto": 1.3, "tam": 0.6},
            {"es": "PLANTA EN Y", "pos": (XB, 2.5, Z_ALAS + 0.1), "t": (0.68, 1.0), "alto": 1.3, "tam": 0.6},
        ],
    },
    {   # 3A — hormigón a mediodía: fragua rápido y se agrieta
        "es": "Viertes el hormigón a mediodía. ¿Y si hace más de cuarenta grados? Fragua demasiado rápido "
              "y se agrieta.",
        "camara": {"centro": (XC - 1.5, 0, 7.2), "distancia": 18, "altura": 6, "angulo": 80},
        "camara_fin": {"centro": (XC - 1.7, 0, 7.0), "distancia": 16.5, "altura": 6.5, "angulo": 89},
        "corte": True,
        "piezas": _losa_calor(),
        "acciones": [{"id": "sol_c", "t": 0.0, "durf": 0.99, "girar": (0, 200, 0), "suave": "lineal"}],
        "avisos": [{"es": "¡SE AGRIETA!", "t": (0.72, 0.97)}],
        "etiquetas": [{"es": "+40 °C", "pos": (TERMO[0], TERMO[1] + 0.3, 12.6), "t": (0.36, 0.68), "alto": 1.6}],
        "sonidos": [{"tipo": "crash", "t": 0.71}],
    },
    {   # 3B — de noche y con hielo
        "es": "Entonces lo viertes de noche, con hielo en la mezcla: llega a veintiocho grados.",
        "camara": {"centro": (XC - 2.3, 1, 5.2), "distancia": 20, "altura": 5, "angulo": 96},
        "camara_fin": {"centro": (XC - 2.7, 1, 5.4), "distancia": 18.5, "altura": 5, "angulo": 86},
        "piezas": _noche_obra(),
        "acciones": _acc_noche_obra(),
        "etiquetas": [
            {"es": "VERTIDO NOCTURNO", "pos": (XC + 1.0, 0.5, ZT + 0.4), "t": (0.1, 0.36)},
            {"es": "HIELO", "pos": (HORMI[0] - 0.5, HORMI[1], 3.6), "t": (0.38, 0.64)},
            {"es": "28 °C", "pos": (TERMO[0], TERMO[1] + 0.3, 10.0), "t": (0.74, 1.0), "alto": 2.2},
        ],
    },
    {   # 4A — la bomba normal no llega
        "es": "Lo subes con una bomba normal. ¿Y si tiene que llegar a seiscientos metros? Le falta "
              "fuerza y el hormigón se atasca.",
        "camara": {"centro": (XD - 2.0, 1, 9), "distancia": 28, "altura": 2, "angulo": 98},
        "camara_fin": {"centro": (XD - 1.0, 0, 13.5), "distancia": 36, "altura": 3, "angulo": 88},
        "corte": True,
        "piezas": _humo(),
        "acciones": _acc_atasco(),
        "avisos": [{"es": "¡SE ATASCA!", "t": (0.7, 0.97)}],
        "etiquetas": [{"es": "600 M", "pos": (XD, 2.4, Z_ALAS), "t": (0.4, 0.68), "alto": 2.5}],
    },
    {   # 4B — bomba de altísima presión: 606 m
        "es": "Entonces pones una bomba de altísima presión: récord mundial, seiscientos seis metros.",
        "camara": {"centro": (XD - 5.0, 2, 5.0), "distancia": 21, "altura": 2, "angulo": 80},
        "camara_fin": {"centro": (XD - 0.5, 0, 20), "distancia": 31, "altura": 2, "angulo": 93},
        "corte": True,
        "piezas": _bomba_grande(),
        "acciones": _acc_bomba_grande(),
        "etiquetas": [
            {"es": "BOMBA DE ALTA PRESIÓN", "pos": (BOMBA2[0] - 1.5, BOMBA2[1], Z_CAMA + 1.9), "t": (0.24, 0.46), "alto": 10.5, "tam": 1.15},
            {"es": "RÉCORD: 606 M", "pos": (XD, 2.4, Z_ALAS + 0.5), "t": (0.7, 1.0), "alto": 3.0},
        ],
        "sonidos": [{"tipo": "splash", "t": 0.67}],
    },
    {   # 5A — igual de ancha hasta arriba: remolinos por turnos
        "es": "La subes igual de ancha hasta arriba. ¿Y si sopla viento fuerte? Se forman remolinos a "
              "cada lado, por turnos, y la torre se mece.",
        "camara": {"centro": (XE, 0, 19.5), "distancia": 42, "altura": 5, "angulo": 93},
        "camara_fin": {"centro": (XE, 0, 20), "distancia": 40, "altura": 5, "angulo": 87},
        "corte": True,
        "piezas": _recta(),
        "acciones": _acc_recta(),
        "avisos": [{"es": "¡SE BALANCEA!", "t": (0.72, 0.97)}],
        "etiquetas": [{"es": "REMOLINOS", "pos": (XE + REM_X + 1.0, 4.0, 20.2), "t": (0.44, 0.7), "alto": 2.6}],
    },
    {   # 5B — retranqueos en espiral
        "es": "Entonces la estrechas en escalones en espiral: los remolinos ya no se ponen de acuerdo.",
        "camara": {"centro": (XE, 0, 17), "distancia": 41, "altura": 6, "angulo": 70},
        "camara_fin": {"centro": (XE, 0, 18), "distancia": 41, "altura": 6, "angulo": 112},
        "piezas": ESCALONES,
        "acciones": _acc_escalones(),
        "etiquetas": [
            {"es": "RETRANQUEOS EN ESPIRAL", "pos": (XE, 5.5, 20), "t": (0.2, 0.56)},
            {"es": "CONFUNDE AL VIENTO", "pos": (XE, 5.5, 25), "t": (0.64, 1.0)},
        ],
    },
    {   # 6 — prueba final: vuelve el viento, aguanta y sube la aguja
        "es": "¿Y ahora? Sopla el viento... y la punta solo se mece metro y medio. Para rematar, subes la "
              "aguja de acero desde dentro.",
        "camara": {"centro": (XE, 0, 21), "distancia": 43, "altura": 4, "angulo": 100},
        "camara_fin": {"centro": (XE, 0, 35), "distancia": 24, "altura": 3, "angulo": 86},
        "piezas": _prueba(),
        "acciones": _acc_prueba(),
        "avisos": [{"es": "¡AGUANTA!", "t": (0.36, 0.55)}],
        "etiquetas": [
            {"es": "1,5 M", "pos": (XE, 4.0, Z_AG), "t": (0.26, 0.5), "alto": -6.5, "tam": 1.7},
            {"es": "AGUJA DE ACERO", "pos": (XE, 3.0, Z_AG + 1.5), "t": (0.6, 0.86), "alto": -6.0},
            {"es": "828 M", "pos": (XE, 0, Z_PUNTA), "t": (0.88, 1.0), "alto": 1.6},
        ],
    },
    {   # 7 — cierre: el Burj Khalifa de noche, con las luces encendidas
        "es": "¡Bien! Has construido el Burj Khalifa. ¿Qué construimos mañana?",
        "final": True,
        "camara": {"centro": (XE, 0, 22), "distancia": 44, "altura": 2, "angulo": 80},
        "camara_fin": {"centro": (XE, 0, 23), "distancia": 48, "altura": 3, "angulo": 97},
        "corte": True,
        "piezas": _luces(),
        "acciones": [{"id": "noche_e", "t": 0.0, "dur": 0.0, "mover": (0, 0, OFF), "suave": "lineal"}],
        "etiquetas": [{"es": "BURJ KHALIFA – 828 M", "pos": (XE, 0, Z_PUNTA + 0.3), "t": (0.22, 1.0), "alto": 3.4}],
        "confeti": (XE, 4, 27),
    },
]



# Los obreros que caminan: ida en la primera escena de cada decorado y vuelta en la siguiente
for _i, (_x0, _h) in enumerate(((XA, 1), (XA, -1), (XA, 1), (XB, 1), (XB, -1), (XC, 1), (XC, -1), (XD, 1), (XD, -1))):
    ESCENAS[_i].setdefault("acciones", [])
    ESCENAS[_i]["acciones"] = list(ESCENAS[_i]["acciones"]) + _andar(_x0, _h)


# --- Guarda para el boceto (12 fps) ------------------------------------------------------------------------
def _separar_claves_camara():
    """A 12 fps, la última clave de cámara de una escena (0,05 s antes del final) y el corte de la
    siguiente pueden caer en el mismo fotograma; entonces el corte borra la clave y la cámara se va
    volando al decorado siguiente durante toda la escena (pasaba en 2B y 4B). Aquí solo se retrasa un
    fotograma la clave que choca. No toca los archivos del sistema: envuelve crear_camara mientras
    Blender carga esta estructura, y no hace nada si no hay choques (24 y 30 fps) ni fuera de Blender.
    Se puede borrar cuando blender_construir.py separe las claves él mismo.
    """
    import sys
    m = sys.modules.get("__main__")
    original = getattr(m, "crear_camara", None)
    if original is None or not hasattr(m, "fr") or getattr(original, "_separa", False):
        return

    def crear_camara(claves, lente):
        ultimo, nuevas = 0, []
        for k in claves:
            f = m.fr(k["t"])
            if f <= ultimo:
                f = ultimo + 1
                k = dict(k, t=(f - 1) / m.FPS)
            ultimo = f
            nuevas.append(k)
        return original(nuevas, lente)

    crear_camara._separa = True
    m.crear_camara = crear_camara


_separar_claves_camara()
