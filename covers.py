"""Grafiki (logo A: różowa tarcza z checkiem) w palecie szablonu BleameX (róż #ff6d83, tło #ffe0e6, czarny tekst, Open Sans).
Okładki wpisów 1200x630 (+ Open Graph) i okrągłe ikony kategorii."""
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT = str(Path(__file__).with_name("fonts") / "OpenSans-Variable.ttf")
W, H = 1200, 630
PINK, PINK_BG, BLACK, WHITE = "#ff6d83", "#ffe0e6", "#000000", "#ffffff"
ACCENTS = {}  # zgodność wsteczna – wszystkie kategorie w kolorze szablonu


def _font(size, weight="Bold"):
    f = ImageFont.truetype(FONT, size)
    try:
        f.set_variation_by_name(weight)
    except Exception:
        pass
    return f


def _hex(c, a=255):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) + (a,)


def shield_points(cx, cy, s):
    pts = [(cx - s + 2 * s * t / 100, cy - 0.9 * s - 0.14 * s * math.sin(math.pi * t / 100)) for t in range(101)]
    pts.append((cx + s, cy - 0.1 * s))
    pts += [(cx + s * (1 - t / 100) ** 0.62, cy - 0.1 * s + t / 100 * 1.35 * s) for t in range(1, 101)]
    pts += [(cx - s * (1 - t / 100) ** 0.62, cy - 0.1 * s + t / 100 * 1.35 * s) for t in range(99, -1, -1)]
    pts.append((cx - s, cy - 0.9 * s))
    return pts


def draw_lock(d, cx, cy, s, color, hole):
    bw, bh = s * 0.62, s * 0.5
    bx, by = cx - bw / 2, cy - s * 0.05
    lw = max(2, int(s * 0.08))
    d.arc([cx - s * 0.2, by - s * 0.34, cx + s * 0.2, by + s * 0.06], 180, 360, fill=color, width=lw)
    for sx in (cx - s * 0.2, cx + s * 0.2 - lw):
        d.rectangle([sx, by - s * 0.15, sx + lw, by + 2], fill=color)
    d.rounded_rectangle([bx, by, bx + bw, by + bh], radius=int(s * 0.08), fill=color)
    d.ellipse([cx - s * 0.06, by + bh * 0.3, cx + s * 0.06, by + bh * 0.3 + s * 0.12], fill=hole)
    d.rectangle([cx - s * 0.025, by + bh * 0.45, cx + s * 0.025, by + bh * 0.78], fill=hole)


MARK = Path(__file__).with_name("brand") / "mark-A-1024.png"  # logo A (tarcza z checkiem)
_MARK_CACHE = {}


def _mark(px):
    if px not in _MARK_CACHE:
        _MARK_CACHE[px] = Image.open(MARK).convert("RGBA").resize((px, px), Image.LANCZOS)
    return _MARK_CACHE[px]


def draw_shield(img, cx, cy, s):
    """Logo A: tarcza o szerokości 2*s, wyśrodkowana w (cx, cy)."""
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(glow).polygon(shield_points(cx, cy + 12, s * 1.02), fill=_hex(PINK, 90))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(30)))
    px = int(round(2 * s * 512 / 312))
    img.alpha_composite(_mark(px), (int(cx - px / 2), int(cy + 0.1 * s - px * 261 / 512)))


def draw_check(d, cx, cy, s, color):
    w = max(2, int(s * 0.2))
    pts = [(cx - s * 0.5, cy + s * 0.02), (cx - s * 0.14, cy + s * 0.38), (cx + s * 0.52, cy - s * 0.36)]
    d.line(pts, fill=color, width=w, joint="curve")
    for x, y in (pts[0], pts[2]):
        d.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill=color)


def _wrap(draw, text, font, max_w):
    lines, cur = [], ""
    for w in text.split():
        test = (cur + " " + w).strip()
        if draw.textlength(test, font=font) <= max_w:
            cur = test
        else:
            lines.append(cur)
            cur = w
    return lines + ([cur] if cur else [])


