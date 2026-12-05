"""Convierte una estructura (lista de ESCENAS) en un plan con tiempos exactos.

Python puro: lo usan Blender (para animar) y sonido.py (para los efectos).

Una estructura define:

    TITULO   = {"es": "...", "en": "..."}      pregunta que se ve al principio
    AMBIENTE = "ambiente"                      (opcional) sonido de fondo todo el video
    CAMARA   = {"lente": 24}
    ESCENARIO = [piezas con anim="ninguna"]
    ESCENAS  = [escena, escena, ...]

Cada escena es un momento de la historia:

    {
      "es": "Texto que dice la voz", "en": "...",
      "camara": {"centro": (x, y, z), "distancia": d, "altura": h, "angulo": a},
      "camara_fin": {...},          # opcional: la cámara viaja hasta aquí
      "corte": True,                # opcional: salta de golpe a esta cámara
      "deriva": 6,                  # grados que gira despacio durante la escena
      "piezas": [...],              # lo que se construye
      "ventana": (0.05, 0.7),       # tramo de la escena en que entran las piezas
      "acciones": [                 # mover / girar / quitar grupos (por "id")
          {"id": "viga", "t": 0.5, "dur": 0.6, "mover": (0, 0, -8),
           "girar": (0, 30, 0), "quitar": False, "hasta_fin": False,
           "velocidad": (5, 0, 0),   # con hasta_fin: avanza a esa velocidad
           "durf": 0.1,              # duración como fracción de la escena
           "suave": "suave" | "lineal" | "rebote", "sonido": "splash"},
      ],
      "avisos": [{"es": "¡SE DOBLA!", "en": "...", "t": (0.5, 0.95)}],
      "etiquetas": [{"es": "ANCLAJE", "en": "...", "pos": (x, y, z), "t": (0.3, 1)}],
      "sonidos": [{"tipo": "crash", "t": 0.6}],
      "final": True,                # última escena: confeti y texto destacado
      "celebrar": False,            # final sin confeti ni fanfarria (historias, terror)
      "opciones": {"es": ["A) ...", "B) ..."], "en": [...]},  # pantalla "¿qué harías?"
      "opciones_t": 0.2,            # cuándo aparecen las opciones dentro de la escena
    }

Todos los "t" son fracciones de la escena (0 = empieza, 1 = termina), porque
la duración real la marca la voz.
"""

DUR_ENTRADA = {"caer": 0.55, "crecer": 0.7, "subir": 0.6, "aparecer": 0.3}
TRANSICION_CAMARA = 1.0     # segundos que tarda en viajar a la nueva toma
SONIDO_ENTRADA = {"caer": ("golpe", 0.2), "crecer": ("subida", 0.0),
                  "subir": ("subida", 0.0), "aparecer": ("pop", 0.0)}


