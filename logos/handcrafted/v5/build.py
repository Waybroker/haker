"""Cybersolved v5: all-new concepts (no shields, locks, cubes, pixels, glass, orbs)."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from build import text_path, metric  # noqa: E402

OUT = os.path.dirname(os.path.abspath(__file__))
BG = {"dark": "#07080D", "light": "#F6F6F9"}
INK = {"dark": "#FFFFFF", "light": "#0B0D14"}
PAL = {"bv": ("#4C7DFF", "#8B5CF6", "#C26BF2"),
       "ember": ("#FFB05C", "#FF5E3A", "#D61F69"),
       "lime": ("#D4FF4D", "#2BE0B0", "#0E9F8E")}


def lerp(c1, c2, t):
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02X}" for x, y in zip(a, b))


def ramp(pal, t):
    a, b, c = PAL[pal]
    t = max(0.0, min(1.0, t))
    return lerp(a, b, t / .55) if t < .55 else lerp(b, c, (t - .55) / .45)


def lgrad(gid, pal, x1=0, y1=0, x2=200, y2=200):
    return (f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">'
            f'<stop offset="0" stop-color="{ramp(pal, 0)}"/><stop offset=".55" stop-color="{ramp(pal, .55)}"/>'
            f'<stop offset="1" stop-color="{ramp(pal, 1)}"/></linearGradient>')


def arc(cx, cy, r, a0, a1, cw=False):
    p = lambda a: (cx + r * math.cos(math.radians(a)), cy - r * math.sin(math.radians(a)))
    (x0, y0), (x1, y1) = p(a0), p(a1)
    span = (a0 - a1) % 360 if cw else (a1 - a0) % 360
    return f"M{x0:.2f} {y0:.2f} A{r} {r} 0 {1 if span > 180 else 0} {1 if cw else 0} {x1:.2f} {y1:.2f}"


# ---------------- marks (200x200) ----------------

def mark_links(theme, p, pal):
    """Two rounded links woven through each other: connection made secure."""
    s, sw = 82, 22
    A = (f'<rect x="{70 - s / 2}" y="{100 - s / 2}" width="{s}" height="{s}" rx="26" transform="rotate(45 70 100)" '
         f'fill="none"')
    B = (f'<rect x="{130 - s / 2}" y="{100 - s / 2}" width="{s}" height="{s}" rx="26" transform="rotate(45 130 100)" '
         f'fill="none"')
    ga = (f'<linearGradient id="{p}a" gradientUnits="userSpaceOnUse" x1="0" y1="40" x2="140" y2="160">'
          f'<stop offset="0" stop-color="{ramp(pal, 0)}"/><stop offset="1" stop-color="{ramp(pal, .45)}"/></linearGradient>')
    gb = (f'<linearGradient id="{p}b" gradientUnits="userSpaceOnUse" x1="60" y1="40" x2="200" y2="160">'
          f'<stop offset="0" stop-color="{ramp(pal, .5)}"/><stop offset="1" stop-color="{ramp(pal, 1)}"/></linearGradient>')
    gap = f'stroke="{BG[theme]}" stroke-width="{sw + 14}"/>'
    return (f'<defs>{ga}{gb}<clipPath id="{p}top"><rect x="70" y="0" width="60" height="100"/></clipPath>'
            f'<clipPath id="{p}bot"><rect x="70" y="100" width="60" height="100"/></clipPath></defs>'
            f'{A} stroke="url(#{p}a)" stroke-width="{sw}"/>{B} stroke="url(#{p}b)" stroke-width="{sw}"/>'
            f'<g clip-path="url(#{p}top)">{A} {gap}{A} stroke="url(#{p}a)" stroke-width="{sw}"/></g>'
            f'<g clip-path="url(#{p}bot)">{B} {gap}{B} stroke="url(#{p}b)" stroke-width="{sw}"/></g>')


def mark_sbars(theme, p, pal):
    """An S drawn with five data bars: information, put in order."""
    rows = [(62, 172), (28, 92), (44, 156), (108, 172), (28, 138)]
    h, g = 24, 10
    y0 = (200 - (5 * h + 4 * g)) / 2
    out = ""
    for i, (a, b) in enumerate(rows):
        out += f'<rect x="{a}" y="{y0 + i * (h + g)}" width="{b - a}" height="{h}" rx="{h / 2}" fill="{ramp(pal, i / 4)}"/>'
    return out


def mark_resolve(theme, p, pal):
    """Five noisy signals that settle into clean parallel lines: chaos, solved."""
    out = f'<defs>{lgrad(p + "g", pal, 0, 0, 200, 0)}</defs>'
    for i in range(5):
        y = 40 + i * 30
        pts = []
        for k in range(81):
            x = 18 + k * 2.05
            t = min(1, max(0, (x - 18) / 110))
            amp = 15 * (1 - (3 * t * t - 2 * t * t * t))
            yy = y + amp * math.sin(x / 9.5 + i * 1.3) * math.cos(x / 23 + i)
            pts.append(f"{x:.2f} {yy:.2f}")
        out += (f'<path d="M{" L".join(pts)}" fill="none" stroke="url(#{p}g)" stroke-width="9" '
                f'stroke-linecap="round" stroke-linejoin="round" opacity="{1 - abs(i - 2) * 0.12:.2f}"/>')
    return out


def mark_twist(theme, p, pal):
    """Nine rounded squares, each turned a few degrees: a vortex that resolves to a still core."""
    out = ""
    n = 9
    for i in range(n):
        s = 176 - i * 17
        t = i / (n - 1)
        out += (f'<rect x="{100 - s / 2:.2f}" y="{100 - s / 2:.2f}" width="{s:.2f}" height="{s:.2f}" rx="{s * .3:.2f}" '
                f'transform="rotate({i * 6} 100 100)" fill="none" stroke="{ramp(pal, t)}" '
                f'stroke-width="{4 + t * 3:.2f}" opacity="{.35 + .65 * t:.2f}"/>')
    return out + f'<rect x="88" y="88" width="24" height="24" rx="7" transform="rotate(54 100 100)" fill="{ramp(pal, 1)}"/>'


def mark_cs(theme, p, pal):
    """Geometric monoline 'cs' monogram, one stroke weight, one gradient."""
    sw = 22
    c = arc(66, 100, 46, 42, 318)
    s1 = arc(146, 77, 23, 20, 270)
    s2 = arc(146, 123, 23, 90, 200, cw=True)
    st = f'fill="none" stroke="url(#{p}g)" stroke-width="{sw}" stroke-linecap="round"'
    return f'<defs>{lgrad(p + "g", pal, 10, 40, 190, 160)}</defs><path d="{c}" {st}/><path d="{s1}" {st}/><path d="{s2}" {st}/>'


MARKS = [("links", mark_links, "bv"), ("resolve", mark_resolve, "bv"),
         ("twist", mark_twist, "bv"), ("cs", mark_cs, "bv"),
         ("links", mark_links, "ember"), ("twist", mark_twist, "lime")]


def svg(W, H, theme, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
            f'<rect width="{W}" height="{H}" fill="{BG[theme]}"/>{body}</svg>')


def lockup(fn, pal, theme, weight="SemiBold", tracking=-0.03):
    p = f"{fn.__name__}-{pal}-{theme}-"
    pad, gap, H = 150, 54, 520
    size = 100 / (metric(weight, "sCapHeight") * 1.04)
    _, w = text_path("cybersolved", weight, size, 0, 0, tracking)
    W = int(pad + 200 + gap + w + pad)
    xh = metric(weight, "sxHeight") * size
    d, _ = text_path("cybersolved", weight, size, pad + 200 + gap, H / 2 + xh / 2 + 4, tracking)
    return svg(W, H, theme, f'<g transform="translate({pad} {(H - 200) / 2})">{fn(theme, p, pal)}</g>'
                            f'<path d="{d}" fill="{INK[theme]}"/>')


def icon(fn, pal, theme):
    p = f"i-{fn.__name__}-{pal}-{theme}-"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-60 -60 320 320" width="640" height="640">'
            f'<rect x="-60" y="-60" width="320" height="320" fill="{BG[theme]}"/>{fn(theme, p, pal)}</svg>')


if __name__ == "__main__":
    os.makedirs(f"{OUT}/svg", exist_ok=True)
    for i, (name, fn, pal) in enumerate(MARKS, 1):
        for t in ("dark", "light"):
            open(f"{OUT}/svg/{i}_{name}_{pal}_{t}.svg", "w").write(lockup(fn, pal, t))
            open(f"{OUT}/svg/icon_{i}_{name}_{pal}_{t}.svg", "w").write(icon(fn, pal, t))
    print("ok")
