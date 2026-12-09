"""Cybersolved v3: current-day visual language — pixel grid, liquid glass, dot matrix,
aura gradients, scan frame. Hand-built vector geometry, Inter Display outlines."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from build import text_path, metric  # noqa: E402

OUT = os.path.dirname(os.path.abspath(__file__))
BG = {"dark": "#07080D", "light": "#F6F6F9"}
INK = {"dark": "#FFFFFF", "light": "#0B0D14"}
B, V = "#4F7BFF", "#8B5CF6"


def lerp(c1, c2, t):
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02X}" for x, y in zip(a, b))


def ramp(t):
    """blue -> violet -> soft magenta"""
    return lerp("#3D6BFF", V, t / 0.7) if t < 0.7 else lerp(V, "#C26BF2", (t - 0.7) / 0.3)


# ---------------- marks (200x200) ----------------

PIXEL_C = ["..######",
           ".#######",
           "##......",
           "##...##.",
           "##...##.",
           "##......",
           ".#######",
           "..######"]


def mark_pixel(theme, p):
    """Bitmap 'c' with a 2x2 key block locked in its mouth; per-pixel colour ramp."""
    c, g = 25, 2
    out = ""
    for y, row in enumerate(PIXEL_C):
        for x, ch in enumerate(row):
            if ch != "#":
                continue
            key = 3 <= y <= 4 and 5 <= x <= 6
            col = "#B48CFF" if key else ramp((x + y) / 14)
            out += f'<rect x="{x * c + g / 2}" y="{y * c + g / 2}" width="{c - g}" height="{c - g}" rx="3" fill="{col}"/>'
    return out


def aura_defs(p, blur=20):
    return (f'<filter id="{p}blur" x="-60%" y="-60%" width="220%" height="220%">'
            f'<feGaussianBlur stdDeviation="{blur}"/></filter>'
            f'<radialGradient id="{p}spec" cx=".32" cy=".26" r=".7">'
            f'<stop offset="0" stop-color="#fff" stop-opacity=".55"/><stop offset=".45" stop-color="#fff" stop-opacity="0"/></radialGradient>')


def aura_blobs(p, cx, cy, r):
    k = r / 88
    blobs = [(-40, -40, 70, "#7FA8FF"), (45, -25, 60, "#8B5CF6"), (5, 55, 70, "#3A2BC9"),
             (50, 45, 40, "#D27BF7"), (-55, 30, 45, "#2F6BFF")]
    s = "".join(f'<circle cx="{cx + dx * k}" cy="{cy + dy * k}" r="{rr * k}" fill="{col}"/>' for dx, dy, rr, col in blobs)
    return (f'<rect x="{cx - r}" y="{cy - r}" width="{2 * r}" height="{2 * r}" fill="#3B4FE6"/>'
            f'<g filter="url(#{p}blur)">{s}</g>')


def aura_orb(p, cx, cy, r, extra_clip=""):
    return (f'<clipPath id="{p}oc"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>'
            f'<g clip-path="url(#{p}oc)">{aura_blobs(p, cx, cy, r)}'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#{p}spec)"/></g>')


def mark_aura(theme, p):
    """Soft aura sphere with a crisp forward-slash cut: the clean cut through noise."""
    cut = (f'<mask id="{p}m"><rect x="-50" y="-50" width="300" height="300" fill="#fff"/>'
           f'<rect x="90" y="-20" width="20" height="240" fill="#000" transform="rotate(28 100 100)"/></mask>')
    return (f'<defs>{aura_defs(p, 22)}{cut}</defs>'
            f'<g mask="url(#{p}m)">{aura_orb(p, 100, 100, 88)}</g>')


def mark_glass(theme, p):
    """Liquid-glass tile sliding over a gradient orb."""
    gx, gy, gw, gr = 18, 60, 124, 36
    fill_op = ".14" if theme == "dark" else ".30"
    edge_hi = ".75" if theme == "dark" else ".95"
    return (f'<defs><linearGradient id="{p}o" x1="0" y1="0" x2="1" y2="1">'
            f'<stop offset="0" stop-color="#5E8BFF"/><stop offset=".6" stop-color="{V}"/><stop offset="1" stop-color="#C26BF2"/></linearGradient>'
            f'<filter id="{p}fb" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="9"/></filter>'
            f'<filter id="{p}sh" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="8"/></filter>'
            f'<clipPath id="{p}gc"><rect x="{gx}" y="{gy}" width="{gw}" height="{gw}" rx="{gr}"/></clipPath>'
            f'<linearGradient id="{p}e" x1="0" y1="0" x2="1" y2="1">'
            f'<stop offset="0" stop-color="#fff" stop-opacity="{edge_hi}"/><stop offset=".45" stop-color="#fff" stop-opacity=".08"/>'
            f'<stop offset="1" stop-color="#fff" stop-opacity=".45"/></linearGradient>'
            f'<linearGradient id="{p}sheen" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0" stop-color="#fff" stop-opacity=".22"/><stop offset=".5" stop-color="#fff" stop-opacity="0"/></linearGradient></defs>'
            f'<circle cx="120" cy="82" r="62" fill="url(#{p}o)"/>'
            f'<rect x="{gx + 4}" y="{gy + 10}" width="{gw}" height="{gw}" rx="{gr}" fill="#000" opacity="{".35" if theme == "dark" else ".10"}" filter="url(#{p}sh)"/>'
            f'<g clip-path="url(#{p}gc)">'
            f'<rect x="{gx}" y="{gy}" width="{gw}" height="{gw}" fill="{BG[theme]}"/>'
            f'<circle cx="120" cy="82" r="62" fill="url(#{p}o)" filter="url(#{p}fb)" opacity=".9"/>'
            f'<rect x="{gx}" y="{gy}" width="{gw}" height="{gw}" fill="#fff" opacity="{fill_op}"/>'
            f'<rect x="{gx}" y="{gy}" width="{gw}" height="{gw}" fill="url(#{p}sheen)"/></g>'
            f'<rect x="{gx + 0.75}" y="{gy + 0.75}" width="{gw - 1.5}" height="{gw - 1.5}" rx="{gr - 0.75}" fill="none" '
            f'stroke="url(#{p}e)" stroke-width="1.5"/>'
            + (f'<rect x="{gx}" y="{gy}" width="{gw}" height="{gw}" rx="{gr}" fill="none" stroke="#0B0D14" stroke-opacity=".08"/>'
               if theme == "light" else ""))


def mark_halftone(theme, p):
    """Halftone sphere: a dot grid whose dot sizes model light and shade."""
    n, cell = 9, 200 / 9
    out = ""
    lx, ly = -0.45, -0.5
    for j in range(n):
        for i in range(n):
            x = (i - (n - 1) / 2) / ((n - 1) / 2)
            y = (j - (n - 1) / 2) / ((n - 1) / 2)
            d = math.hypot(x, y)
            if d > 1.06:
                continue
            shade = max(0.0, min(1.0, 1 - math.hypot(x - lx, y - ly) / 2.0))
            r = cell * 0.5 * (0.22 + 0.74 * shade)
            col = ramp(min(1, (i + j) / (2 * (n - 1)) * 1.0))
            out += f'<circle cx="{(i + 0.5) * cell:.2f}" cy="{(j + 0.5) * cell:.2f}" r="{r:.2f}" fill="{col}"/>'
    return out


def mark_scan(theme, p):
    """Scan / focus frame with a live aura core — detection, then resolution."""
    ink = INK[theme]
    L, a, sw = 52, 26, 14
    corners = ""
    for sx, sy in ((0, 0), (1, 0), (0, 1), (1, 1)):
        x0 = 12 if sx == 0 else 188
        y0 = 12 if sy == 0 else 188
        dx = 1 if sx == 0 else -1
        dy = 1 if sy == 0 else -1
        sweep = 1 if dx * dy > 0 else 0
        d = (f"M{x0} {y0 + dy * L} V{y0 + dy * a} A{a} {a} 0 0 {sweep} {x0 + dx * a} {y0} H{x0 + dx * L}")
        corners += f'<path d="{d}" fill="none" stroke="{ink}" stroke-width="{sw}" stroke-linecap="round"/>'
    return f'<defs>{aura_defs(p, 12)}</defs>{corners}{aura_orb(p, 100, 100, 40)}'


MARKS = {"pixel": mark_pixel, "glass": mark_glass, "aura": mark_aura, "halftone": mark_halftone, "scan": mark_scan}

# ---------------- dot-matrix type ----------------

DOTFONT = {
    "C": [".###.", "#...#", "#....", "#....", "#....", "#...#", ".###."],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
}


def dot_text(word, x, y, pitch, colors):
    out, cx = "", x
    for k, ch in enumerate(word):
        for j, row in enumerate(DOTFONT[ch]):
            for i, c in enumerate(row):
                if c == "#":
                    out += f'<circle cx="{cx + (i + .5) * pitch:.2f}" cy="{y + (j + .5) * pitch:.2f}" r="{pitch * .38:.2f}" fill="{colors(k)}"/>'
        cx += 6 * pitch
    return out, cx - x - pitch


# ---------------- lockups ----------------

def svg(W, H, theme, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
            f'<rect width="{W}" height="{H}" fill="{BG[theme]}"/>{body}</svg>')


def lockup(mark, theme, weight="SemiBold", tracking=-0.025):
    p = f"{mark}-{theme}-"
    pad, gap, H = 150, 52, 520
    asc = metric(weight, "sCapHeight") * 1.04
    size = 100 / asc
    _, w = text_path("cybersolved", weight, size, 0, 0, tracking)
    W = int(pad + 200 + gap + w + pad)
    xh = metric(weight, "sxHeight") * size
    d, _ = text_path("cybersolved", weight, size, pad + 200 + gap, H / 2 + xh / 2 + 4, tracking)
    return svg(W, H, theme, f'<g transform="translate({pad} {(H - 200) / 2})">{MARKS[mark](theme, p)}</g>'
                            f'<path d="{d}" fill="{INK[theme]}"/>')


def lockup_dotmatrix(theme):
    """Halftone sphere + dot-matrix wordmark, SOLVED in the colour ramp."""
    p = f"dm-{theme}-"
    pad, gap, H, pitch = 150, 60, 520, 13
    _, w = dot_text("CYBERSOLVED", 0, 0, pitch, lambda k: "#000")
    W = int(pad + 200 + gap + w + pad)
    ink = INK[theme]
    words, _ = dot_text("CYBERSOLVED", pad + 200 + gap, H / 2 - 3.5 * pitch, pitch,
                        lambda k: ink if k < 5 else ramp((k - 5) / 5))
    return svg(W, H, theme, f'<g transform="translate({pad} {(H - 200) / 2})">{mark_halftone(theme, p)}</g>{words}')


def wordmark_orb(theme, weight="SemiBold", tracking=-0.025):
    """'cybersolved' with the o replaced by a live aura sphere."""
    p = f"wo-{theme}-"
    size, pad, H = 200, 150, 520
    xh = metric(weight, "sxHeight") * size
    base = H / 2 + xh / 2 + 4
    _, w1 = text_path("cybers", weight, size, 0, 0, tracking)
    _, wo = text_path("o", weight, size, 0, 0, tracking)
    _, w2 = text_path("lved", weight, size, 0, 0, tracking)
    W = int(pad + w1 + wo + w2 + pad + 3 * tracking * size)
    x = pad
    d1, _ = text_path("cybers", weight, size, x, base, tracking)
    x += w1 + tracking * size
    r = xh * 0.5
    ocx = x + wo / 2
    x += wo + tracking * size
    d2, _ = text_path("lved", weight, size, x, base, tracking)
    return svg(W, H, theme, f'<defs>{aura_defs(p, 10)}</defs><path d="{d1}" fill="{INK[theme]}"/>'
                            f'{aura_orb(p, ocx, base - xh / 2, r)}<path d="{d2}" fill="{INK[theme]}"/>')


def icon(mark, theme):
    p = f"i-{mark}-{theme}-"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-60 -60 320 320" width="640" height="640">'
            f'<rect x="-60" y="-60" width="320" height="320" fill="{BG[theme]}"/>{MARKS[mark](theme, p)}</svg>')


if __name__ == "__main__":
    os.makedirs(f"{OUT}/svg", exist_ok=True)
    order = [("1_pixel", lambda t: lockup("pixel", t)),
             ("2_glass", lambda t: lockup("glass", t)),
             ("3_aura", lambda t: lockup("aura", t)),
             ("4_dotmatrix", lockup_dotmatrix),
             ("5_scan", lambda t: lockup("scan", t)),
             ("6_orb_wordmark", wordmark_orb)]
    for name, fn in order:
        for t in ("dark", "light"):
            open(f"{OUT}/svg/{name}_{t}.svg", "w").write(fn(t))
    for m in MARKS:
        for t in ("dark", "light"):
            open(f"{OUT}/svg/icon_{m}_{t}.svg", "w").write(icon(m, t))
    print("ok")