def make_cover(title, label, out_base, accent=None, kind="post"):
    out_base = Path(out_base)
    rnd = random.Random(title)
    img = Image.new("RGBA", (W, H), _hex(PINK_BG))
    d = ImageDraw.Draw(img)
    # miękkie „bąble” jak w grafikach sklepu + kropki
    for _ in range(7):
        r = rnd.randrange(60, 220)
        x, y = rnd.randrange(600, W + 100), rnd.randrange(-100, H + 100)
        d.ellipse([x - r, y - r, x + r, y + r], fill=_hex(WHITE, rnd.randrange(60, 130)))
    for _ in range(40):
        x, y = rnd.randrange(640, W), rnd.randrange(0, H)
        d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=_hex(PINK, 120))
    d.rounded_rectangle([W - 470, 70, W - 70, H - 70], radius=200, fill=_hex(WHITE, 200))
    draw_shield(img, W - 270, 290, 135)
    d = ImageDraw.Draw(img)
    lab = (label or "").upper()
    lf = _font(28, "Bold")
    tw = d.textlength(lab, font=lf)
    d.rounded_rectangle([70, 70, 70 + tw + 48, 70 + 52], radius=26, fill=_hex(PINK))
    d.text((94, 79), lab, font=lf, fill=_hex(WHITE))
    size = 62 if kind == "post" else 74
    while True:
        tf = _font(size, "ExtraBold")
        lines = _wrap(d, title, tf, 620)
        if len(lines) <= 4 or size <= 40:
            break
        size -= 4
    y = 160 if len(lines) >= 4 else 190
    for ln in lines:
        d.text((70, y), ln, font=tf, fill=_hex(BLACK))
        y += int(size * 1.2)
    bf = _font(28, "Bold")
    d.text((70, H - 78), "tarczasieci.pl", font=bf, fill=_hex(PINK))
    d.text((70 + d.textlength("tarczasieci.pl", font=bf) + 16, H - 78), "·  Bezpieczny internet",
           font=_font(28, "Regular"), fill=_hex("#333333"))
    rgb = img.convert("RGB")
    out_base.parent.mkdir(parents=True, exist_ok=True)
    rgb.save(out_base.with_suffix(".jpg"), quality=86, optimize=True, progressive=True)
    rgb.save(out_base.with_suffix(".webp"), quality=82, method=6)
    rgb.resize((600, 315), Image.LANCZOS).save(str(out_base) + "-600.webp", quality=82, method=6)


def make_icon(kind, out_png, size=400):
    """Okrągła ikona kategorii (multicolumn, image_ratio: circle)."""
    S = size * 2
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([0, 0, S, S], fill=_hex(PINK))
    c, w, lw = S / 2, _hex(WHITE), int(S * 0.045)
    if kind == "oszustwa":  # trójkąt ostrzegawczy
        d.polygon([(c, S * .22), (S * .8, S * .74), (S * .2, S * .74)], outline=w, width=lw)
        d.line([(c, S * .4), (c, S * .58)], fill=w, width=lw)
        d.ellipse([c - lw * .7, S * .64 - lw * .7, c + lw * .7, S * .64 + lw * .7], fill=w)
    elif kind == "phishing":  # koperta z haczykiem
        d.rounded_rectangle([S * .22, S * .32, S * .78, S * .68], radius=int(S * .03), outline=w, width=lw)
        d.line([(S * .22, S * .34), (c, S * .52), (S * .78, S * .34)], fill=w, width=lw, joint="curve")
    elif kind == "seniorzy":  # słuchawka telefonu / serce
        d.pieslice([S * .26, S * .3, S * .52, S * .56], 180, 360, fill=w)
        d.pieslice([S * .48, S * .3, S * .74, S * .56], 180, 360, fill=w)
        d.polygon([(S * .26, S * .43), (S * .74, S * .43), (c, S * .76)], fill=w)
    elif kind == "mlodzi":  # dymek czatu
        d.rounded_rectangle([S * .2, S * .27, S * .8, S * .63], radius=int(S * .09), fill=w)
        d.polygon([(S * .32, S * .6), (S * .3, S * .76), (S * .46, S * .62)], fill=w)
        for i in range(3):
            x = S * (.36 + i * .14)
            d.ellipse([x - S * .035, S * .41, x + S * .035, S * .48], fill=_hex(PINK))
    else:  # tarcza z checkiem (logo A)
        m = Image.open(MARK.with_name("mark-A-white-1024.png")).convert("RGBA").resize((int(S * .74),) * 2, Image.LANCZOS)
        img.alpha_composite(m, (int(c - S * .37), int(c - S * .37 * 261 / 256)))
    img.resize((size, size), Image.LANCZOS).save(out_png)


