"""
Generador de Videos Quiz PRO - TikTok / YouTube Shorts
Diseno ultra profesional con animaciones, particulas y glassmorphism.
"""
import os, sys, asyncio, textwrap, tempfile, shutil, re, platform, subprocess, math, random
from pathlib import Path
import requests
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import edge_tts
from moviepy import (
    VideoClip, ImageClip, AudioFileClip, TextClip,
    CompositeVideoClip, CompositeAudioClip,
    concatenate_videoclips, vfx, afx,
)

if platform.system() == "Windows":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

# ── CONFIG ──
W, H = 1080, 1920
FPS = 30
VOICE = "es-MX-JorgeNeural"
PEXELS_API_KEY = ""

BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / "assets"
TEMP_DIR = Path(tempfile.mkdtemp(prefix="quiz_"))
OUTPUT_DIR = BASE_DIR / "output"

# Paleta premium
C_BG1 = (10, 10, 30)
C_BG2 = (25, 10, 50)
C_ACCENT = (0, 230, 180)       # Turquesa neon
C_ACCENT2 = (130, 80, 255)     # Morado neon
C_CORRECT = (0, 255, 130)
C_WRONG = (255, 70, 70)
C_TEXT = (255, 255, 255)
C_SUBTEXT = (180, 180, 210)
C_CARD = (255, 255, 255, 25)
C_CARD_BORDER = (255, 255, 255, 60)

SAFE_X = 60
SAFE_W = W - 2 * SAFE_X

# Particulas pre-generadas
PARTICLES = []
for _ in range(60):
    PARTICLES.append({
        'x': random.randint(0, W),
        'y': random.randint(0, H),
        'r': random.uniform(2, 8),
        'speed': random.uniform(15, 60),
        'alpha': random.randint(30, 100),
        'drift': random.uniform(-20, 20),
        'color': random.choice([C_ACCENT, C_ACCENT2, (255, 255, 255)]),
    })


# ── FUENTES ──
def _font(size, bold=False):
    for name in (["arialbd.ttf", "Arial Bold"] if bold else ["arial.ttf", "Arial"]):
        try: return ImageFont.truetype(name, size)
        except: pass
    return ImageFont.load_default()


# ── FONDOS ANIMADOS ──
def _draw_gradient(draw, w, h, t, colors=None):
    """Degradado vertical animado con shift de color."""
    if colors is None:
        colors = [C_BG1, C_BG2]
    shift = math.sin(t * 0.5) * 0.15
    for y in range(h):
        frac = (y / h + shift) % 1.0
        r = int(colors[0][0] * (1 - frac) + colors[1][0] * frac)
        g = int(colors[0][1] * (1 - frac) + colors[1][1] * frac)
        b = int(colors[0][2] * (1 - frac) + colors[1][2] * frac)
        draw.line([(0, y), (w, y)], fill=(max(0,min(255,r)), max(0,min(255,g)), max(0,min(255,b))))


def _draw_particles(draw, t):
    """Dibuja particulas flotantes tipo bokeh."""
    for p in PARTICLES:
        py = (p['y'] - p['speed'] * t) % H
        px = p['x'] + math.sin(t * 0.8 + p['drift']) * 30
        px = px % W
        a = int(p['alpha'] * (0.5 + 0.5 * math.sin(t * 2 + p['drift'])))
        a = max(10, min(120, a))
        col = p['color'] + (a,)
        r = p['r']
        draw.ellipse([px-r, py-r, px+r, py+r], fill=col)


def _draw_glow_circle(img, cx, cy, radius, color, alpha=40):
    """Dibuja un circulo con glow suave."""
    overlay = Image.new("RGBA", img.size, (0,0,0,0))
    d = ImageDraw.Draw(overlay)
    for i in range(5, 0, -1):
        r = radius + i * 15
        a = alpha // (i + 1)
        d.ellipse([cx-r, cy-r, cx+r, cy+r], fill=color+(a,))
    d.ellipse([cx-radius, cy-radius, cx+radius, cy+radius], fill=color+(alpha,))
    return Image.alpha_composite(img, overlay)


