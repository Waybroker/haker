"""Cybersolved hand-crafted set, v2: richer marks with depth (facets, layers, isometry),
weight-contrast wordmark and a tracked tagline. Everything is exact vector geometry."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from build import text_path, metric, arc_path  # noqa: E402

OUT = os.path.dirname(os.path.abspath(__file__))

# palette: a deeper, richer take on the blue -> violet the user liked
B1, B2, B3 = "#8FB0FF", "#4F7BFF", "#2F55E8"   # light / mid / deep blue
V1, V2, V3 = "#C4A8FF", "#8B5CF6", "#5B2FD0"   # light / mid / deep violet
DARK_BG, LIGHT_BG = "#07080D", "#F6F6F9"
INK = {"dark": "#FFFFFF", "light": "#0B0D14"}
MUTED = {"dark": "#8A90A6", "light": "#6B7186"}


def grad(gid, a=B2, b=V2, x1=0, y1=0, x2=1, y2=1, mid=None):
    stops = f'<stop offset="0" stop-color="{a}"/>'
    if mid:
        stops += f'<stop offset="0.5" stop-color="{mid}"/>'
    stops += f'<stop offset="1" stop-color="{b}"/>'
    return f'<linearGradient id="{gid}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{stops}</linearGradient>'


def poly(pts, fill, extra=""):
    return f'<path d="M{" L".join(f"{x:.2f} {y:.2f}" for x, y in pts)}Z" fill="{fill}" {extra}/>'


# ---------- marks (200x200 box) ----------

def mark_gem(theme, p):
    """Faceted crystal shield, lit from the top-left, with a check cut through it."""
    c = (96, 92)
    o = [(100, 10), (178, 38), (170, 122), (100, 192), (30, 122), (22, 38)]
    tones = [B1, B2, B3, V3, V2, "#6A86FF"]  # facet (o[i], o[i+1]) colours
    tones = [B2, "#7096FF", B3, V3, V2, B1]
    facets = "".join(poly([c, o[i], o[(i + 1) % 6]], tones[i]) for i in range(6))
    mid = f"{p}m"
    return (f'<defs><mask id="{mid}"><rect x="-20" y="-20" width="240" height="240" fill="#fff"/>'
            f'<path d="M62 100 L88 126 L140 72" fill="none" stroke="#000" stroke-width="17" '
            f'stroke-linecap="round" stroke-linejoin="round"/></mask></defs>'
            f'<g mask="url(#{mid})">{facets}</g>')


def mark_dial(theme, p):
    """Combination-lock dial: three rings whose gaps line up = solved."""
    ring = "#1C2033" if theme == "dark" else "#DCDFE8"
    g = f"{p}g"
    ticks = ""
    for a in range(0, 360, 30):
        if a in (0, 330, 30):
            continue
        t = math.radians(a)
        r0, r1 = 97, 104 if a % 90 else 108
        ticks += (f'<line x1="{100 + r0 * math.cos(t):.2f}" y1="{100 - r0 * math.sin(t):.2f}" '
                  f'x2="{100 + r1 * math.cos(t):.2f}" y2="{100 - r1 * math.sin(t):.2f}" '
                  f'stroke="{MUTED[theme]}" stroke-width="3" stroke-linecap="round" opacity=".55"/>')
    return (f'<defs>{grad(g, B2, V2)}</defs>'
            f'<path d="{arc_path(100, 100, 80, 28, 332)}" fill="none" stroke="url(#{g})" stroke-width="18" stroke-linecap="round"/>'
            f'<path d="{arc_path(100, 100, 50, 40, 320)}" fill="none" stroke="url(#{g})" stroke-width="18" stroke-linecap="round" opacity=".7"/>'
            f'<circle cx="100" cy="100" r="15" fill="{V2}"/>'
            f'<rect x="100" y="93" width="96" height="14" rx="7" fill="{V1}"/>')


def iso(x, y, z, s, ox, oy):
    return (ox + (x - y) * 0.8660254 * s, oy + (x + y) * 0.5 * s - z * s)


def cube(x, y, z, s, ox, oy, top, left, right, k=0.9):
    m = (1 - k) / 2
    a, b, c = x + m, y + m, z + m
    P = lambda dx, dy, dz: iso(a + dx * k, b + dy * k, c + dz * k, s, ox, oy)
    t = [P(0, 0, 1), P(1, 0, 1), P(1, 1, 1), P(0, 1, 1)]
    r = [P(1, 0, 0), P(1, 1, 0), P(1, 1, 1), P(1, 0, 1)]
    l = [P(0, 1, 0), P(1, 1, 0), P(1, 1, 1), P(0, 1, 1)]
    return poly(t, top) + poly(l, left) + poly(r, right)


def mark_cube(theme, p):
    """2x2x2 block; the last piece drops into place."""
    s = 36
    ox, oy = 100, 78
    if theme == "dark":
        n = ("#4A5478", "#323A58", "#232940")
    else:
        n = ("#E6E8F0", "#C9CEDD", "#AEB4C7")
    hi = (V1, B2, V3)
    cells = [(x, y, z) for z in range(2) for y in range(2) for x in range(2) if (x, y, z) != (1, 1, 1)]
    cells.sort(key=lambda c: c[0] + c[1] + c[2])
    out = "".join(cube(*c, s, ox, oy, *n) for c in cells)
    out += cube(1, 1, 2.35, s, ox, oy, *hi)
    return out


def mark_aperture(theme, p):
    """Six-blade iris: vision / watchfulness, coloured as a blue -> violet sweep."""
    R, r0, cx, cy = 92, 34, 100, 100
    rot = 15
    H = [(cx + r0 * math.cos(math.radians(60 * i + rot)), cy - r0 * math.sin(math.radians(60 * i + rot))) for i in range(6)]

    def hit(pa, pb):
        dx, dy = pb[0] - pa[0], pb[1] - pa[1]
        fx, fy = pa[0] - cx, pa[1] - cy
        A = dx * dx + dy * dy
        B = 2 * (fx * dx + fy * dy)
        C = fx * fx + fy * fy - R * R
        t = (-B + math.sqrt(B * B - 4 * A * C)) / (2 * A)
        return pa[0] + t * dx, pa[1] + t * dy

    P = [hit(H[i], H[(i + 1) % 6]) for i in range(6)]
    cols = ["#7FA2FF", B2, "#4766F2", "#5B4BE6", V2, "#A47BFF"]
    out, cuts = "", ""
    for i in range(6):
        a, b = P[i], P[(i + 1) % 6]
        h = H[(i + 1) % 6]
        d = (f"M{h[0]:.2f} {h[1]:.2f} L{a[0]:.2f} {a[1]:.2f} A{R} {R} 0 0 0 {b[0]:.2f} {b[1]:.2f} Z")
        out += f'<path d="{d}" fill="{cols[i]}"/>'
        cuts += f'<line x1="{H[i][0]:.2f}" y1="{H[i][1]:.2f}" x2="{P[i][0]:.2f}" y2="{P[i][1]:.2f}" stroke="#000" stroke-width="4"/>'
    m = f"{p}m"
    return (f'<defs><mask id="{m}"><rect x="-20" y="-20" width="240" height="240" fill="#fff"/>{cuts}</mask></defs>'
            f'<g mask="url(#{m})">{out}</g>')


def mark_stack(theme, p):
    """The C with an extruded, layered depth and the node locked in its opening."""
    g = f"{p}g"
    if theme == "dark":
        back = ("#241E63", "#3A2FA0")
    else:
        back = ("#D9D3FA", "#B9ABF4")
    arc = arc_path(92, 92, 64, 40, 320)
    out = f'<defs>{grad(g, "#6A92FF", V2)}</defs>'
    for i, col in enumerate(back):
        d = 8 * (2 - i)
        out += (f'<g transform="translate({d} {d})"><path d="{arc}" fill="none" stroke="{col}" stroke-width="30" stroke-linecap="round"/>'
                f'<circle cx="{92 + 64 * math.cos(math.radians(0))}" cy="92" r="15" fill="{col}"/></g>')
    out += (f'<path d="{arc}" fill="none" stroke="url(#{g})" stroke-width="30" stroke-linecap="round"/>'
            f'<circle cx="156" cy="92" r="15" fill="{V1}"/>')
    return out


MARKS = {"gem": mark_gem, "dial": mark_dial, "cube": mark_cube, "aperture": mark_aperture, "stack": mark_stack}


# ---------- type ----------

def wordmark(x, cy, size, theme, solved_fill=None):
    """'cyber' Light + 'solved' SemiBold, plus a tracked CYBERSECURITY tagline. Returns (svg, width)."""
    ink = INK[theme]
    xh = metric("SemiBold", "sxHeight") * size
    base = cy + xh / 2 - size * 0.06
    d1, w1 = text_path("cyber", "Light", size, x, base, -0.01)
    d2, w2 = text_path("solved", "SemiBold", size, x + w1 + size * 0.005, base, -0.01)
    w = w1 + w2
    tsize = size * 0.17
    tag = "CYBERSECURITY"
    _, tw0 = text_path(tag, "Medium", tsize, 0, 0, 0)
    tr = (w - tw0) / (len(tag) - 1) / tsize  # justify tagline to wordmark width
    dt, _ = text_path(tag, "Medium", tsize, x + size * 0.02, base + size * 0.44, tr)
    sf = solved_fill or ink
    return (f'<path d="{d1}" fill="{ink}"/><path d="{d2}" fill="{sf}"/>'
            f'<path d="{dt}" fill="{MUTED[theme]}"/>'), w


def glow(cx, cy, r, gid):
    return (f'<radialGradient id="{gid}" cx="{cx}" cy="{cy}" r="{r}" gradientUnits="userSpaceOnUse">'
            f'<stop offset="0" stop-color="{B2}" stop-opacity=".22"/>'
            f'<stop offset=".55" stop-color="{V2}" stop-opacity=".06"/>'
            f'<stop offset="1" stop-color="{V2}" stop-opacity="0"/></radialGradient>')


def lockup(mark, theme):
    bg = DARK_BG if theme == "dark" else LIGHT_BG
    p = f"{mark}-{theme}-"
    pad, gap, H, size = 150, 56, 560, 112
    _, w = wordmark(0, 0, size, theme)
    W = int(pad + 200 + gap + w + pad)
    my = (H - 200) / 2
    words, _ = wordmark(pad + 200 + gap, H / 2 - size * 0.12, size, theme)
    halo = ""
    defs = ""
    if theme == "dark":
        defs = glow(pad + 100, H / 2, 260, f"{p}glow")
        halo = f'<rect width="{W}" height="{H}" fill="url(#{p}glow)"/>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
            f'<defs>{defs}</defs><rect width="{W}" height="{H}" fill="{bg}"/>{halo}'
            f'<g transform="translate({pad} {my})">{MARKS[mark](theme, p)}</g>{words}</svg>')


def icon(mark, theme):
    bg = DARK_BG if theme == "dark" else LIGHT_BG
    p = f"i-{mark}-{theme}-"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-60 -60 320 320" width="640" height="640">'
            f'<rect x="-60" y="-60" width="320" height="320" fill="{bg}"/>{MARKS[mark](theme, p)}</svg>')


def app_icon(mark):
    """Mark on a deep rounded-square tile (app / avatar use)."""
    p = f"a-{mark}-"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 640" width="640" height="640">'
            f'<defs><linearGradient id="{p}t" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0" stop-color="#151A2E"/><stop offset="1" stop-color="#07080D"/></linearGradient>'
            f'{glow(320, 300, 320, p + "glow")}</defs>'
            f'<rect width="640" height="640" fill="{LIGHT_BG}"/>'
            f'<rect x="40" y="40" width="560" height="560" rx="128" fill="url(#{p}t)"/>'
            f'<rect x="40" y="40" width="560" height="560" rx="128" fill="url(#{p}glow)"/>'
            f'<rect x="41" y="41" width="558" height="558" rx="127" fill="none" stroke="#FFFFFF" stroke-opacity=".08" stroke-width="2"/>'
            f'<g transform="translate(160 160) scale(1.6)">{MARKS[mark]("dark", p)}</g></svg>')


if __name__ == "__main__":
    os.makedirs(f"{OUT}/svg", exist_ok=True)
    for i, m in enumerate(MARKS, 1):
        for t in ("dark", "light"):
            open(f"{OUT}/svg/{i}_{m}_{t}.svg", "w").write(lockup(m, t))
            open(f"{OUT}/svg/{i}_{m}_icon_{t}.svg", "w").write(icon(m, t))
        open(f"{OUT}/svg/{i}_{m}_app.svg", "w").write(app_icon(m))
    print("ok")
