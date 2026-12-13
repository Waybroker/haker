"""Hand-crafted Cybersolved logo set: precise vector marks + Inter Display wordmark as outlines."""
import math
import os
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

OUT = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = "/usr/share/fonts/opentype/inter"

BLUE, VIOLET = "#3B6CFF", "#8B5CF6"
DARK_BG, LIGHT_BG = "#0A0B10", "#F7F7FA"
INK_DARK, INK_LIGHT = "#FFFFFF", "#0B0D14"
SLATE_DARK, SLATE_LIGHT = "#232838", "#DADDE6"

_fonts = {}


def font(weight):
    path = f"{FONT_DIR}/InterDisplay-{weight}.otf"
    if path not in _fonts:
        blob = hb.Blob.from_file_path(path)
        _fonts[path] = (TTFont(path), hb.Font(hb.Face(blob)))
    return _fonts[path]


def text_path(text, weight, size, x, baseline, tracking=0.0):
    """Shape text with HarfBuzz (kerning) and return (svg path d, advance width in px)."""
    tt, hbfont = font(weight)
    upem = tt["head"].unitsPerEm
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(hbfont, buf, {"kern": True, "liga": True})
    gs = tt.getGlyphSet()
    order = tt.getGlyphOrder()
    s = size / upem
    pen_x = 0.0
    parts = []
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        name = order[info.codepoint]
        sp = SVGPathPen(gs)
        tp = TransformPen(sp, (s, 0, 0, -s, x + (pen_x + pos.x_offset) * s, baseline - pos.y_offset * s))
        gs[name].draw(tp)
        parts.append(sp.getCommands())
        pen_x += pos.x_advance + tracking * upem
    return " ".join(parts), (pen_x - tracking * upem) * s


def metric(weight, key):
    tt, _ = font(weight)
    os2 = tt["OS/2"]
    return getattr(os2, key) / tt["head"].unitsPerEm


def grad(gid, x1=0, y1=0, x2=1, y2=1):
    return (f'<linearGradient id="{gid}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">'
            f'<stop offset="0" stop-color="{BLUE}"/><stop offset="1" stop-color="{VIOLET}"/></linearGradient>')


# ---------- marks: each draws inside a 200x200 box at (0,0) ----------

def arc_path(cx, cy, r, a0, a1):
    """SVG arc from angle a0 to a1 (degrees, 0=right, counter-clockwise visually)."""
    def pt(a):
        t = math.radians(a)
        return cx + r * math.cos(t), cy - r * math.sin(t)
    x0, y0 = pt(a0)
    x1, y1 = pt(a1)
    large = 1 if (a1 - a0) % 360 > 180 else 0
    return f"M{x0:.2f} {y0:.2f} A{r} {r} 0 {large} 0 {x1:.2f} {y1:.2f}"


def mark_orbit(theme, gid):
    # Thick open ring (a C) with a node sitting in its opening.
    return (f'<path d="{arc_path(100, 100, 72, 38, 322)}" fill="none" stroke="url(#{gid})" '
            f'stroke-width="34" stroke-linecap="round"/>'
            f'<circle cx="172" cy="100" r="17" fill="{VIOLET}"/>')


def mark_tiles(theme, gid):
    # 2x2 tiles; the last one turned 45 degrees: the moment the puzzle locks in.
    slate = SLATE_DARK if theme == "dark" else SLATE_LIGHT
    t, g, r = 84, 16, 20
    o = (200 - (2 * t + g)) / 2
    tiles = ""
    for i, (cx, cy) in enumerate([(0, 0), (1, 0), (0, 1)]):
        tiles += f'<rect x="{o + cx * (t + g)}" y="{o + cy * (t + g)}" width="{t}" height="{t}" rx="{r}" fill="{slate}"/>'
    c = o + t + g + t / 2
    k = 0.80
    tiles += (f'<rect x="{c - t * k / 2}" y="{c - t * k / 2}" width="{t * k}" height="{t * k}" rx="{r * k}" '
              f'fill="url(#{gid})" transform="rotate(45 {c} {c})"/>')
    return tiles


def mark_octa(theme, gid):
    # Octagonal, engineered C: straight segments with 45-degree corners.
    pts = [(158, 52), (126, 28), (74, 28), (36, 66), (36, 134), (74, 172), (126, 172), (158, 148)]
    d = "M" + " L".join(f"{x} {y}" for x, y in pts)
    return (f'<path d="{d}" fill="none" stroke="url(#{gid})" stroke-width="32" '
            f'stroke-linejoin="miter" stroke-linecap="butt"/>'
            f'<rect x="98" y="86" width="28" height="28" fill="{VIOLET}"/>')


