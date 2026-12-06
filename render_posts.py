#!/usr/bin/env python3
"""
Grafiki na Instagram (Reels / Stories, 1080x1920) dla bajek "Світ Казок".

  python3 render_posts.py template        -> graphics/template.png (pusty szablon)
  python3 render_posts.py story ua1       -> graphics/ua1.png
  python3 render_posts.py all             -> wszystkie bajki (równolegle)

Dane (teksty, ilustracje, ikona) są czytane z projektu aplikacji, domyślnie
~/Desktop/FairyTalesUA. Inna lokalizacja: FAIRYTALES_APP=/ścieżka/do/FairyTalesUA

Szablon (tło, ramka na ilustrację, karta na tekst) jest rysowany raz,
a tytuł, ilustracja i tekst są wstawiane w pola zdefiniowane w LAYOUT.
"""
import json
import os
import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(os.environ.get("FAIRYTALES_APP", Path.home() / "Desktop" / "FairyTalesUA")).expanduser()
APP = ROOT / "FairyTalesUA"
STORIES = APP / "Resources" / "stories_ua.json"
IMAGES = APP / "Assets.xcassets" / "LargeImages"
OUT = Path(__file__).resolve().parent / "graphics"

FONT = "/System/Library/Fonts/SFNSRounded.ttf"
ICON = APP / "Assets.xcassets" / "AppIcon.appiconset" / "app_icon_ua.png"
BRAND = ("Світ", "Казок")   # jak na ikonie: "Світ" biały, "Казок" złoty


def _cta():
    """Zachęta do pobrania aplikacji, bez nazwy platformy (iOS/Android).
    Liczba bajek brana z aplikacji, zaokrąglona w dół do setek."""
    count = len(json.loads(STORIES.read_text(encoding="utf-8"))["stories"])
    hundreds = count // 100 * 100
    return f"Завантаж додаток – {'понад ' if count > hundreds else ''}{hundreds} казок!"


CTA = _cta()

W, H = 1080, 1920
# Pola, które wypełnia skrypt (x0, y0, x1, y1). Zostawiony margines u góry/dołu
# na interfejs Instagrama (nazwa profilu, podpis, przyciski).
LAYOUT = {
    "brand": (0, 110, W, 240),            # ikona + nazwa aplikacji
    "title": (115, 262, W - 115, 392),
    "image": (160, 420, W - 160, 1180),   # 760 x 760
    "text_card": (70, 1218, W - 70, 1778),
}
RADIUS_IMAGE = 44
RADIUS_CARD = 40

# Kolory wzięte z ikony aplikacji: granatowe nocne niebo, złoto, bladoniebieski księżyc
BG_TOP = (3, 10, 52)
BG_BOTTOM = (10, 36, 102)
GOLD = (253, 193, 0)
GOLD_LIGHT = (255, 224, 102)
GOLD_DARK = (240, 150, 20)
MOON = (164, 213, 252)
CARD = (255, 249, 236)
TEXT = (14, 28, 78)


def font(size, weight="Regular"):
    f = ImageFont.truetype(FONT, size)
    f.set_variation_by_name(weight)
    return f


def vertical_gradient(size, top, bottom):
    w, h = size
    grad = Image.new("RGB", (1, h))
    for y in range(h):
        t = y / (h - 1)
        grad.putpixel((0, y), tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)))
    return grad.resize((w, h))


def horizontal_gradient(size, left, right):
    w, h = size
    grad = Image.new("RGB", (w, 1))
    for x in range(w):
        t = x / (w - 1)
        grad.putpixel((x, 0), tuple(int(left[i] + (right[i] - left[i]) * t) for i in range(3)))
    return grad.resize((w, h))


def rounded_mask(size, radius):
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), radius, fill=255)
    return m


def drop_shadow(canvas, box, radius, blur=30, offset=14, alpha=110):
    x0, y0, x1, y1 = box
    sh = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((x0, y0 + offset, x1, y1 + offset), radius, fill=(8, 6, 30, alpha))
    canvas.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)))


def draw_star(d, cx, cy, r, color):
    # czteroramienna gwiazdka
    pts = [(cx, cy - r), (cx + r * 0.25, cy - r * 0.25), (cx + r, cy), (cx + r * 0.25, cy + r * 0.25),
           (cx, cy + r), (cx - r * 0.25, cy + r * 0.25), (cx - r, cy), (cx - r * 0.25, cy - r * 0.25)]
    d.polygon(pts, fill=color)


