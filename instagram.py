#!/usr/bin/env python3
"""
Materiały na Instagram dla bajek "Світ Казок": posty (4:5) i rolki (Reels 9:16).

  python3 instagram.py posts ua1 ua2     -> posts/ua1.jpg, posts/ua2.jpg
  python3 instagram.py reels ua1 ua2     -> reels/ua1.mp4
  python3 instagram.py captions          -> captions/ua1.txt ... (opis pod post / rolkę)
  python3 instagram.py catalog           -> catalog.js (lista bajek dla index.html)
  python3 instagram.py all               -> wszystko dla wszystkich bajek

Formaty (zalecane przez Instagram):
  Post   – 1080x1350 (4:5), jedna grafika: nagłówek, tytuł, ilustracja, pod nią tekst bajki.
           Ważne elementy trzymają się środka 1012 px, więc siatka profilu (3:4) ich nie ucina.
  Rolka  – 1080x1920 (9:16), jedna grafika (jak post) + pasek postępu; H.264 + AAC, 24 fps,
           z pełnym nagraniem bajki
           (najdłuższe ma ~2:12, Reels pozwala do 3 min). Treść poza strefami,
           które zasłania interfejs Instagrama (góra, dół z podpisem, przyciski po prawej).

Wspólne elementy (kolory, czcionka, ikona, zachęta) pochodzą z render_posts.py.
"""
import json
import os
import random
import subprocess
import sys
import tempfile
from multiprocessing import Pool
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

import render_posts as base
from render_posts import (BRAND, CARD, CTA, GOLD, GOLD_DARK, GOLD_LIGHT, MOON, STORIES, TEXT,
                          draw_star, drop_shadow, fit_text, font, illustration_path, load_icon,
                          rounded_mask, vertical_gradient)

HERE = Path(__file__).resolve().parent
AUDIO = HERE / "audio"
POSTS = HERE / "posts"
REELS = HERE / "reels"
CAPTIONS = HERE / "captions"

SHADOW = (2, 8, 40)
FRAME_BG = (16, 34, 96)


# ---------- wspólne elementy ----------

def background(w, h, seed=7):
    """Granatowe nocne niebo z gwiazdami i księżycem, jak na ikonie aplikacji."""
    img = vertical_gradient((w, h), base.BG_TOP, base.BG_BOTTOM).convert("RGBA")
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((w - 460, -260, w + 320, 520), fill=(*MOON, 55))
    gd.ellipse((-300, h - 420, 700, h + 380), fill=(*GOLD, 35))
    gd.ellipse((-200, h * 0.3, 400, h * 0.3 + 600), fill=(60, 90, 200, 50))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(170)))

    rnd = random.Random(seed)
    stars = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(stars)
    for _ in range(int(160 * h / 1920)):
        x, y = rnd.randint(0, w), rnd.randint(0, h)
        r = rnd.choice([1, 1, 1.5, 2, 2.5])
        col = rnd.choice([(255, 255, 255), (200, 225, 255), GOLD_LIGHT])
        sd.ellipse((x - r, y - r, x + r, y + r), fill=(*col, rnd.randint(80, 220)))
    img.alpha_composite(stars)
    return img


def moon(img, cx, cy, r=36):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).ellipse((cx - r - 14, cy - r - 14, cx + r + 14, cy + r + 14), fill=(*MOON, 110))
    img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(22)))
    d = ImageDraw.Draw(img)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(206, 232, 255))
    d.ellipse((cx - r * 0.5, cy - r * 0.5, cx, cy), fill=(180, 212, 246))
    d.ellipse((cx + r * 0.17, cy + r * 0.11, cx + r * 0.5, cy + r * 0.44), fill=(184, 215, 248))


def sparkles(img, points):
    d = ImageDraw.Draw(img)
    for x, y, r in points:
        draw_star(d, x, y, r, (*GOLD_LIGHT, 240))


