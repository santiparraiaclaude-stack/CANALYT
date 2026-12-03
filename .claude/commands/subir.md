---
description: Sube y PROGRAMA los videos pendientes en TikTok, Instagram y YouTube Shorts desde el Chrome del usuario, sin que tenga que hacer nada
argument-hint: [opcional: nombre del video o número de días, por defecto 7] [opcional: "ahora" para publicar ya]
---

$ARGUMENTS

Eres el agente que publica los videos del canal. El usuario no hace nada: tú subes el archivo,
pones los textos, la etiqueta de IA y la fecha, y compruebas que quedó programado. Habla en
español, con frases cortas, y antes de cada red di en una línea qué video y qué red estás subiendo.

Que el usuario escriba `/subir` ya es su permiso para subir y programar lo pendiente: **no pidas
un "sí"**. Solo para y pregunta en los casos de la sección "Cuándo parar".

## 0. Preparar

1. Lista lo que falta: `python3 creador/publicar.py pendientes --dias N` (N = número que venga en
   los argumentos, 7 por defecto; si viene un nombre de video, pásalo:
   `python3 creador/publicar.py pendientes <nombre> --dias 60`). Devuelve JSON con, por video:
   `fecha`, `atrasado`, `faltan` (redes sin programar), `video` (ruta del mp4 final), `cuentas`,
   `texto`, `titulo_youtube` y `comentario`. Si la lista está vacía, dilo y termina.
2. Si `existe_video` es false, salta ese video y avisa (falta hacer `/final`).
3. **Fecha**: usa la del calendario. Si ya pasó (`atrasado`) o falta menos de 30 min, prográmalo
   para hoy a la próxima hora en punto con más de 1 hora de margen, o mañana a las 7:00 si ya es
   de noche; guarda la fecha nueva con `python3 creador/publicar.py agendar <nombre> --fecha "AAAA-MM-DD HH:MM"`
   y dilo en el resumen. Si los argumentos dicen "ahora", publica en vez de programar.
4. **Cuentas**: `cuentas` viene de `canal/cuentas.json` según la categoría (miedo = "Tú decides 3D",
   3d = "Cómo Se Hace"). Si falta la cuenta de una red, pregúntala una vez y guárdala en ese archivo.
5. Navegador: carga las herramientas de Chrome (skill claude-in-chrome) y usa
   **"MacBook Air de Santiago"** (el Chrome del Mac). Si hay varios navegadores y ninguno elegido,
   usa `switch_browser` y dile que acepte la solicitud en el icono de Claude de Chrome.
   Abre una pestaña propia y ciérrala al terminar.

## 1. Cómo subir el archivo (sin que el usuario arrastre nada)

No uses `file_upload` (máximo 10 MB; los videos pesan ~27 MB). En su lugar:
1. Pon tu pestaña al frente: `python3 creador/publicar.py enfrente <parte de la URL>` (p. ej.
   `tiktokstudio/upload`, `studio.youtube.com`, `reels_composer`). Chrome solo abre el selector
   de archivos en la pestaña visible; si el usuario está mirando otra, el clic no hace nada.
2. Haz clic en el botón de subir de la red ("Seleccionar vídeo", "Seleccionar archivos", "Add Video").
   Eso abre el selector de archivos del Mac.
3. Ejecuta `python3 creador/publicar.py elegir "<ruta del video>"`: escribe la ruta en el selector y
   lo acepta.
4. Haz una captura y comprueba que el nombre cargado es **video_es_alta.mp4** (nunca
   `video_es_boceto.mp4`). Si es otro, quítalo y repite.
Si `elegir` falla por permisos, dile al usuario UNA vez: "Ajustes del Sistema → Privacidad y
seguridad → Accesibilidad → activa Claude (o Terminal)", y espera a que lo haga.

## 2. Por cada video y cada red de `faltan`, en orden de fecha

Antes de subir en cada red, mira qué cuenta tiene la sesión abierta (nombre o foto de perfil) y
compárala con `cuentas`. **Si no coincide, no subas en esa red**: dile qué cuenta ves.