def load_icon(size):
    icon = Image.open(ICON).convert("RGBA")
    icon = icon.crop((14, 14, icon.width - 14, icon.height - 14))   # obcięcie czarnych narożników
    icon = icon.resize((size, size), Image.LANCZOS)
    icon.putalpha(rounded_mask((size, size), int(size * 0.225)))
    return icon


def make_template():
    img = vertical_gradient((W, H), BG_TOP, BG_BOTTOM).convert("RGBA")

    # miękkie poświaty (niebieska od księżyca, ciepła złota na dole)
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((620, -260, 1400, 520), fill=(*MOON, 55))
    gd.ellipse((-300, 1500, 700, 2300), fill=(*GOLD, 35))
    gd.ellipse((-200, 500, 400, 1100), fill=(60, 90, 200, 50))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(170)))

    # gwiazdy (stałe ziarno -> identyczne tło dla każdej bajki)
    rnd = random.Random(7)
    stars = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(stars)
    for _ in range(160):
        x, y = rnd.randint(0, W), rnd.randint(0, H)
        r = rnd.choice([1, 1, 1.5, 2, 2.5])
        col = rnd.choice([(255, 255, 255), (200, 225, 255), GOLD_LIGHT])
        sd.ellipse((x - r, y - r, x + r, y + r), fill=(*col, rnd.randint(80, 220)))
    for x, y, r in [(70, 300, 15), (1012, 330, 12), (52, 1196, 11), (1026, 1200, 14), (120, 1850, 10), (980, 1860, 12)]:
        draw_star(sd, x, y, r, (*GOLD_LIGHT, 240))
    img.alpha_composite(stars)

    # księżyc w pełni z poświatą, jak na ikonie
    moon = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    md = ImageDraw.Draw(moon)
    md.ellipse((928, 108, 1028, 208), fill=(*MOON, 110))
    img.alpha_composite(moon.filter(ImageFilter.GaussianBlur(22)))
    md = ImageDraw.Draw(img)
    md.ellipse((942, 122, 1014, 194), fill=(206, 232, 255))
    md.ellipse((960, 140, 978, 158), fill=(180, 212, 246))
    md.ellipse((984, 162, 996, 174), fill=(184, 215, 248))

    d = ImageDraw.Draw(img)

    # nagłówek: ikona aplikacji, pod nią nazwa i złota pigułka z zachętą do pobrania
    bx0, by0, _, by1 = LAYOUT["brand"]
    isz = by1 - by0
    bf = font(64, "Heavy")
    cf = font(29, "Bold")
    w1 = d.textlength(BRAND[0] + " ", font=bf)
    w2 = d.textlength(BRAND[1], font=bf)
    pill_w, pill_h = int(d.textlength(CTA, font=cf) + 48), 52
    gap = 28
    total = isz + gap + max(w1 + w2, pill_w)
    ix = int((W - total) / 2)
    drop_shadow(img, (ix, by0, ix + isz, by1), int(isz * 0.225), blur=18, offset=8, alpha=150)
    img.alpha_composite(load_icon(isz), (ix, by0))
    tx = ix + isz + gap
    ny = by0 + 36
    d.text((tx, ny + 5), BRAND[0] + " " + BRAND[1], font=bf, fill=(2, 8, 40), anchor="lm")
    d.text((tx, ny), BRAND[0], font=bf, fill="white", anchor="lm")
    d.text((tx + w1, ny), BRAND[1], font=bf, fill=GOLD, anchor="lm")
    py0 = by1 - pill_h
    pill = vertical_gradient((pill_w, pill_h), GOLD_LIGHT, GOLD).convert("RGBA")
    pill.putalpha(rounded_mask((pill_w, pill_h), pill_h // 2))
    drop_shadow(img, (tx, py0, tx + pill_w, by1), pill_h // 2, blur=12, offset=6, alpha=140)
    img.alpha_composite(pill, (tx, py0))
    d.text((tx + pill_w / 2, py0 + pill_h / 2), CTA, font=cf, fill=TEXT, anchor="mm")

    # ramka na ilustrację (pusta), złoty gradient
    x0, y0, x1, y1 = LAYOUT["image"]
    frame = (x0 - 10, y0 - 10, x1 + 10, y1 + 10)
    drop_shadow(img, frame, RADIUS_IMAGE + 10, alpha=160)
    fw, fh = frame[2] - frame[0], frame[3] - frame[1]
    border = vertical_gradient((fw, fh), GOLD_LIGHT, GOLD_DARK).convert("RGBA")
    border.putalpha(rounded_mask((fw, fh), RADIUS_IMAGE + 10))
    img.alpha_composite(border, frame[:2])
    d.rounded_rectangle(LAYOUT["image"], RADIUS_IMAGE, fill=(16, 34, 96))

    # karta na tekst (pusta) ze złotą gwiazdką u góry
    drop_shadow(img, LAYOUT["text_card"], RADIUS_CARD, alpha=160)
    d.rounded_rectangle(LAYOUT["text_card"], RADIUS_CARD, fill=CARD)
    cy0 = LAYOUT["text_card"][1]
    d.rounded_rectangle((W / 2 - 90, cy0 + 30, W / 2 - 28, cy0 + 35), 3, fill=GOLD)
    d.rounded_rectangle((W / 2 + 28, cy0 + 30, W / 2 + 90, cy0 + 35), 3, fill=GOLD)
    draw_star(d, W / 2, cy0 + 32, 15, GOLD_DARK)

    return img


def wrap(draw, text, fnt, max_w):
    lines, line = [], ""
    for word in text.split():
        test = f"{line} {word}".strip()
        if draw.textlength(test, font=fnt) <= max_w:
            line = test
        else:
            if line:
                lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


def fit_text(draw, text, box, sizes, weight, spacing):
    """Największy rozmiar czcionki, przy którym tekst mieści się w polu."""
    x0, y0, x1, y1 = box
    for size in sizes:
        f = font(size, weight)
        lines = wrap(draw, text, f, x1 - x0)
        lh = int(size * spacing)
        if lh * len(lines) <= y1 - y0:
            return f, lines, lh
    return f, lines, lh


def illustration_path(n):
    """Plik ilustracji z katalogu .imageset (PNG, JPG… – według Contents.json)."""
    folder = IMAGES / f"image_{n}.imageset"
    meta = json.loads((folder / "Contents.json").read_text(encoding="utf-8"))
    name = next(i["filename"] for i in meta["images"] if i.get("filename"))
    return folder / name


_TEMPLATE = None


def _render_one(story):
    global _TEMPLATE
    if _TEMPLATE is None:
        _TEMPLATE = make_template()
    path = OUT / f"{story['id']}.png"
    render_story(_TEMPLATE, story).save(path)
    return path


def render_story(template, story):
    img = template.copy()
    d = ImageDraw.Draw(img)
    n = int("".join(c for c in story["id"] if c.isdigit()))

    # tytuł (max 2 linie, wyśrodkowany w pionie)
    tb = LAYOUT["title"]
    f, lines, lh = fit_text(d, story["title"], tb, range(68, 39, -2), "Heavy", 1.15)
    ty = tb[1] + ((tb[3] - tb[1]) - lh * len(lines)) / 2
    for i, line in enumerate(lines):
        y = ty + i * lh + lh / 2
        d.text((W / 2 + 3, y + 4), line, font=f, fill=(2, 8, 40), anchor="mm")
        d.text((W / 2, y), line, font=f, fill="white", anchor="mm")

    # ilustracja
    x0, y0, x1, y1 = LAYOUT["image"]
    pic = Image.open(illustration_path(n)).convert("RGBA")
    pic = pic.resize((x1 - x0, y1 - y0), Image.LANCZOS)
    pic.putalpha(rounded_mask(pic.size, RADIUS_IMAGE))
    img.alpha_composite(pic, (x0, y0))

    # tekst bajki
    cx0, cy0, cx1, cy1 = LAYOUT["text_card"]
    inner = (cx0 + 44, cy0 + 64, cx1 - 44, cy1 - 36)
    f, lines, lh = fit_text(d, story["text"], inner, range(38, 21, -1), "Medium", 1.32)
    ty = inner[1] + ((inner[3] - inner[1]) - lh * len(lines)) / 2
    for i, line in enumerate(lines):
        d.text((inner[0], ty + i * lh), line, font=f, fill=TEXT)

    return img.convert("RGB")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    cmd = sys.argv[1] if len(sys.argv) > 1 else "template"
    template = make_template()
    if cmd == "template":
        template.convert("RGB").save(OUT / "template.png")
        print(OUT / "template.png")
        return
    stories = json.loads(STORIES.read_text(encoding="utf-8"))["stories"]
    if cmd == "story":
        stories = [s for s in stories if s["id"] in sys.argv[2:]]
    from multiprocessing import Pool
    with Pool() as pool:
        for path in pool.imap(_render_one, stories, chunksize=4):
            print(path)


if __name__ == "__main__":
    main()