def mark_cs_icon(theme, gid):
    # App-style icon: gradient rounded square with a tight white "cs".
    d, w = text_path("cs", "Bold", 132, 0, 0, tracking=-0.06)
    x = (200 - w) / 2
    cap = metric("Bold", "sxHeight") * 132
    y = 100 + cap / 2
    d, _ = text_path("cs", "Bold", 132, x, y, tracking=-0.06)
    return (f'<rect width="200" height="200" rx="52" fill="url(#{gid})"/>'
            f'<path d="{d}" fill="#FFFFFF"/>')


MARKS = {
    "orbit": mark_orbit,
    "tiles": mark_tiles,
    "octa": mark_octa,
    "cs-icon": mark_cs_icon,
}


def lockup(mark, theme, weight="SemiBold", word="cybersolved", tracking=-0.01):
    bg = DARK_BG if theme == "dark" else LIGHT_BG
    ink = INK_DARK if theme == "dark" else INK_LIGHT
    gid = f"g-{mark}-{theme}"
    mark_h = 200
    asc = metric(weight, "sCapHeight") * 1.04  # lowercase ascender ~ cap height in Inter
    size = (mark_h * 0.50) / asc
    pad, gap = 150, 48
    _, w = text_path(word, weight, size, 0, 0, tracking)
    W = int(pad + mark_h + gap + w + pad)
    H = 520
    my = (H - mark_h) / 2
    xh = metric(weight, "sxHeight") * size
    baseline = H / 2 + xh / 2 + 4
    d, _ = text_path(word, weight, size, pad + mark_h + gap, baseline, tracking)
    body = MARKS[mark](theme, gid)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
            f'<defs>{grad(gid)}</defs><rect width="{W}" height="{H}" fill="{bg}"/>'
            f'<g transform="translate({pad} {my})">{body}</g>'
            f'<path d="{d}" fill="{ink}"/></svg>')


def wordmark_gradient(theme, weight="SemiBold"):
    # Wordmark only: "cyber" in ink, "solved" in the brand gradient.
    bg = DARK_BG if theme == "dark" else LIGHT_BG
    ink = INK_DARK if theme == "dark" else INK_LIGHT
    size, tr, pad = 190, -0.015, 150
    _, w1 = text_path("cyber", weight, size, 0, 0, tr)
    _, wall = text_path("cybersolved", weight, size, 0, 0, tr)
    W, H = int(wall + 2 * pad), 520
    xh = metric(weight, "sxHeight") * size
    base = H / 2 + xh / 2 + 4
    d1, _ = text_path("cyber", weight, size, pad, base, tr)
    # place "solved" after "cyber" using the full-string advance so kerning between r and s is kept
    full_tt, _ = font(weight)
    d2, _ = text_path("solved", weight, size, pad + w1 + tr * size, base, tr)
    gid = f"gw-{theme}"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
            f'<defs><linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="{pad + w1}" y1="0" x2="{pad + wall}" y2="0">'
            f'<stop offset="0" stop-color="{BLUE}"/><stop offset="1" stop-color="{VIOLET}"/></linearGradient></defs>'
            f'<rect width="{W}" height="{H}" fill="{bg}"/>'
            f'<path d="{d1}" fill="{ink}"/><path d="{d2}" fill="url(#{gid})"/></svg>')


def icon_only(mark, theme):
    bg = DARK_BG if theme == "dark" else LIGHT_BG
    gid = f"gi-{mark}-{theme}"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-60 -60 320 320" width="640" height="640">'
            f'<defs>{grad(gid)}</defs><rect x="-60" y="-60" width="320" height="320" fill="{bg}"/>'
            f'{MARKS[mark](theme, gid)}</svg>')


if __name__ == "__main__":
    os.makedirs(f"{OUT}/svg", exist_ok=True)
    files = []
    for i, mark in enumerate(MARKS, 1):
        for theme in ("dark", "light"):
            name = f"{i}_{mark}_{theme}.svg"
            open(f"{OUT}/svg/{name}", "w").write(lockup(mark, theme))
            files.append(name)
            open(f"{OUT}/svg/{i}_{mark}_icon_{theme}.svg", "w").write(icon_only(mark, theme))
    for theme in ("dark", "light"):
        name = f"5_wordmark_{theme}.svg"
        open(f"{OUT}/svg/{name}", "w").write(wordmark_gradient(theme))
        files.append(name)
    print("\n".join(files))
