"""Grafiki w palecie v2 (granat #0b1f3a, morski #0f766e, turkus #5ef0e0, CTA #ff9f1c; logo V1: tarcza z checkiem).
Okładki wpisów 1200x630 (+ Open Graph) i okrągłe ikony kategorii."""
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT = str(Path(__file__).with_name("fonts") / "OpenSans-Variable.ttf")
W, H = 1200, 630
NAVY, NAVY2, TEAL, TURQ, CTA, MINT, BLACK, WHITE = "#0b1f3a", "#163866", "#0f766e", "#5ef0e0", "#ff9f1c", "#e6f6f4", "#0b1f3a", "#ffffff"
PINK, PINK_BG = TEAL, MINT  # zgodność wsteczna (stare nazwy)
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


MARK = Path(__file__).with_name("brand") / "mark-v2-light-1024.png"  # logo V1: granatowa tarcza, turkusowy check
MARK_DARK = MARK.with_name("mark-v2-dark-1024.png")  # wariant na ciemne tło
MARK_WHITE = MARK.with_name("mark-v2-white-1024.png")
_MARK_CACHE = {}


def _mark(px, path=None):
    path = path or MARK
    if (px, path) not in _MARK_CACHE:
        _MARK_CACHE[(px, path)] = Image.open(path).convert("RGBA").resize((px, px), Image.LANCZOS)
    return _MARK_CACHE[(px, path)]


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


def _vgrad(w, h, top, bottom):
    """pionowo-ukośny gradient (granat jaśniejszy w lewym górnym rogu)."""
    a, b = _hex(top), _hex(bottom)
    base = Image.new("RGBA", (w, h))
    px = base.load()
    for y in range(h):
        for x in range(0, w, 4):
            t = min(1, (x / w * 0.45 + y / h * 0.55))
            c = tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3)) + (255,)
            for k in range(4):
                if x + k < w:
                    px[x + k, y] = c
    return base


def _network(img, rnd, x0, x1, n=34, col=TURQ):
    w, h = img.size
    pts = [(rnd.uniform(x0, x1), rnd.uniform(0, h)) for _ in range(n)]
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for i, a in enumerate(pts):
        for b in pts[i + 1:]:
            dist = math.hypot(a[0] - b[0], a[1] - b[1])
            if dist < 170:
                d.line([a, b], fill=_hex(col, int(55 * (1 - dist / 170))), width=2)
    for (x, y) in pts:
        r = rnd.choice([3, 4, 5])
        d.ellipse([x - r, y - r, x + r, y + r], fill=_hex(col, rnd.randrange(110, 220)))
    x, y = pts[2]
    d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=_hex(CTA))
    img.alpha_composite(lay)


def make_cover(title, label, out_base, accent=None, kind="post", icon=None):
    """Okładka 1200x630 (i Open Graph) w palecie v2: granatowe tło, turkusowa tarcza, biały tytuł."""
    out_base = Path(out_base)
    title = title.replace("\u2011", "-").replace("\u00a0", " ")  # font okładek nie ma twardego łącznika
    label = (label or "").replace("\u2011", "-")
    rnd = random.Random(title)
    img = _vgrad(W, H, NAVY2, NAVY)
    _network(img, rnd, 760, W + 40)
    # poświata + tarcza
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([W - 470, 85, W - 70, 485], fill=_hex(TURQ, 70))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(60)))
    ring = ImageDraw.Draw(img)
    for r, a in ((200, 55), (238, 26)):
        ring.ellipse([W - 270 - r, 285 - r, W - 270 + r, 285 + r], outline=_hex(TURQ, a), width=3)
    m = _mark(330, MARK_DARK)
    img.alpha_composite(m, (W - 270 - 165, 285 - int(330 * 259 / 512)))
    if icon:
        ip = Path(__file__).with_name("static") / "img" / f"ikona-{icon}.png"
        if ip.exists():
            ic = Image.open(ip).convert("RGBA").resize((112, 112), Image.LANCZOS)
            bd = ImageDraw.Draw(img)
            bd.ellipse([W - 190 - 62, 400 - 62, W - 190 + 62, 400 + 62], fill=_hex(NAVY))
            img.alpha_composite(ic, (W - 190 - 56, 400 - 56))
    d = ImageDraw.Draw(img)
    lab = (label or "").upper()
    lf = _font(26, "Bold")
    tw = d.textlength(lab, font=lf)
    d.rounded_rectangle([70, 66, 70 + tw + 48, 66 + 50], radius=25, fill=_hex(TURQ))
    d.text((94, 75), lab, font=lf, fill=_hex(NAVY))
    size = 60 if kind == "post" else 72
    while True:
        tf = _font(size, "ExtraBold")
        lines = _wrap(d, title, tf, 590)
        if len(lines) <= 4 or size <= 40:
            break
        size -= 4
    y = 156 if len(lines) >= 4 else 184
    for ln in lines:
        d.text((70, y), ln, font=tf, fill=_hex(WHITE))
        y += int(size * 1.2)
    d.rounded_rectangle([70, H - 104, 130, H - 98], radius=3, fill=_hex(CTA))
    bf = _font(28, "Bold")
    d.text((70, H - 82), "tarczasieci.pl", font=bf, fill=_hex(TURQ))
    d.text((70 + d.textlength("tarczasieci.pl", font=bf) + 16, H - 82), "·  Bezpieczny internet po polsku",
           font=_font(28, "Regular"), fill=_hex("#c9d5e3"))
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
    d.ellipse([0, 0, S, S], fill=_hex(NAVY))
    d.ellipse([S * .04, S * .04, S * .96, S * .96], outline=_hex(TURQ, 70), width=int(S * .012))
    c, w, lw = S / 2, _hex(TURQ), int(S * 0.05)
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
            d.ellipse([x - S * .035, S * .41, x + S * .035, S * .48], fill=_hex(NAVY))
    else:  # tarcza z checkiem (logo A)
        m = Image.open(MARK_DARK).convert("RGBA").resize((int(S * .74),) * 2, Image.LANCZOS)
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
    # logo-512 / apple-touch-icon / favicon: generuje tarcza-logo/v2/gen_blog_assets.py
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
    """Ilustracja hero (paleta v2) – gotowa grafika brand/hero-v2.png (źródło: tarcza-logo/v2/gen_blog_assets.py)."""
    img = Image.open(Path(__file__).with_name("brand") / "hero-v2.png").convert("RGB").resize((w, h), Image.LANCZOS)
    out_base = Path(out_base)
    out_base.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_base.with_suffix(".webp"), quality=84, method=6)
    img.resize((750, int(750 * h / w)), Image.LANCZOS).save(str(out_base) + "-750.webp", quality=82, method=6)