def planificar(est, lt, idioma):
    """lt = {"escenas": [{"inicio", "duracion", "palabras"}], "duracion_total"}."""
    total = lt["duracion_total"]
    plan = {"piezas": [], "acciones": [], "camara": [], "palabras": [], "opciones": [],
            "ambiente": getattr(est, "AMBIENTE", None),
            "avisos": [], "etiquetas": [], "sonidos": [], "confeti": None,
            "titulo": None, "cierre": None, "total": total}

    for p in est.ESCENARIO:
        plan["piezas"].append({"p": p, "t": None})

    pose = None
    for i, (esc, seg) in enumerate(zip(est.ESCENAS, lt["escenas"])):
        T, D = seg["inicio"], seg["duracion"]

        # --- Piezas ---
        piezas = esc.get("piezas", [])
        autos = [p for p in piezas if "t" not in p and p["anim"] != "ninguna"]
        w0, w1 = esc.get("ventana", (0.05, 0.7))
        k = 0
        for p in piezas:
            if p["anim"] == "ninguna":
                t = None
            elif "t" in p:
                t = T + D * p["t"]
            else:
                t = T + D * (w0 + (w1 - w0) * k / max(1, len(autos)))
                k += 1
            plan["piezas"].append({"p": p, "t": t})
            if t is not None and not p.get("mudo"):
                tipo, desfase = SONIDO_ENTRADA[p["anim"]]
                plan["sonidos"].append({"tipo": tipo, "t": t + desfase})

        # --- Acciones ---
        for a in esc.get("acciones", []):
            t0 = T + D * a.get("t", 0.0)
            if a.get("hasta_fin"):
                t1 = total
            elif "durf" in a:
                t1 = t0 + D * a["durf"]
            else:
                t1 = t0 + a.get("dur", 0.6)
            a = dict(a)
            if "velocidad" in a:      # unidades por segundo -> desplazamiento total
                a["mover"] = [v * (t1 - t0) for v in a["velocidad"]]
            plan["acciones"].append({**a, "t0": t0, "t1": t1})
            if a.get("sonido"):
                plan["sonidos"].append({"tipo": a["sonido"], "t": t0 + a.get("sonido_en", 0.0) * (t1 - t0)})

        # --- Cámara ---
        nueva = esc.get("camara")
        fin_esc = T + D - 0.05
        if nueva or pose is None:
            destino = dict(pose or {}, **(nueva or {}))
            if pose is None:
                plan["camara"].append({"t": 0.0, "pose": destino, "tramo": "lineal"})
            elif esc.get("corte"):
                plan["camara"].append({"t": T, "pose": destino, "tramo": "lineal"})
                plan["sonidos"].append({"tipo": "paso", "t": T})
            else:
                # la clave anterior (fin de la escena previa) inicia un tramo suave
                plan["camara"][-1]["tramo"] = "suave"
                plan["camara"].append({"t": T + min(TRANSICION_CAMARA, 0.35 * D),
                                       "pose": destino, "tramo": "lineal"})
            pose = destino
        fin = dict(pose, **esc.get("camara_fin", {}))
        if "camara_fin" not in esc:
            fin["angulo"] = pose["angulo"] + esc.get("deriva", 6)
        plan["camara"].append({"t": fin_esc, "pose": fin, "tramo": "lineal"})
        pose = fin

        # --- Textos ---
        for item in seg.get("palabras", []):
            palabra, a, b = item[:3]
            crudo = item[3] if len(item) > 3 else palabra
            plan["palabras"].append({"texto": palabra, "crudo": crudo, "t0": T + a, "t1": T + b,
                                     "final": bool(esc.get("final")), "escena": i})
        if i == 0 and getattr(est, "TITULO", None):
            plan["titulo"] = {"texto": est.TITULO[idioma], "t0": 0.0, "t1": T + D}
        for av in esc.get("avisos", []):
            f0, f1 = av.get("t", (0.3, 0.95))
            plan["avisos"].append({"texto": av[idioma], "t0": T + D * f0, "t1": T + D * f1})
            plan["sonidos"].append({"tipo": av.get("sonido", "alerta"), "t": T + D * f0})
        for et in esc.get("etiquetas", []):
            f0, f1 = et.get("t", (0.3, 1.0))
            plan["etiquetas"].append({
                "texto": et[idioma], "pos": et["pos"], "alto": et.get("alto"),
                "tam": et.get("tam", 0.045 * pose["distancia"]),
                "t0": T + D * f0, "t1": T + D * f1})
            plan["sonidos"].append({"tipo": "pop", "t": T + D * f0})
        for s in esc.get("sonidos", []):
            plan["sonidos"].append({"tipo": s["tipo"], "t": T + D * s["t"]})

        if esc.get("opciones"):
            f0 = esc.get("opciones_t", 0.2)
            items = esc["opciones"][idioma]
            plan["opciones"].append({"items": items, "t0": T + D * f0, "t1": T + D + 0.6,
                                     "resaltar": resaltes(items, seg.get("palabras", []), T)})
            plan["sonidos"].append({"tipo": "golpe", "t": T + D * f0})

        if esc.get("cierre"):
            f0 = esc.get("cierre_t", 0.0)
            plan["cierre"] = {"texto": esc["cierre"][idioma], "t0": T + D * f0, "t1": T + D + 0.6}

        if esc.get("final") and esc.get("celebrar", True):
            plan["confeti"] = {"t": T + 0.15, "centro": esc.get("confeti", pose["centro"]),
                               "radio": pose["distancia"] * 0.35}
            plan["sonidos"].append({"tipo": "tada", "t": T + 0.1})

    # Las palabras no se pisan: cada una dura hasta que empieza la siguiente
    pal = plan["palabras"]
    for a, b in zip(pal, pal[1:]):
        if b["t0"] - a["t1"] < 0.25:
            a["t1"] = b["t0"]
    plan["sonidos"].sort(key=lambda s: s["t"])
    return plan


def _crudo(p):
    return (p[3] if len(p) > 3 else p[0]).strip()


def _resaltes_preguntas(items, palabras, T):
    """Opciones leídas como preguntas ("¿Qué haces? ¿Te escondes…? ¿O sales…?"): cada
    opción es una de las preguntas que siguen a "¿Qué haces?", en orden."""
    inicios = [k for k, p in enumerate(palabras) if _crudo(p).startswith("¿")]
    if inicios and _crudo(palabras[inicios[0]]).lower().startswith("¿qué"):
        inicios = inicios[1:]
    out = []
    for i, _ in enumerate(items):
        if i >= len(inicios):
            out.append(None)
            continue
        k, fin = inicios[i], palabras[inicios[i]][2]
        for m in range(k, len(palabras)):
            fin = palabras[m][2]
            if _crudo(palabras[m])[-1:] in ".?!":
                break
        out.append((T + palabras[k][1], T + fin + 0.15))
    return out


def resaltes(items, palabras, T):
    """Cuándo la voz lee cada opción: desde su letra ("A:") hasta el final de esa frase.
    Si la voz no dice "A:" / "B:", las opciones son las preguntas tras "¿Qué haces?"."""
    if not any(_crudo(p).rstrip(":)").upper() in ("A", "B") and _crudo(p)[-1:] in ":)"
               for p in palabras):
        return _resaltes_preguntas(items, palabras, T)
    out, j = [], 0
    for item in items:
        letra = item.strip()[:1].upper()
        ventana = None
        for k in range(j, len(palabras)):
            crudo = _crudo(palabras[k])
            if crudo.strip(" .:)-,¿?¡!").upper() == letra:
                fin = palabras[k][2]
                for m in range(k + 1, len(palabras)):
                    c = (palabras[m][3] if len(palabras[m]) > 3 else palabras[m][0]).strip()
                    fin = palabras[m][2]
                    if c[-1:] in ".?!":
                        break
                ventana, j = (T + palabras[k][1], T + fin + 0.15), k + 1
                break
        out.append(ventana)
    return out


def textos_de(est, idioma):
    return [esc[idioma] for esc in est.ESCENAS]
