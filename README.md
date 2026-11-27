<h1 align="center">Generador de videos quiz</h1>

<p align="center">
  Videos verticales tipo quiz para TikTok, Reels y YouTube Shorts, generados de punta a punta con un script de Python:<br>
  gráficos animados, narración con voz neuronal, cuenta regresiva, música y efectos.<br>
  Python · MoviePy · Pillow · NumPy · edge-tts · Pexels API · FFmpeg
</p>

> **🇺🇸 In English:** A Python pipeline that turns six multiple-choice questions into a finished 90-second vertical video (1080×1920) for TikTok and YouTube Shorts. Every frame is drawn procedurally with Pillow and NumPy (animated gradients, particles, glass cards, neon progress bars), narration is synthesized with Microsoft's neural voices through edge-tts, backgrounds can be pulled from the Pexels API, and MoviePy mixes the voice, countdown ticks, success sound and background music into an H.264/AAC file ready to upload.

---

<table>
  <tr>
    <td align="center" width="34%"><img src="docs/demo.gif" alt="Animación del video: pregunta, cuenta regresiva y respuesta" width="260"></td>
    <td width="66%">
      <b>Un video completo sale de un solo comando.</b><br><br>
      Escribes el título y seis preguntas con sus tres opciones, y el script genera todo lo demás: la intro, cada pregunta con su barra de 8 segundos, la revelación de la respuesta y el cierre con llamado a la acción.<br><br>
      ▶️ <a href="docs/ejemplo-capitales.mp4"><b>Ver un video de ejemplo con audio</b></a> (Capitales del mundo, 90 s)
    </td>
  </tr>
</table>

<p align="center">
  <img src="docs/intro.png" width="190" alt="Intro">
  <img src="docs/pregunta.png" width="190" alt="Pregunta con cuenta regresiva">
  <img src="docs/respuesta.png" width="190" alt="Revelación de la respuesta">
  <img src="docs/cierre.png" width="190" alt="Cierre">
</p>
<p align="center"><sub>Intro · Pregunta con cuenta regresiva · Revelación de la respuesta · Cierre</sub></p>

## Cómo funciona

```mermaid
flowchart LR
  IN["Título + 6 preguntas<br/>(consola)"] --> TTS["Narración<br/>edge-tts · es-MX-JorgeNeural"]
  IN --> IMG["Fondos<br/>Pexels API (opcional)<br/>o degradado animado"]
  IN --> GFX["Cuadros animados<br/>Pillow + NumPy<br/>partículas, tarjetas, barras"]
  TTS & IMG & GFX --> MP["MoviePy<br/>escenas + mezcla de audio"]
  SFX["Tic-tac · éxito<br/>música de fondo"] --> MP
  MP --> OUT["output/quiz_*.mp4<br/>1080×1920 · 30 fps<br/>H.264 + AAC"]
```

| Sección | Duración | Qué pasa |
|---|---|---|
| **Intro** | 5 s | Título del quiz y bienvenida narrada |
| **Pregunta 1 a 6** | 13 s cada una | La voz lee la pregunta y las opciones, corre una barra de 8 s con tic-tac y se revela la respuesta con efecto de éxito |
| **Cierre** | 7 s | Llamado a dar like, comentar, compartir y seguir |

### Detalles técnicos

- **Gráficos 100 % procedurales:** cada cuadro se dibuja con Pillow: degradado animado, partículas flotantes, círculos de luz, tarjetas tipo *glassmorphism*, insignias A/B/C y una barra de progreso neón. No usa plantillas ni editores.
- **Texto legible en celular:** ajuste de líneas automático, contorno y zonas seguras para que la interfaz de TikTok no tape nada.
- **Narración neuronal gratis** con las voces de Microsoft Edge (`edge-tts`); el texto se limpia antes de sintetizarlo.
- **Mezcla de audio por capas:** voz, tic-tac solo durante la cuenta regresiva, efecto al revelar y música de fondo en bucle a bajo volumen. Antes de mezclar, FFmpeg limpia los metadatos de los sonidos para que MoviePy no falle al leerlos.
- **Fondos con contexto:** con una API key de Pexels busca una imagen relacionada con cada pregunta; sin ella usa el degradado animado.

## Cómo usarlo

Requiere **Python 3.10+** y **FFmpeg** en el PATH (`winget install ffmpeg` en Windows, `brew install ffmpeg` en macOS).

```bash
python -m venv venv
venv\Scripts\activate          # Windows  (source venv/bin/activate en macOS/Linux)
pip install -r requirements.txt
python generador_quiz.py
```

El script te pide:

1. Tu API key de Pexels (opcional; Enter para omitir). Se saca gratis en [pexels.com/api](https://www.pexels.com/api/).
2. El título del quiz.
3. Las 6 preguntas, cada una con sus opciones A, B y C y la letra correcta.

```
Titulo del quiz: Capitales del Mundo

--- Pregunta 1/6 ---
   Pregunta: ¿Cuál es la capital de Japón?
   Opcion A: Osaka
   Opcion B: Tokio
   Opcion C: Kioto
   Correcta (A/B/C): B
```

El video queda en `output/quiz_capitales_del_mundo.mp4`.

## Estructura

```
generador_quiz.py     El generador: gráficos, narración, escenas y render
test_tts.py           Prueba rápida de voces de edge-tts
assets/               Sonidos: tictac.mp3, exito.wav y musica_fondo.mp3
docs/                 Imágenes y video de ejemplo de este README
```

Los sonidos de `assets/` se pueden cambiar por otros libres de derechos ([Pixabay](https://pixabay.com/sound-effects/), [Freesound](https://freesound.org/), [Mixkit](https://mixkit.co/free-sound-effects/)) con los mismos nombres.