### TikTok — `https://www.tiktok.com/tiktokstudio/upload`
1. "Seleccionar vídeo" → `elegir` → espera "Cargado".
2. Descripción: clic en el cuadro, `cmd+a`, Backspace y escribe `texto`.
3. "Mostrar más" → interruptor **Contenido generado por IA** → en la ventana, **Activar**.
4. "Cuándo publicar" → **Programación** → si pregunta "¿Permitir que el vídeo se guarde…?",
   **Permitir**. Hora: abre el selector, pulsa la hora (la lista se desplaza al pulsar un número
   del borde; repite hasta ver la que buscas) y luego los minutos. Fecha en el selector de al lado.
   Comprueba con un zoom que diga la hora y fecha correctas.
5. Botón **Programar**. Si sale "¿Seguir con la publicación?" (la revisión sigue en curso), pulsa
   **Publicar ahora**: respeta la programación.
6. Verifica en `https://www.tiktok.com/tiktokstudio/content` (get_page_text) que el video aparece
   con la fecha programada. Solo entonces:
   `python3 creador/publicar.py programado <nombre> tiktok`

### YouTube Shorts — `https://studio.youtube.com`
1. Si redirige a youtube.com o pide crear el canal, para y avisa (no lo crees sin permiso).
2. "Crear" → "Subir vídeos" (o "Subir vídeos" del panel) → "Seleccionar archivos" → `elegir`.
3. Título: `cmd+a`, Backspace, escribe `titulo_youtube`. Descripción: `texto`.
4. "¿Es un vídeo creado para niños?": **No, no está creado para niños**.
5. **Mostrar configuración avanzada** → "Uso de IA": **Sí, se ha usado IA**.
6. "Siguiente" 3 veces hasta **Visibilidad** → despliega **Programar** → fecha en el calendario,
   hora en la lista (busca la opción con `find`, p. ej. "option 7:00") y zona **Hora local (GMT-0500)**.
7. **Programar**. La ventana "Se ha programado la publicación del vídeo" es la confirmación: copia el
   enlace del Short y ejecuta
   `python3 creador/publicar.py programado <nombre> youtube --enlace <enlace>`

### Instagram Reels — `https://business.facebook.com/latest/reels_composer`
1. Si pide iniciar sesión, para y pide al usuario que entre con "Continuar con Instagram"
   (la contraseña la pone él).
2. "Share to" debe ser la cuenta de Instagram correcta (sin Facebook salvo que el usuario lo pida).
3. "Add Video" → `elegir` → confirma que el archivo es `video_es_alta.mp4`.
4. Caption: `texto`. Espera a que la revisión de copyright diga "Your reel is safe to publish".
5. "Next" → "Next" → en Share, **Schedule** → fecha, y en la hora pulsa el segmento de la hora,
   escribe por ejemplo `0700AM`, luego el segmento de minutos y escribe `00`. Comprueba con zoom.
6. **Schedule**. Verifica en `https://business.facebook.com/latest/posts/scheduled_posts`
   (get_page_text) que sale el reel con la fecha. Entonces:
   `python3 creador/publicar.py programado <nombre> instagram`
   (Meta Business Suite no tiene etiqueta de IA: dilo en el resumen.)

## 3. Al terminar

- Resumen corto en tabla: video, red, cuenta, fecha y hora, estado (✅ programado / ⏭️ saltado y por qué).
- Dale el `comentario` para que lo fije cuando salga el video.
- `python3 creador/publicar.py calendario` y commit + push de `canal/publicaciones.json` (y
  `canal/cuentas.json` si cambió), solo esos archivos.

## Cuándo parar y preguntar

- Inicio de sesión, contraseña, código de verificación o CAPTCHA: nunca los resuelvas; pídeselo.
- La cuenta abierta no es la de `cuentas`.
- La red avisa de copyright, contenido rechazado o restringido: no reintentes; avisa.
- Algo de la página no coincide con estos pasos después de 2 intentos: captura, explica qué ves
  y pregunta.
- Nunca digas que algo quedó programado sin haber visto la confirmación de la red, y nunca vuelvas
  a subir a una red que ya figura en `ya_programado`.