def animated_bg_frame(t, bg_image=None):
    """Genera un frame de fondo animado con particulas."""
    if bg_image is not None:
        img = bg_image.copy().convert("RGBA")
        # Pulso de oscuridad
        dark_alpha = int(140 + 20 * math.sin(t * 0.8))
        overlay = Image.new("RGBA", (W, H), (0, 0, 0, dark_alpha))
        img = Image.alpha_composite(img, overlay)
    else:
        img = Image.new("RGBA", (W, H))
        draw = ImageDraw.Draw(img)
        _draw_gradient(draw, W, H, t)

    # Glows decorativos
    img = _draw_glow_circle(img, int(200 + 100*math.sin(t*0.3)), 400, 200, C_ACCENT2, 20)
    img = _draw_glow_circle(img, int(880 - 80*math.sin(t*0.4)), 1500, 180, C_ACCENT, 15)

    # Particulas
    overlay = Image.new("RGBA", (W, H), (0,0,0,0))
    d = ImageDraw.Draw(overlay)
    _draw_particles(d, t)
    img = Image.alpha_composite(img, overlay)

    return img


# ── TARJETAS GLASSMORPHISM ──
def _draw_rounded_rect(draw, bbox, radius, fill, outline=None, outline_width=2):
    """Rectangulo redondeado."""
    x1, y1, x2, y2 = bbox
    draw.rounded_rectangle([x1, y1, x2, y2], radius=radius, fill=fill, outline=outline, width=outline_width)


def draw_glass_card(img, x, y, w, h, radius=24, fill=C_CARD, border=C_CARD_BORDER):
    """Dibuja una tarjeta glassmorphism sobre la imagen."""
    overlay = Image.new("RGBA", img.size, (0,0,0,0))
    d = ImageDraw.Draw(overlay)
    _draw_rounded_rect(d, (x, y, x+w, y+h), radius, fill=fill, outline=border, outline_width=2)
    return Image.alpha_composite(img, overlay)