def gold_pill(img, box, text, fnt):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    pill = vertical_gradient((w, h), GOLD_LIGHT, GOLD).convert("RGBA")
    pill.putalpha(rounded_mask((w, h), h // 2))
    drop_shadow(img, box, h // 2, blur=12, offset=6, alpha=140)
    img.alpha_composite(pill, (x0, y0))
    ImageDraw.Draw(img).text(((x0 + x1) / 2, (y0 + y1) / 2), text, font=fnt, fill=TEXT, anchor="mm")


def header(img, y0, icon_size, name_size, cta_size, cta=CTA):
    """Ikona aplikacji + nazwa + złota pigułka z zachętą, wyśrodkowane."""
    d = ImageDraw.Draw(img)
    w = img.width
    bf, cf = font(name_size, "Heavy"), font(cta_size, "Bold")
    w1 = d.textlength(BRAND[0] + " ", font=bf)
    w2 = d.textlength(BRAND[1], font=bf)
    pill_h = int(cta_size * 1.8)
    pill_w = int(d.textlength(cta, font=cf) + cta_size * 1.65)
    gap = int(icon_size * 0.21)
    ix = int((w - (icon_size + gap + max(w1 + w2, pill_w))) / 2)
    y1 = y0 + icon_size
    drop_shadow(img, (ix, y0, ix + icon_size, y1), int(icon_size * 0.225), blur=18, offset=8, alpha=150)
    img.alpha_composite(load_icon(icon_size), (ix, y0))
    tx = ix + icon_size + gap
    ny = y0 + (icon_size - pill_h) / 2 - 4
    d.text((tx, ny + 5), BRAND[0] + " " + BRAND[1], font=bf, fill=SHADOW, anchor="lm")
    d.text((tx, ny), BRAND[0], font=bf, fill="white", anchor="lm")
    d.text((tx + w1, ny), BRAND[1], font=bf, fill=GOLD, anchor="lm")
    gold_pill(img, (tx, y1 - pill_h, tx + pill_w, y1), cta, cf)


def title(img, story, box, sizes):
    d = ImageDraw.Draw(img)
    f, lines, lh = fit_text(d, story["title"], box, sizes, "Heavy", 1.15)
    cx = (box[0] + box[2]) / 2
    ty = box[1] + ((box[3] - box[1]) - lh * len(lines)) / 2
    for i, line in enumerate(lines):
        y = ty + i * lh + lh / 2
        d.text((cx + 3, y + 4), line, font=f, fill=SHADOW, anchor="mm")
        d.text((cx, y), line, font=f, fill="white", anchor="mm")


def framed_illustration(img, story, box, radius=44, border=10):
    x0, y0, x1, y1 = box
    frame = (x0 - border, y0 - border, x1 + border, y1 + border)
    drop_shadow(img, frame, radius + border, alpha=160)
    fw, fh = frame[2] - frame[0], frame[3] - frame[1]
    gold = vertical_gradient((fw, fh), GOLD_LIGHT, GOLD_DARK).convert("RGBA")
    gold.putalpha(rounded_mask((fw, fh), radius + border))
    img.alpha_composite(gold, frame[:2])
    n = int("".join(c for c in story["id"] if c.isdigit()))
    pic = Image.open(illustration_path(n)).convert("RGBA").resize((x1 - x0, y1 - y0), Image.LANCZOS)
    pic.putalpha(rounded_mask(pic.size, radius))
    img.alpha_composite(pic, (x0, y0))


def text_card(img, story, box, sizes, radius=40):
    d = ImageDraw.Draw(img)
    drop_shadow(img, box, radius, alpha=160)
    d.rounded_rectangle(box, radius, fill=CARD)
    cx = (box[0] + box[2]) / 2
    d.rounded_rectangle((cx - 90, box[1] + 30, cx - 28, box[1] + 35), 3, fill=GOLD)
    d.rounded_rectangle((cx + 28, box[1] + 30, cx + 90, box[1] + 35), 3, fill=GOLD)
    draw_star(d, cx, box[1] + 32, 15, GOLD_DARK)
    inner = (box[0] + 48, box[1] + 68, box[2] - 48, box[3] - 40)
    f, lines, lh = fit_text(d, story["text"], inner, sizes, "Medium", 1.32)
    ty = inner[1] + ((inner[3] - inner[1]) - lh * len(lines)) / 2
    for i, line in enumerate(lines):
        d.text((inner[0], ty + i * lh), line, font=f, fill=TEXT)


# ---------- post: jedna grafika 1080x1350 (4:5) ----------

PW, PH = 1080, 1350


def post_image(story):
    img = background(PW, PH)
    moon(img, PW - 84, 84, 28)
    sparkles(img, [(60, 200, 12), (PW - 60, 200, 11)])
    header(img, 36, 100, 50, 22)
    title(img, story, (100, 150, PW - 100, 232), range(50, 31, -2))
    framed_illustration(img, story, (300, 256, PW - 300, 736), radius=34, border=8)   # 480 x 480
    text_card(img, story, (50, 768, PW - 50, PH - 36), range(34, 17, -1))
    return img.convert("RGB")


def render_post(story):
    POSTS.mkdir(parents=True, exist_ok=True)
    path = POSTS / f"{story['id']}.jpg"
    post_image(story).save(path, quality=80, optimize=True, progressive=True, subsampling="4:2:0")
    return path


# ---------- rolka: 1080x1920 (9:16) ----------

RW, RH = 1080, 1920
# Strefy Reels: górne ~120 px (nagłówek "Rolki", aparat) i dolne ~200 px (nazwa profilu,
# podpis) zostają wolne; tekst kończy się na 1700 px. Przyciski po prawej zachodzą
# najwyżej na margines karty. Okładka w siatce profilu to środkowy kadr 3:4 (y 240–1680).
REEL_PROGRESS_Y = 1010
# Koder wideo: libx264 (kadr jest statyczny poza paskiem, więc koduje się szybko i mało waży).
VIDEO_CODEC = ["-c:v", "libx264", "-preset", "veryfast", "-tune", "stillimage", "-crf", "26", "-threads", "2"]


def reel_frame(story):
    img = background(RW, RH)
    moon(img, RW - 96, 190, 32)
    sparkles(img, [(64, 330, 13), (RW - 64, 330, 12), (60, 1820, 11), (RW - 60, 1840, 13)])
    header(img, 130, 116, 56, 25)
    title(img, story, (100, 266, RW - 100, 370), range(58, 35, -2))
    framed_illustration(img, story, (240, 396, RW - 240, 976), radius=38, border=9)   # 600 x 600
    d = ImageDraw.Draw(img)
    # tło paska postępu (sam pasek rysuje ffmpeg w trakcie nagrania)
    d.rounded_rectangle((150, REEL_PROGRESS_Y, RW - 150, REEL_PROGRESS_Y + 10), 5, fill=(52, 72, 140))
    text_card(img, story, (60, 1046, RW - 60, 1700), range(36, 19, -1))
    return img.convert("RGB")


def audio_duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", str(path)], capture_output=True, text=True, check=True)
    return float(out.stdout.strip())


def render_reel(story):
    REELS.mkdir(parents=True, exist_ok=True)
    audio = AUDIO / f"{story['id']}.mp3"
    frame = reel_frame(story)
    dur = audio_duration(audio)
    out = REELS / f"{story['id']}.mp4"
    with tempfile.TemporaryDirectory() as tmp:
        png, bar = Path(tmp) / "frame.png", Path(tmp) / "bar.png"
        frame.save(png)
        # złoty pasek postępu: wysuwa się zza lewej krawędzi w tempie nagrania,
        # a lewy pas kadru (x < 150) jest nakładany z powrotem, żeby go zakryć
        bw, y = RW - 300, REEL_PROGRESS_Y
        b = Image.new("RGBA", (bw, 10), (0, 0, 0, 0))
        ImageDraw.Draw(b).rounded_rectangle((0, 0, bw - 1, 9), 5, fill=(*GOLD, 255))
        b.save(bar)
        # klatka i pasek są dekodowane raz i powielane filtrem loop; pasek jest liczony
        # 5x na sekundę (przesuwa się ~10 px/s, czyli o 2 px na krok), a do 24 fps
        # klatki powiela filtr fps – kilka razy szybciej niż składanie każdej klatki
        frames = int(dur * 5) + 5
        rep = f"loop=loop={frames}:size=1:start=0,setpts=N/5/TB"
        fc = (f"[0:v]format=yuv420p,{rep},split[bg][src];[src]crop=150:10:0:{y}[left];"
              f"[1:v]format=yuva420p,{rep}[bar];"
              f"[bg][bar]overlay=x='150-{bw}+{bw}*t/{dur:.3f}':y={y}:eval=frame:format=yuv420[moving];"
              f"[moving][left]overlay=0:{y},fps=24[v]")
        subprocess.run([
            "ffmpeg", "-v", "error", "-y", "-filter_complex_threads", "1",
            "-i", str(png), "-i", str(bar),
            "-i", str(audio),
            "-filter_complex", fc, "-map", "[v]", "-map", "2:a",
            *VIDEO_CODEC, "-profile:v", "high", "-pix_fmt", "yuv420p", "-r", "24", "-g", "1800",
            "-c:a", "aac", "-b:a", "32k", "-ar", "24000", "-ac", "1",
            "-t", f"{dur:.3f}", "-movflags", "+faststart", str(out),
        ], check=True)
    return out


# ---------- opisy ----------

HASHTAGS = "#казки #казкиукраїнською #казкадлядітей #казкананіч #дитячіказки #аудіоказка #світказок"


def caption(story):
    return (f"{story['title']}\n\n{story['text']}\n\n"
            f"✨ {CTA.replace('Завантаж', 'Завантажуй')} Посилання в профілі.\n\n{HASHTAGS}\n")


def render_caption(story):
    CAPTIONS.mkdir(parents=True, exist_ok=True)
    path = CAPTIONS / f"{story['id']}.txt"
    path.write_text(caption(story), encoding="utf-8")
    return path


def write_catalog(stories):
    """catalog.js dla strony index.html: numer i tytuł każdej bajki."""
    items = [[s["id"], s["title"]] for s in stories]
    js = "const stories = " + json.dumps(items, ensure_ascii=False, separators=(",", ":")) + ";\n"
    (HERE / "catalog.js").write_text(js, encoding="utf-8")
    return HERE / "catalog.js"


def _all(story):
    return [render_post(story), render_reel(story), render_caption(story)]


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "all"
    stories = json.loads(STORIES.read_text(encoding="utf-8"))["stories"]
    if cmd == "catalog":
        print(write_catalog(stories))
        return
    if sys.argv[2:]:
        stories = [s for s in stories if s["id"] in sys.argv[2:]]
    job = {"posts": render_post, "reels": render_reel, "captions": render_caption, "all": _all}[cmd]
    with Pool() as pool:
        for i, res in enumerate(pool.imap_unordered(job, stories), 1):
            print(f"[{i}/{len(stories)}] {res}", flush=True)
    if cmd == "all" and not sys.argv[2:]:
        print(write_catalog(stories))


if __name__ == "__main__":
    main()