def make_logo(out_png, size=512):
    S = size * 2
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(img).rounded_rectangle([0, 0, S, S], radius=S // 4, fill=_hex(PINK_BG))
    draw_shield(img, S / 2, S * 0.5, S * 0.33)
    img.resize((size, size), Image.LANCZOS).save(out_png)


if __name__ == "__main__":
    here = Path(__file__).parent / "static" / "img"
    make_logo(here / "logo-512.png", 512)
    make_logo(here / "apple-touch-icon.png", 180)
    make_logo(here / "favicon-32.png", 32)
    for k in ["oszustwa", "phishing", "seniorzy", "mlodzi", "porady-vpn"]:
        make_icon(k, here / f"ikona-{k}.png", 240)
    make_cover("Oszustwo na BLIK: „Pożycz 500 zł, oddam jutro” – jak działa i jak się bronić", "Oszustwa", "/tmp/test-cover")
    print("ok")


def make_wordmark(out_png, h=88):
    """Logo poziome do nagłówka (2x: 340x88 -> wyświetlane 170x44)."""
    f = _font(int(h * 0.46), "ExtraBold")
    tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    t1, t2 = "Tarcza", " Sieci"
    w = int(h * 1.0 + tmp.textlength(t1 + t2, font=f) + 8)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    s = h * 0.36
    d.polygon(shield_points(h * 0.42, h * 0.5, s), fill=_hex(PINK))
    draw_lock(d, h * 0.42, h * 0.5, s, _hex(WHITE), _hex(PINK))
    y = (h - f.getbbox("Tg")[3]) / 2 - 2
    d.text((h * 0.9, y), t1, font=f, fill=_hex(BLACK))
    d.text((h * 0.9 + d.textlength(t1, font=f), y), t2, font=f, fill=_hex(PINK))
    img.save(out_png)
    return img.size


def make_hero(out_base, w=1300, h=1066):
    """Grafika do sekcji hero-image (image-with-text) w palecie szablonu."""
    rnd = random.Random("hero")
    img = Image.new("RGBA", (w, h), _hex(PINK_BG))
    d = ImageDraw.Draw(img)
    for _ in range(10):
        r = rnd.randrange(80, 260)
        x, y = rnd.randrange(0, w), rnd.randrange(0, h)
        d.ellipse([x - r, y - r, x + r, y + r], fill=_hex(WHITE, rnd.randrange(70, 150)))
    for _ in range(70):
        x, y = rnd.randrange(0, w), rnd.randrange(0, h)
        d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=_hex(PINK, 130))
    d.ellipse([w / 2 - 420, h / 2 - 420, w / 2 + 420, h / 2 + 420], fill=_hex(WHITE, 230))
    draw_shield(img, w / 2, h / 2 + 10, 250)
    d = ImageDraw.Draw(img)
    for (x, y, t) in [(160, 210, "BLIK"), (930, 180, "SMS"), (120, 820, "Wi-Fi"), (960, 860, "PESEL")]:
        f = _font(44, "Bold")
        tw = d.textlength(t, font=f)
        d.rounded_rectangle([x, y, x + tw + 56, y + 76], radius=38, fill=_hex(WHITE), outline=_hex(PINK), width=4)
        d.text((x + 28, y + 12), t, font=f, fill=_hex(BLACK))
    rgb = img.convert("RGB")
    out_base = Path(out_base)
    out_base.parent.mkdir(parents=True, exist_ok=True)
    rgb.save(out_base.with_suffix(".webp"), quality=82, method=6)
    rgb.resize((750, int(750 * h / w)), Image.LANCZOS).save(str(out_base) + "-750.webp", quality=82, method=6)
