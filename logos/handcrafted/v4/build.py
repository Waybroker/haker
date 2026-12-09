"""Cybersolved v4: the v3 visual language (pixel, glass, aura, dot, scan, orb) pushed further,
in the blue/violet palette plus new palettes (acid lime, ember, aqua)."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from build import text_path, metric  # noqa: E402

OUT = os.path.dirname(os.path.abspath(__file__))
BG = {"dark": "#07080D", "light": "#F6F6F9"}
INK = {"dark": "#FFFFFF", "light": "#0B0D14"}

# palette: (base fill, blobs [(dx, dy, r, colour)], flat ramp a -> b -> c)
PAL = {
    "bv": ("#3B4FE6", [(-40, -40, 70, "#8FB4FF"), (45, -25, 60, "#8B5CF6"), (5, 55, 70, "#3A2BC9"),
                       (50, 45, 40, "#D27BF7"), (-55, 30, 45, "#2F6BFF")], ("#3D6BFF", "#8B5CF6", "#C26BF2")),
    "lime": ("#14B88A", [(-38, -42, 66, "#F2FF8A"), (42, -30, 58, "#B6F33D"), (0, 55, 72, "#0E8F6A"),
                         (52, 40, 40, "#2BE0B0"), (-55, 25, 45, "#C8FF4D")], ("#C8FF4D", "#2BE0B0", "#0E9F6E")),
    "ember": ("#E8452E", [(-40, -40, 66, "#FFD08A"), (44, -28, 58, "#FF6A3D"), (0, 55, 72, "#B5124F"),
                          (52, 42, 40, "#FF3D7F"), (-56, 26, 45, "#FF9A4D")], ("#FFB05C", "#FF5E3A", "#D61F69")),
    "aqua": ("#0E8FE9", [(-40, -40, 68, "#B5FBFF"), (44, -26, 58, "#22D3EE"), (2, 56, 72, "#1E40AF"),
                         (52, 42, 40, "#3B82F6"), (-56, 26, 45, "#67E8F9")], ("#7DF9FF", "#22D3EE", "#2563EB")),
}


def lerp(c1, c2, t):
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02X}" for x, y in zip(a, b))


def ramp(pal, t):
    a, b, c = PAL[pal][2]
    t = max(0.0, min(1.0, t))
    return lerp(a, b, t / 0.6) if t < 0.6 else lerp(b, c, (t - 0.6) / 0.4)


def aura(p, pal, cx, cy, r, blur=None, spec=True):
    """Clipped aura sphere: blurred colour blobs + soft specular light + rim."""
    base, blobs, _ = PAL[pal]
    k = r / 88
    blur = blur or 22 * k
    b = "".join(f'<circle cx="{cx + dx * k:.2f}" cy="{cy + dy * k:.2f}" r="{rr * k:.2f}" fill="{col}"/>'
                for dx, dy, rr, col in blobs)
    s = (f'<defs><filter id="{p}bl" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="{blur:.2f}"/></filter>'
         f'<clipPath id="{p}cl"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>'
         f'<radialGradient id="{p}sp" cx=".3" cy=".24" r=".75"><stop offset="0" stop-color="#fff" stop-opacity=".6"/>'
         f'<stop offset=".42" stop-color="#fff" stop-opacity="0"/></radialGradient>'
         f'<radialGradient id="{p}rim" cx=".5" cy=".5" r=".5"><stop offset=".82" stop-color="#000" stop-opacity="0"/>'
         f'<stop offset="1" stop-color="#000" stop-opacity=".28"/></radialGradient></defs>'
         f'<g clip-path="url(#{p}cl)"><rect x="{cx - r}" y="{cy - r}" width="{2 * r}" height="{2 * r}" fill="{base}"/>'
         f'<g filter="url(#{p}bl)">{b}</g>')
    if spec:
        s += (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#{p}rim)"/>'
              f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#{p}sp)"/>')
    return s + "</g>"


# ---------------- marks (200x200) ----------------

def mark_dissolve(theme, p, pal="bv"):
    """Pixel C that dissolves into finer pixels toward its open ends: raw data resolving."""
    n, cell = 11, 200 / 11
    out = ""
    for j in range(n):
        for i in range(n):
            x, y = (i + .5) * cell - 100, (j + .5) * cell - 100
            d = math.hypot(x, y)
            if not (52 <= d <= 96):
                continue
            ang = math.degrees(math.atan2(-y, x)) % 360  # 0 = right
            if ang < 42 or ang > 318:
                continue
            dist = min(ang - 42, 318 - ang) / 138  # 0 at tips, 1 at back of C
            s = cell * (0.30 + 0.62 * min(1, dist * 1.6))
            col = ramp(pal, (i + j) / (2 * (n - 1)))
            out += (f'<rect x="{100 + x - s / 2:.2f}" y="{100 + y - s / 2:.2f}" width="{s:.2f}" height="{s:.2f}" '
                    f'rx="{s * .18:.2f}" fill="{col}"/>')
    k = cell * 1.25
    out += f'<rect x="{150 - k / 2:.2f}" y="{100 - k / 2:.2f}" width="{k:.2f}" height="{k:.2f}" rx="{k * .2:.2f}" fill="{ramp(pal, 1)}"/>'
    return out


def mark_glass(theme, p, pal="lime"):
    """Frosted glass capsule over an aura sphere; a single crisp light dot sits on the glass."""
    gx, gy, gw, gh, gr = 16, 70, 132, 112, 40
    dark = theme == "dark"
    sphere = aura(p + "s", pal, 124, 80, 64)
    blurred = aura(p + "b", pal, 124, 80, 64, blur=30, spec=False)
    return (f'<defs><clipPath id="{p}gc"><rect x="{gx}" y="{gy}" width="{gw}" height="{gh}" rx="{gr}"/></clipPath>'
            f'<filter id="{p}fb" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="10"/></filter>'
            f'<filter id="{p}sh" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="9"/></filter>'
            f'<linearGradient id="{p}e" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="{".8" if dark else "1"}"/>'
            f'<stop offset=".45" stop-color="#fff" stop-opacity=".06"/><stop offset="1" stop-color="#fff" stop-opacity=".5"/></linearGradient>'
            f'<linearGradient id="{p}sh2" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".25"/>'
            f'<stop offset=".55" stop-color="#fff" stop-opacity="0"/></linearGradient></defs>'
            f'{sphere}'
            f'<rect x="{gx + 4}" y="{gy + 12}" width="{gw}" height="{gh}" rx="{gr}" fill="#000" opacity="{".45" if dark else ".12"}" filter="url(#{p}sh)"/>'
            f'<g clip-path="url(#{p}gc)"><rect x="{gx}" y="{gy}" width="{gw}" height="{gh}" fill="{BG[theme]}"/>'
            f'<g opacity=".95" filter="url(#{p}fb)">{blurred}</g>'
            f'<rect x="{gx}" y="{gy}" width="{gw}" height="{gh}" fill="#fff" opacity="{".14" if dark else ".34"}"/>'
            f'<rect x="{gx}" y="{gy}" width="{gw}" height="{gh}" fill="url(#{p}sh2)"/></g>'
            f'<rect x="{gx + .75}" y="{gy + .75}" width="{gw - 1.5}" height="{gh - 1.5}" rx="{gr - .75}" fill="none" stroke="url(#{p}e)" stroke-width="1.5"/>'
            + ('' if dark else f'<rect x="{gx}" y="{gy}" width="{gw}" height="{gh}" rx="{gr}" fill="none" stroke="#0B0D14" stroke-opacity=".07"/>')
            )


def mark_split(theme, p, pal="ember"):
    """Aura sphere sliced on a diagonal; the halves slip apart along the cut."""
    a = math.radians(28)
    ux, uy = math.sin(a), -math.cos(a)  # along the cut (up-right)
    sh = 7
    big = 400
    # half-planes on either side of the cut line through the centre
    nx, ny = math.cos(a), math.sin(a)  # normal
    def half(sign):
        cx, cy = 100 + sign * nx * (big / 2 + 6), 100 + sign * ny * (big / 2 + 6)
        return (f'<rect x="{cx - big / 2:.2f}" y="{cy - big / 2:.2f}" width="{big}" height="{big}" '
                f'transform="rotate(28 {cx:.2f} {cy:.2f})"/>')
    sphere = aura(p + "o", pal, 100, 100, 86)
    return (f'<defs><clipPath id="{p}h1">{half(-1)}</clipPath><clipPath id="{p}h2">{half(1)}</clipPath></defs>'
            f'<g transform="translate({-ux * sh:.2f} {-uy * sh:.2f})"><g clip-path="url(#{p}h1)">{sphere}</g></g>'
            f'<g transform="translate({ux * sh:.2f} {uy * sh:.2f})"><g clip-path="url(#{p}h2)">{aura(p + "o2", pal, 100, 100, 86)}</g></g>')


def mark_dotring(theme, p, pal="aqua"):
    """Halftone torus: three rings of dots, sized by light, colour swept around the ring."""
    out = ""
    for ri, (R, cnt) in enumerate([(88, 30), (68, 23), (48, 16)]):
        for k in range(cnt):
            t = 2 * math.pi * k / cnt + ri * 0.12
            x, y = 100 + R * math.cos(t), 100 - R * math.sin(t)
            light = 0.5 + 0.5 * math.cos(t - math.radians(135))
            r = (2.2 + 3.6 * light) * (1.0 - ri * 0.08)
            col = ramp(pal, (k / cnt + ri * 0.15) % 1)
            out += f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" fill="{col}"/>'
    return out + aura(p + "c", pal, 100, 100, 22)


def mark_scan(theme, p, pal="bv"):
    """Scan frame in gradient, glass-rimmed aura core, a single scan line crossing it."""
    L, a, sw = 54, 26, 13
    out = (f'<defs><linearGradient id="{p}g" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="200" y2="200">'
           f'<stop offset="0" stop-color="{ramp(pal, 0)}"/><stop offset=".6" stop-color="{ramp(pal, .6)}"/>'
           f'<stop offset="1" stop-color="{ramp(pal, 1)}"/></linearGradient>'
           f'<linearGradient id="{p}ln" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
           f'<stop offset=".5" stop-color="#fff" stop-opacity=".95"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient></defs>')
    for sx, sy in ((0, 0), (1, 0), (0, 1), (1, 1)):
        x0, y0 = (12 if sx == 0 else 188), (12 if sy == 0 else 188)
        dx, dy = (1 if sx == 0 else -1), (1 if sy == 0 else -1)
        sweep = 1 if dx * dy > 0 else 0
        d = f"M{x0} {y0 + dy * L} V{y0 + dy * a} A{a} {a} 0 0 {sweep} {x0 + dx * a} {y0} H{x0 + dx * L}"
        out += f'<path d="{d}" fill="none" stroke="url(#{p}g)" stroke-width="{sw}" stroke-linecap="round"/>'
    out += aura(p + "c", pal, 100, 100, 42)
    out += (f'<circle cx="100" cy="100" r="50" fill="none" stroke="{INK[theme]}" stroke-opacity=".18" stroke-width="1.5"/>'
            f'<rect x="40" y="111" width="120" height="2.5" rx="1.25" fill="url(#{p}ln)"/>')
    return out


MARKS = [("dissolve", mark_dissolve, "bv"), ("glass", mark_glass, "lime"), ("split", mark_split, "ember"),
         ("dotring", mark_dotring, "aqua"), ("scan", mark_scan, "bv"), ("split", mark_split, "bv"),
         ("glass", mark_glass, "bv")]


# ---------------- lockups ----------------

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


def wordmark_orb(theme, pal="bv", weight="SemiBold", tracking=-0.03):
    """'cybersolved' with the o as a live aura sphere plus a glass ring around it."""
    p = f"wo-{pal}-{theme}-"
    size, pad, H = 200, 150, 520
    xh = metric(weight, "sxHeight") * size
    base = H / 2 + xh / 2 + 4
    _, w1 = text_path("cybers", weight, size, 0, 0, tracking)
    _, wo = text_path("o", weight, size, 0, 0, tracking)
    _, w2 = text_path("lved", weight, size, 0, 0, tracking)
    W = int(pad + w1 + wo + w2 + pad + 2 * tracking * size)
    d1, _ = text_path("cybers", weight, size, pad, base, tracking)
    ocx = pad + w1 + tracking * size + wo / 2
    d2, _ = text_path("lved", weight, size, pad + w1 + wo + 2 * tracking * size, base, tracking)
    r = xh * 0.5
    return svg(W, H, theme, f'<path d="{d1}" fill="{INK[theme]}"/>{aura(p, pal, ocx, base - xh / 2, r)}'
                            f'<path d="{d2}" fill="{INK[theme]}"/>')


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
    for pal in ("bv", "lime"):
        for t in ("dark", "light"):
            open(f"{OUT}/svg/8_orb_wordmark_{pal}_{t}.svg", "w").write(wordmark_orb(t, pal))
    print("ok")
