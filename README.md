# 🎬 Generador de Videos Quiz para TikTok / YouTube Shorts

Genera videos verticales (1080×1920) de ~90 segundos con preguntas tipo quiz, narración por voz, imágenes de fondo dinámicas y efectos de sonido.

## 📋 Requisitos

- **Python 3.10+**
- **FFmpeg** instalado y disponible en el PATH
  - Windows: `winget install ffmpeg` o descargar de [ffmpeg.org](https://ffmpeg.org/download.html)
- Conexión a internet (para TTS y búsqueda de imágenes)

## 🚀 Instalación

```bash
# 1. Crear entorno virtual (recomendado)
python -m venv venv
venv\Scripts\activate     # Windows
# source venv/bin/activate  # Linux/Mac

# 2. Instalar dependencias
pip install -r requirements.txt
```

## 📁 Archivos de Audio Necesarios

Coloca estos archivos en la carpeta `assets/`:

| Archivo | Descripción |
|---------|-------------|
| `tictac.wav` | Sonido de tic-tac para la cuenta regresiva |
| `exito.mp3` | Efecto de sonido al revelar la respuesta correcta |
| `musica_fondo.mp3` | Música de fondo suave (se pone en loop automáticamente) |

> 💡 Puedes usar cualquier sonido libre de derechos. Sitios recomendados:
> - [Pixabay Sound Effects](https://pixabay.com/sound-effects/)
> - [Freesound.org](https://freesound.org/)
> - [Mixkit](https://mixkit.co/free-sound-effects/)

## 🔑 API de Pexels (Opcional)

Para obtener imágenes de fondo automáticas basadas en las preguntas:

1. Crea una cuenta gratuita en [pexels.com](https://www.pexels.com/api/)
2. Genera tu API Key
3. El script te pedirá la key al ejecutarlo (o puedes colocarla directamente en el código en la variable `PEXELS_API_KEY`)

> Si no proporcionas la API Key, el script usará fondos degradados generados automáticamente.

## ▶️ Uso

```bash
python generador_quiz.py
```

El script te pedirá por consola:
1. Tu API Key de Pexels (Enter para omitir)
2. El título del quiz
3. Los datos de las 6 preguntas:
   - Texto de la pregunta
   - Opción A, B y C
   - Letra de la respuesta correcta

### Ejemplo de entrada:

```
📌 Título del quiz: Capitales del Mundo

─── Pregunta 1/6 ───
   Pregunta: ¿Cuál es la capital de Japón?
   Opción A: Osaka
   Opción B: Tokio
   Opción C: Kioto
   Letra correcta (A/B/C): B
```

## 📦 Salida

El video final se guarda en la carpeta `output/` como:
```
output/quiz_capitales_del_mundo.mp4
```

## 🎥 Estructura del Video (90 segundos)

| Sección | Duración | Contenido |
|---------|----------|-----------|
| **Intro** | 5s | Título del quiz + voz de bienvenida |
| **Pregunta 1-6** | 13s × 6 | Imagen de fondo + pregunta + opciones + barra de progreso (8s) + revelación (4s) |
| **Outro** | 7s | Llamado a la acción + despedida |

## 🛠️ Características Técnicas

- **Resolución**: 1080×1920 (vertical 9:16)
- **FPS**: 30
- **Codec**: H.264 + AAC
- **Voz**: es-MX-AlvaroNeural (Microsoft Edge TTS)
- **Texto**: Renderizado con Pillow, con sombras y zonas seguras
- **Audio**: Mezcla de narración + tic-tac + efecto de éxito + música de fondo
