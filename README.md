# CANALYT: "Constrúyelo tú"

Canal de animación 3D para **YouTube Shorts, Instagram Reels y TikTok**: en cada
video el espectador "construye" una estructura famosa pieza por pieza, y al final
aparece *"¡Bien! Has construido el ___"*.

Todo se produce con herramientas baratas o gratis:

| Parte | Herramienta | Costo |
|---|---|---|
| Animación 3D | Blender 4.2 LTS (con scripts de Python) | Gratis |
| Voz | ElevenLabs | Plan Starter (uso comercial) |
| Montaje y subtítulos | ffmpeg | Gratis |
| Ideas, guiones y código | Claude, con el agente `creador` | Tu plan de Claude |

## 1. Instalación

**Linux / macOS**
```bash
bash setup/instalar.sh
```

**Windows (PowerShell)**
```powershell
powershell -ExecutionPolicy Bypass -File setup\instalar_windows.ps1
```

Después, abre `.env` y pega tu clave de ElevenLabs en `ELEVENLABS_API_KEY=`.
La clave está en elevenlabs.io → Profile → API Keys.

## 2. Elegir la voz

```bash
python3 creador/probar_voces.py
```

Genera una muestra de cada voz de tu cuenta de ElevenLabs en `salida/voces/`.
Escúchalas y quédate con una:

```bash
python3 creador/probar_voces.py --elegir NOMBRE
```

Para más voces (por ejemplo con acento latino), añádelas en elevenlabs.io →
Voices → Voice Library → "Add to My Voices" y vuelve a ejecutar el script.
La velocidad se cambia en `.env` con `ELEVENLABS_VELOCIDAD=1.08`.

## 3. Hacer un video

```bash
# Imágenes sueltas (en esos segundos) para revisar el encuadre
python3 creador/pipeline.py golden_gate --ver 3 20 60

# Borrador rápido para ver el movimiento
python3 creador/pipeline.py golden_gate --calidad boceto --gpu

# Versión para publicar (1080x1920)
python3 creador/pipeline.py golden_gate --calidad alta --gpu
```

Opciones: `--idiomas es en`, `--musica cancion.mp3`, `--sin-voz`.
Los videos quedan en `salida/3d/golden_gate/`.

## 4. El agente `creador`

Está en `.claude/agents/creador.md`. Para tenerlo en todos tus proyectos:

```bash
mkdir -p ~/.claude/agents && cp .claude/agents/creador.md ~/.claude/agents/
```

La forma normal de trabajar, desde Claude Code abierto en esta carpeta:

1. `/video cómo se hace un túnel bajo el mar`: investiga, escribe el guion, anima
   la escena y te abre un **boceto** para revisarlo. Le dices qué cambiar.
2. `/final`: cuando el boceto te gusta, hace el render en alta calidad y te deja
   los títulos y hashtags en `salida/<3d o miedo>/<nombre>/publicar.md`.

3. `/final` también pone el video en el **calendario** y te deja los textos listos
   para copiar en `salida/<3d o miedo>/<nombre>/publicar.md`. Tú lo subes ese día a cada red.
4. `/calendario`: qué toca subir y cuándo; dile "ya subí X" para marcarlo.
5. `/analizar`: le pasas las estadísticas (números o capturas de cada red), saca
   qué funcionó y lo escribe en `canal/aprendizajes.md`, que los agentes leen antes
   de cada video nuevo.

El horario se cambia en `.env` con `CANAL_HORAS=18:30` y `CANAL_ZONA=America/Bogota`.
(Opcional: con una cuenta de Upload-Post, `creador/publicar.py programar` sube y
programa solo; ver la cabecera de ese archivo.)

También puedes pedirle cosas sueltas al agente:

- *"creador, dame 10 ideas de videos que estén en tendencia"*
- *"creador, haz el video de cómo se hace un túnel bajo el mar"*

## Sonidos reales (opcional)

```bash
python3 creador/banco_sonidos.py
```

Baja efectos reales y gratis (CC0) desde Openverse a `sonidos/`. A partir de ahí cada
video los usa en vez de los sintetizados. Cada render deja también
`salida/<3d o miedo>/<nombre>/cues_es.json`: la lista de momentos con sonido, en el formato de la
skill **Real SFX**, por si quieres sonorizar con ella (`--sin-efectos` saca el video
solo con voz para eso).

## Estilos y modelos 3D (opcional)

Estilos: `maqueta` (por defecto), `caricatura`, `arcilla` y `plano`, guardados en
`canal/estilos.json`. Con `/estilo` en Claude puedes crear estilos nuevos ("quiero un
estilo neón") y asignar uno a cada nicho ("los videos de tecnología en estilo plano").
Para un video suelto, pídelo en la idea (`/video cómo se hace un túnel, estilo arcilla`).

Modelos reales (camiones, personajes, árboles...): descarga packs gratis de Kenney a
`modelos/descargas/` y ejecuta `python3 creador/banco_modelos.py`. Detalles en
`modelos/LEEME.md`.

## Historias interactivas (otro formato)

`/historia <idea>` crea historias en partes (terror, misterio...) con votación "¿A o B?"
al final, estilo noche con niebla, luces y subtítulos karaoke. Conviene publicarlas en
otra cuenta. Plantilla: `creador/estructuras/demo_terror.py`. Para la parte siguiente:
`/historia parte 2 de demo_terror, ganó la B`. Para escenarios de ciudad e interiores,
descarga también https://kenney.nl/assets/city-kit-suburban y
https://kenney.nl/assets/furniture-kit (mismo proceso que en `modelos/LEEME.md`).

## Escenarios con detalle

`creador/kits.py` trae escenarios completos listos para usar: `calle` (casas, autos,
árboles, cercas, farolas), `habitacion` (dormitorio amueblado), `sotano` y `horizonte`
(ciudad de fondo). Usan tus modelos de Kenney y, si falta alguno, formas básicas.

## Estructura del proyecto

```
.claude/agents/creador.md     el agente
creador/
  piezas.py                   piezas 3D, prefabricados (autos, barcos, celular...) y colores
  kits.py                     escenarios completos: calle, habitación, sótano, horizonte
  guion.py                    convierte las escenas en una línea de tiempo
  estructuras/golden_gate.py  un archivo por video (plantilla)
  blender_construir.py        animación y render en Blender
  voz.py                      narración con ElevenLabs (tiempos por palabra)
  probar_voces.py             muestras para elegir la voz
  sonido.py                   efectos de sonido (reales si hay banco, si no sintetizados)
  banco_sonidos.py            descarga sonidos CC0 de Openverse a sonidos/
  banco_modelos.py            prepara los packs de modelos 3D descargados
  montar.py                   mezcla de audio y mp4 final
  pipeline.py                 lo une todo
  publicar.py                 programa las publicaciones y lee estadísticas
canal/aprendizajes.md         lo que funciona (lo actualiza /analizar)
ideas.md                      lista de ideas
setup/                        instaladores
```