def draw_badge(img, x, y, letter, size=56, color=C_ACCENT):
    """Dibuja un badge circular con una letra."""
    overlay = Image.new("RGBA", img.size, (0,0,0,0))
    d = ImageDraw.Draw(overlay)
    r = size // 2
    # Circulo con glow
    for i in range(3, 0, -1):
        gr = r + i * 4
        d.ellipse([x-gr, y-gr, x+gr, y+gr], fill=color+(30*i,))
    d.ellipse([x-r, y-r, x+r, y+r], fill=color+(230,))
    # Letra
    f = _font(int(size * 0.6), bold=True)
    bbox = d.textbbox((0,0), letter, font=f)
    tw, th = bbox[2]-bbox[0], bbox[3]-bbox[1]
    d.text((x - tw//2, y - th//2 - 3), letter, font=f, fill=(10, 10, 30))
    return Image.alpha_composite(img, overlay)


# ── TEXTO PROFESIONAL ──
def draw_text_pro(img, text, x, y, max_width, font_size=46, color=C_TEXT, bold=False, align="left", stroke=3):
    """Dibuja texto con stroke profesional."""
    d = ImageDraw.Draw(img)
    f = _font(font_size, bold)
    lines = []
    for raw in text.split("\n"):
        chars_per_line = max(1, int(max_width / (font_size * 0.52)))
        wrapped = textwrap.fill(raw, width=chars_per_line)
        lines.extend(wrapped.split("\n"))

    cy = y
    spacing = int(font_size * 1.4)
    for line in lines:
        bbox = d.textbbox((0,0), line, font=f)
        lw = bbox[2] - bbox[0]
        if align == "center":
            lx = x + (max_width - lw) // 2
        elif align == "right":
            lx = x + max_width - lw
        else:
            lx = x
        # Stroke
        if stroke > 0:
            d.text((lx, cy), line, font=f, fill=(0,0,0), stroke_width=stroke, stroke_fill=(0,0,0,200))
        d.text((lx, cy), line, font=f, fill=color)
        cy += spacing
    return cy


# ── BARRA DE PROGRESO NEON ──
def draw_neon_progress_bar(img, x, y, width, height, progress, color=C_ACCENT):
    """Barra de progreso con efecto neon/glow."""
    overlay = Image.new("RGBA", img.size, (0,0,0,0))
    d = ImageDraw.Draw(overlay)
    # Fondo
    _draw_rounded_rect(d, (x, y, x+width, y+height), height//2, fill=(255,255,255,25))
    # Relleno con glow
    fill_w = max(height, int(width * progress))
    if progress > 0.01:
        # Glow
        for i in range(4, 0, -1):
            glow_h = height + i * 6
            gy = y - i * 3
            _draw_rounded_rect(d, (x, gy, x+fill_w, gy+glow_h), glow_h//2,
                               fill=color+(15*i,))
        # Barra
        _draw_rounded_rect(d, (x, y, x+fill_w, y+height), height//2,
                           fill=color+(230,))
    return Image.alpha_composite(img, overlay)


# ── TTS ──
def _sanitize_tts(text):
    emoji_re = re.compile("[\U0001F000-\U0010ffff\u2600-\u2B55\u200d\ufe0f\u23cf-\u23ea\u231a\u3030]+", flags=re.UNICODE)
    text = emoji_re.sub(" ", text)
    return re.sub(r"\s+", " ", text).strip() or "Continuamos."


async def _tts_gen(text, path, voice=VOICE):
    c = edge_tts.Communicate(text, voice)
    await c.save(str(path))


def tts(text, filename):
    out = TEMP_DIR / filename
    clean = _sanitize_tts(text)
    for attempt, voice in enumerate([VOICE, "es-MX-DaliaNeural", "es-ES-AlvaroNeural"], 1):
        try:
            asyncio.run(_tts_gen(clean, out, voice))
            return out
        except Exception as e:
            if attempt == 3:
                # Silencio como fallback
                import wave, struct
                sr = 24000; ns = int(sr*3)
                with wave.open(str(out),'w') as w:
                    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
                    w.writeframes(struct.pack(f'<{ns}h', *([0]*ns)))
    return out


# ── PEXELS ──
def pexels_image(query):
    if not PEXELS_API_KEY: return None
    try:
        r = requests.get("https://api.pexels.com/v1/search",
                         headers={"Authorization": PEXELS_API_KEY},
                         params={"query": query, "per_page": 3, "orientation": "portrait"}, timeout=10)
        r.raise_for_status()
        photos = r.json().get("photos", [])
        if photos: return photos[0]["src"].get("portrait", photos[0]["src"]["large2x"])
    except: pass
    return None


def download_img(url, dest):
    try:
        r = requests.get(url, timeout=15, stream=True); r.raise_for_status()
        with open(dest, "wb") as f:
            for chunk in r.iter_content(8192): f.write(chunk)
        return True
    except: return False


def load_bg_image(path):
    """Carga y prepara imagen de fondo."""
    if not path or not Path(path).exists(): return None
    img = Image.open(path).convert("RGB")
    ratio = img.width / img.height
    target = W / H
    if ratio > target:
        nw = int(H * ratio); img = img.resize((nw, H), Image.LANCZOS)
    else:
        nh = int(W / ratio); img = img.resize((W, nh), Image.LANCZOS)
    left = (img.width - W) // 2; top = (img.height - H) // 2
    img = img.crop((left, top, left+W, top+H))
    img = img.filter(ImageFilter.GaussianBlur(radius=4))
    return img.convert("RGBA")


# ── AUDIO UTILS ──
def sanitize_audio():
    try:
        import imageio_ffmpeg; ffp = imageio_ffmpeg.get_ffmpeg_exe()
    except: ffp = "ffmpeg"
    for fname in ["tictac.mp3", "exito.wav", "musica_fondo.mp3"]:
        src = ASSETS_DIR / fname
        if not src.exists(): continue
        tmp = ASSETS_DIR / f"_c_{fname}"
        ext = src.suffix.lower()
        ca = "pcm_s16le" if ext == ".wav" else "copy"
        cmd = [ffp, "-y", "-i", str(src), "-map_metadata", "-1", "-c:a", ca, "-map_chapters", "-1", str(tmp)]
        try:
            res = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            if res.returncode == 0 and tmp.exists() and tmp.stat().st_size > 0:
                src.unlink(); tmp.rename(src)
        except: pass
        if tmp.exists(): tmp.unlink()


def check_assets():
    missing = [f for f in ["tictac.mp3", "exito.wav", "musica_fondo.mp3"] if not (ASSETS_DIR / f).exists()]
    if missing:
        print("Archivos faltantes en ./assets/:", missing); sys.exit(1)


# ═══════════════════════════════════════
#  SECCIONES DEL VIDEO (DISEÑO PRO)
# ═══════════════════════════════════════

def create_intro(title):
    print(">> Generando intro...")
    dur = 5.0

    def make_frame(t):
        img = animated_bg_frame(t)
        # Fade in global
        fade = min(1.0, t / 1.0)

        # Logo / icono central
        img = _draw_glow_circle(img, W//2, 480, 80, C_ACCENT, int(60*fade))
        img = _draw_glow_circle(img, W//2, 480, 50, C_ACCENT2, int(80*fade))

        # Signo de pregunta
        if fade > 0.3:
            f2 = min(1.0, (fade - 0.3) / 0.7)
            d = ImageDraw.Draw(img)
            qf = _font(100, True)
            d.text((W//2 - 30, 440), "?", font=qf, fill=(255,255,255,int(255*f2)))

        # Titulo - slide up
        if fade > 0.2:
            f2 = min(1.0, (fade - 0.2) / 0.5)
            ty = int(650 + 40 * (1-f2))  # slide up
            card_h = 180
            img = draw_glass_card(img, SAFE_X, ty-20, SAFE_W, card_h, radius=20,
                                  fill=(C_ACCENT[0], C_ACCENT[1], C_ACCENT[2], int(30*f2)),
                                  border=(C_ACCENT[0], C_ACCENT[1], C_ACCENT[2], int(80*f2)))
            draw_text_pro(img, title.upper(), SAFE_X, ty+20, SAFE_W,
                         font_size=56, bold=True, align="center",
                         color=(255,255,255,int(255*f2)))

        # Subtitulo
        if fade > 0.5:
            f3 = min(1.0, (fade - 0.5) / 0.5)
            draw_text_pro(img, "Cuanto sabes? Demuestralo!", SAFE_X, 900, SAFE_W,
                         font_size=40, align="center",
                         color=(C_ACCENT[0], C_ACCENT[1], C_ACCENT[2], int(255*f3)))

        # Instruccion
        if t > 1.5:
            f4 = min(1.0, (t - 1.5) / 0.8)
            draw_text_pro(img, "8 segundos por pregunta", SAFE_X, 1020, SAFE_W,
                         font_size=34, align="center",
                         color=(180,180,210,int(200*f4)))

        # Linea decorativa
        if t > 2.0:
            f5 = min(1.0, (t - 2.0) / 0.5)
            overlay = Image.new("RGBA", img.size, (0,0,0,0))
            od = ImageDraw.Draw(overlay)
            lw = int(SAFE_W * 0.6 * f5)
            lx = W//2 - lw//2
            od.rounded_rectangle([lx, 860, lx+lw, 864], radius=2,
                                fill=C_ACCENT+(int(150*f5),))
            img = Image.alpha_composite(img, overlay)

        return np.array(img.convert("RGB"))

    clip = VideoClip(make_frame, duration=dur).with_fps(FPS)
    tts_path = tts(f"Bienvenidos al quiz de {title}! Cuanto sabes? Tienes 8 segundos para responder cada pregunta. Vamos!", "intro.mp3")
    return clip, tts_path


def create_question(qn, question, options, correct):
    print(f"   >> Pregunta {qn}...")
    dur = 13.0
    cd = 8.0  # countdown
    pre = 1.5  # intro de pregunta
    reveal_start = pre + cd
    letters = ["A", "B", "C"]
    ci = letters.index(correct.upper())

    # Buscar imagen
    bg_img = None
    if PEXELS_API_KEY:
        sq = question.split("?")[0].split("?")[-1].strip()[:50]
        url = pexels_image(sq)
        if url:
            p = TEMP_DIR / f"q{qn}.jpg"
            if download_img(url, p): bg_img = load_bg_image(p)

    # Pre-calcular badge colors
    badge_colors = [C_ACCENT, C_ACCENT2, (255, 180, 50)]

    def make_frame(t):
        img = animated_bg_frame(t, bg_img)
        is_reveal = t >= reveal_start
        fade_q = min(1.0, t / 0.8)

        # ── Numero de pregunta ──
        if fade_q > 0:
            # Badge superior
            tag_w = 260
            tag_x = W//2 - tag_w//2
            img = draw_glass_card(img, tag_x, 140, tag_w, 55, radius=28,
                                  fill=C_ACCENT+(int(50*fade_q),),
                                  border=C_ACCENT+(int(120*fade_q),))
            draw_text_pro(img, f"PREGUNTA {qn}/6", tag_x, 148, tag_w,
                         font_size=28, bold=True, align="center",
                         color=(255,255,255,int(255*fade_q)))

        # ── Pregunta ──
        if t > 0.3:
            fq = min(1.0, (t - 0.3) / 0.6)
            q_y = int(240 + 30*(1-fq))
            q_text = question if "?" in question else f"{question}?"
            img = draw_glass_card(img, SAFE_X-10, q_y-15, SAFE_W+20, 200, radius=20,
                                  fill=(20,20,50,int(180*fq)),
                                  border=(255,255,255,int(40*fq)))
            draw_text_pro(img, q_text, SAFE_X+10, q_y+10, SAFE_W-20,
                         font_size=46, bold=True, align="center",
                         color=(255,255,255,int(255*fq)))

        # ── Opciones ──
        y_base = 520
        for i, opt in enumerate(options):
            delay = 0.6 + i * 0.25
            if t < delay: continue
            fo = min(1.0, (t - delay) / 0.4)
            slide = int(50 * (1 - fo))
            oy = y_base + i * 175 + slide

            # Color segun estado
            if is_reveal:
                fr = min(1.0, (t - reveal_start) / 0.5)
                if i == ci:
                    card_fill = (0, int(80*fr), 0, int(200*fo))
                    card_border = (C_CORRECT[0], C_CORRECT[1], C_CORRECT[2], int(200*fr))
                    badge_c = C_CORRECT
                else:
                    card_fill = (int(60*fr), 0, 0, int(150*fo))
                    card_border = (C_WRONG[0], C_WRONG[1], C_WRONG[2], int(120*fr))
                    badge_c = C_WRONG
            else:
                card_fill = (255, 255, 255, int(20*fo))
                card_border = (255, 255, 255, int(50*fo))
                badge_c = badge_colors[i]

            # Card
            img = draw_glass_card(img, SAFE_X, oy, SAFE_W, 140, radius=18,
                                  fill=card_fill, border=card_border)
            # Badge
            img = draw_badge(img, SAFE_X+55, oy+70, letters[i], size=52, color=badge_c)
            # Texto opcion
            tc = C_TEXT if not is_reveal or i == ci else (180, 100, 100)
            draw_text_pro(img, opt, SAFE_X+100, oy+30, SAFE_W-120,
                         font_size=40, color=tc+(int(255*fo),))

            # Check mark en correcta
            if is_reveal and i == ci:
                fr2 = min(1.0, (t - reveal_start) / 0.6)
                if fr2 > 0.3:
                    d = ImageDraw.Draw(img)
                    cf = _font(50, True)
                    d.text((SAFE_X + SAFE_W - 80, oy + 40), "OK", font=cf,
                           fill=C_CORRECT+(int(255*min(1,(fr2-0.3)/0.4)),))

        # ── Barra de progreso ──
        if pre <= t < reveal_start:
            progress = 1.0 - (t - pre) / cd
            bar_y = y_base + 3 * 175 + 60
            img = draw_neon_progress_bar(img, SAFE_X, bar_y, SAFE_W, 16, progress, C_ACCENT)
            # Segundos restantes
            secs = max(0, int(cd - (t - pre)))
            draw_text_pro(img, f"{secs}s", W//2-20, bar_y+30, 60,
                         font_size=30, bold=True, align="center", color=C_ACCENT)

        # ── Texto de revelacion ──
        if is_reveal:
            fr = min(1.0, (t - reveal_start) / 0.5)
            bar_y = y_base + 3 * 175 + 60
            resp_text = f"Respuesta: {correct}) {options[ci]}"
            img = draw_glass_card(img, SAFE_X, bar_y-5, SAFE_W, 80, radius=16,
                                  fill=(0, 60, 30, int(200*fr)),
                                  border=C_CORRECT+(int(180*fr),))
            draw_text_pro(img, resp_text, SAFE_X+15, bar_y+10, SAFE_W-30,
                         font_size=38, bold=True, align="center",
                         color=C_CORRECT+(int(255*fr),))

        return np.array(img.convert("RGB"))

    clip = VideoClip(make_frame, duration=dur).with_fps(FPS)

    narr = f"Pregunta {qn}. {question}. A: {options[0]}. B: {options[1]}. C: {options[2]}. Responde ahora!"
    tts_q = tts(narr, f"q{qn}.mp3")
    tts_r = tts(f"La respuesta correcta es {correct}: {options[ci]}.", f"q{qn}r.mp3")
    return clip, tts_q, tts_r, cd, pre


def create_outro(title):
    print(">> Generando outro...")
    dur = 7.0

    def make_frame(t):
        img = animated_bg_frame(t)
        fade = min(1.0, t / 0.8)

        # Glow central
        img = _draw_glow_circle(img, W//2, 500, 120, C_ACCENT, int(40*fade))
        img = _draw_glow_circle(img, W//2, 500, 60, C_ACCENT2, int(60*fade))

        # Texto "Eso es todo"
        if fade > 0.2:
            f2 = min(1.0, (fade-0.2)/0.5)
            draw_text_pro(img, "Eso es todo!", SAFE_X, int(550 + 30*(1-f2)), SAFE_W,
                         font_size=60, bold=True, align="center",
                         color=(255,255,255,int(255*f2)))

        # CTA cards
        if t > 1.0:
            f3 = min(1.0, (t-1.0)/0.6)
            cy = 720
            img = draw_glass_card(img, SAFE_X, cy, SAFE_W, 280, radius=24,
                                  fill=C_ACCENT+(int(20*f3),),
                                  border=C_ACCENT+(int(60*f3),))
            ctas = ["LIKE si te gusto", "COMENTA tu puntaje", "COMPARTE con amigos", "SIGUEME para mas"]
            icons = [">>", ">>", ">>", ">>"]
            for i, (cta_text, icon) in enumerate(zip(ctas, icons)):
                delay = 1.2 + i * 0.2
                if t < delay: continue
                fc = min(1.0, (t - delay) / 0.4)
                iy = cy + 25 + i * 62
                draw_text_pro(img, f"  {cta_text}", SAFE_X+30, iy, SAFE_W-60,
                             font_size=38, bold=True,
                             color=C_ACCENT+(int(255*fc),))

        # Texto final
        if t > 3.0:
            f4 = min(1.0, (t-3.0)/0.5)
            draw_text_pro(img, "Mas quizzes proximamente!", SAFE_X, 1100, SAFE_W,
                         font_size=36, align="center",
                         color=C_SUBTEXT+(int(200*f4),))

        return np.array(img.convert("RGB"))

    clip = VideoClip(make_frame, duration=dur).with_fps(FPS)
    tts_path = tts(f"Eso es todo por hoy! Si te gusto este quiz de {title}, dale like, comenta tu puntaje, comparte y sigueme para mas quizzes. Nos vemos pronto!", "outro.mp3")
    return clip, tts_path


# ═══════════════════════════════════════
#  ENSAMBLAJE
# ═══════════════════════════════════════
def assemble(title, intro, questions, outro):
    print("\n>> Ensamblando video final...")
    intro_v, intro_tts = intro
    outro_v, outro_tts = outro

    tictac = AudioFileClip(str(ASSETS_DIR / "tictac.mp3"))
    exito = AudioFileClip(str(ASSETS_DIR / "exito.wav"))
    musica = AudioFileClip(str(ASSETS_DIR / "musica_fondo.mp3"))

    videos, audios = [], []
    ct = 0.0

    # Intro
    videos.append(intro_v)
    audios.append(AudioFileClip(str(intro_tts)).with_start(0.3))
    ct += 5.0

    # Preguntas
    for qv, tq, tr, cd, pre in questions:
        videos.append(qv)
        audios.append(AudioFileClip(str(tq)).with_start(ct + 0.2))
        tc_loop = tictac.with_effects([afx.AudioLoop(duration=cd), afx.MultiplyVolume(0.25)])
        audios.append(tc_loop.with_start(ct + pre))
        rs = ct + pre + cd
        audios.append(exito.with_effects([afx.MultiplyVolume(0.6)]).with_start(rs))
        audios.append(AudioFileClip(str(tr)).with_start(rs + 0.5))
        ct += 13.0

    # Outro
    videos.append(outro_v)
    audios.append(AudioFileClip(str(outro_tts)).with_start(ct + 0.3))
    ct += 7.0

    final = concatenate_videoclips(videos, method="compose")
    td = final.duration

    # Musica de fondo
    ml = musica.with_effects([afx.AudioLoop(duration=td), afx.MultiplyVolume(0.10)])
    audios.insert(0, ml)

    final = final.with_audio(CompositeAudioClip(audios).with_duration(td))

    out_name = f"quiz_{title.lower().replace(' ', '_')[:30]}.mp4"
    out_path = OUTPUT_DIR / out_name
    print(f"\n>> Renderizando -> {out_path}")
    print(f"   Duracion: {td:.1f}s | {W}x{H} | {FPS}fps\n")

    final.write_videofile(str(out_path), fps=FPS, codec="libx264",
                          audio_codec="aac", audio_bitrate="192k",
                          preset="medium", threads=4, logger="bar")
    print(f"\n>> Video listo: {out_path}")
    return out_path


# ═══════════════════════════════════════
#  INPUT
# ═══════════════════════════════════════
def get_data():
    print("=" * 60)
    print("  GENERADOR DE VIDEOS QUIZ PRO")
    print("  TikTok / YouTube Shorts")
    print("=" * 60 + "\n")

    global PEXELS_API_KEY
    if not PEXELS_API_KEY:
        k = input("API Key de Pexels (Enter para omitir): ").strip()
        if k: PEXELS_API_KEY = k
        else: print("   -> Fondos degradados animados\n")

    title = input("Titulo del quiz: ").strip() or "Quiz General"
    print()

    questions = []
    for i in range(1, 7):
        print(f"--- Pregunta {i}/6 ---")
        q = input("   Pregunta: ").strip()
        a = input("   Opcion A: ").strip()
        b = input("   Opcion B: ").strip()
        c = input("   Opcion C: ").strip()
        cr = ""
        while cr not in ("A","B","C"):
            cr = input("   Correcta (A/B/C): ").strip().upper()
        questions.append({"q": q, "opts": [a,b,c], "c": cr})
        print()
    return title, questions


def main():
    ASSETS_DIR.mkdir(exist_ok=True)
    OUTPUT_DIR.mkdir(exist_ok=True)
    check_assets()

    title, questions = get_data()
    print("\nPreparando audios...")
    sanitize_audio()

    print("\nGenerando video...\n")
    intro = create_intro(title)
    qdata = [create_question(i, q["q"], q["opts"], q["c"]) for i, q in enumerate(questions, 1)]
    outro = create_outro(title)
    out = assemble(title, intro, qdata, outro)

    shutil.rmtree(TEMP_DIR, ignore_errors=True)
    print("\nProceso completado!")
    return out


if __name__ == "__main__":
    main()
