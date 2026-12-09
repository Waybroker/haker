"""Cybersolved v6: typography-led identities, each with its own typeface and palette.
Fonts (OFL) are in ./fonts; text is converted to outlines with HarfBuzz shaping."""
import os
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen

OUT = os.path.dirname(os.path.abspath(__file__))
F = {
    "unb5": f"{OUT}/fonts/unbounded-latin-500-normal.ttf",
    "unb7": f"{OUT}/fonts/unbounded-latin-700-normal.ttf",
    "unb9": f"{OUT}/fonts/unbounded-latin-900-normal.ttf",
    "mich": f"{OUT}/fonts/michroma-latin-400-normal.ttf",
    "isi": f"{OUT}/fonts/instrument-serif-latin-400-italic.ttf",
    "syne": f"{OUT}/fonts/syne-latin-800-normal.ttf",
    "sg6": f"{OUT}/fonts/space-grotesk-latin-600-normal.ttf",
    "jbm": "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Medium.ttf",
    "jbx": "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-ExtraBold.ttf",
}
_c = {}


def _font(k):
    if k not in _c:
        _c[k] = (TTFont(F[k]), hb.Font(hb.Face(hb.Blob.from_file_path(F[k]))))
    return _c[k]


def text(s, k, size, x=0, base=0, tr=0.0):
    """-> (path d, advance width, (xmin, ymin, xmax, ymax) ink bounds in px)."""
    tt, hf = _font(k)
    upem = tt["head"].unitsPerEm
    buf = hb.Buffer()
    buf.add_str(s)
    buf.guess_segment_properties()
    hb.shape(hf, buf, {"kern": True, "liga": True})
    gs, order, sc = tt.getGlyphSet(), tt.getGlyphOrder(), size / upem
    pen_x, parts = 0.0, []
    bp = BoundsPen(gs)
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        name = order[info.codepoint]
        m = (sc, 0, 0, -sc, x + (pen_x + pos.x_offset) * sc, base - pos.y_offset * sc)
        sp = SVGPathPen(gs)
        gs[name].draw(TransformPen(sp, m))
        gs[name].draw(TransformPen(bp, m))
        parts.append(sp.getCommands())
        pen_x += pos.x_advance + tr * upem
    return " ".join(parts), (pen_x - tr * upem) * sc, bp.bounds


def svg(W, H, bg, body, defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
            f'<defs>{defs}</defs><rect width="{W}" height="{H}" fill="{bg}"/>{body}</svg>')


W, H = 1400, 560


def centered(s, k, size, cy, tr=0.0, cx=W / 2):
    """Place text with its ink box centred on (cx, cy)."""
    _, _, (x0, y0, x1, y1) = text(s, k, size, 0, 0, tr)
    return text(s, k, size, cx - (x0 + x1) / 2, cy - (y0 + y1) / 2, tr)


# 1 — Wide geometric (Unbounded), black + acid lime, terminal cursor block
def d1(theme):
    bg, ink, acc = ("#0A0A0A", "#F4F4F0", "#D4FF3A") if theme == "dark" else ("#F4F4F0", "#0A0A0A", "#0A0A0A")
    size = 118
    d, w, (x0, y0, x1, y1) = text("cybersolved", "unb7", size)
    blk = size * 0.42
    total = w + 18 + blk
    x = (W - total) / 2
    base = H / 2 + (y1 + y0) / -2
    d, w, b = text("cybersolved", "unb7", size, x, base)
    xh = -b[1] + base  # not used directly
    cur = (f'<rect x="{x + w + 18:.1f}" y="{base - size * .52:.1f}" width="{blk:.1f}" height="{size * .52:.1f}" fill="{acc}"/>')
    return svg(W, H, bg, f'<path d="{d}" fill="{ink}"/>{cur}')


# 2 — Wide technical caps (Michroma), deep navy + silver, split by a hairline
def d2(theme):
    bg, ink, sub, line = ("#0B1630", "#E8ECF4", "#7D8BA8", "#3D6BFF") if theme == "dark" else ("#EEF1F7", "#0B1630", "#5B6785", "#2F55E8")
    size = 64
    d, w, b = centered("CYBERSOLVED", "mich", size, H / 2 - 30, tr=0.12)
    ds, ws, bs = centered("SECURITY  ·  SOLVED", "jbm", 22, H / 2 + 58, tr=0.32)
    lw = b[2] - b[0]
    return svg(W, H, bg, f'<path d="{d}" fill="{ink}"/>'
                         f'<rect x="{b[0]:.1f}" y="{H / 2 + 18}" width="{lw:.1f}" height="2" fill="{line}"/>'
                         f'<rect x="{b[0]:.1f}" y="{H / 2 + 14}" width="{lw * .18:.1f}" height="10" fill="{line}"/>'
                         f'<path d="{ds}" fill="{sub}"/>')


# 3 — Editorial serif italic (Instrument Serif), warm cream + ink, unexpected for security
def d3(theme):
    bg, ink, sub, acc = ("#F1ECE2", "#141210", "#6E665A", "#C2410C") if theme == "light" else ("#141210", "#F1ECE2", "#9E9688", "#FF7A3D")
    size = 210
    d, w, b = centered("Cybersolved", "isi", size, H / 2 - 20)
    dt, _, bt = centered("— CYBER SECURITY STUDIO —", "jbm", 20, b[3] - 0 + 70 - 20 + 0, tr=0.28)
    _, _, (_, y0, _, y1) = text("Cybersolved", "isi", size)
    baseline = H / 2 - 20 - (y0 + y1) / 2
    dot = f'<circle cx="{b[2] + 20:.1f}" cy="{baseline - 13:.1f}" r="13" fill="{acc}"/>'
    return svg(W, H, bg, f'<path d="{d}" fill="{ink}"/>{dot}<path d="{dt}" fill="{sub}"/>')


# 4 — Bold stacked block (Syne ExtraBold), electric cobalt badge
def d4(theme):
    bg = "#0A0A0A" if theme == "dark" else "#F4F4F0"
    blue, white = "#2B3BFF", "#FFFFFF"
    size = 112
    d1_, w1, b1 = text("CYBER", "syne", size, 0, 0, -0.01)
    d2_, w2, b2 = text("SOLVED", "syne", size, 0, 0, -0.01)
    cap = b1[3] - b1[1]
    pad, lead = 46, 22
    bw = max(b1[2] - b1[0], b2[2] - b2[0]) + 2 * pad
    bh = 2 * cap + lead + 2 * pad
    x0, y0 = (W - bw) / 2, (H - bh) / 2
    t1, _, _ = text("CYBER", "syne", size, x0 + pad - b1[0], y0 + pad + cap, -0.01)
    t2, _, _ = text("SOLVED", "syne", size, x0 + pad - b2[0], y0 + pad + 2 * cap + lead, -0.01)
    sq = 26
    return svg(W, H, bg, f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{bw:.1f}" height="{bh:.1f}" fill="{blue}"/>'
                         f'<path d="{t1}" fill="{white}"/><path d="{t2}" fill="{white}"/>'
                         f'<rect x="{x0 + bw - pad - sq:.1f}" y="{y0 + pad + 6:.1f}" width="{sq}" height="{sq}" fill="#D4FF3A"/>')


# 5 — Terminal: mono 'cs_' tile + Space Grotesk wordmark, black + mint
def d5(theme):
    bg, ink, tile, tink, acc = (("#07090A", "#ECFFF6", "#12F0A6", "#04140D", "#04140D") if theme == "dark"
                                else ("#F3F6F4", "#07090A", "#07090A", "#12F0A6", "#12F0A6"))
    T = 190
    dm, wm, bm = text("cs", "jbx", 112, 0, 0, -0.04)
    size = 124
    dw, ww, bw = text("cybersolved", "sg6", size, 0, 0, -0.035)
    gap = 56
    total = T + gap + (bw[2] - bw[0])
    x = (W - total) / 2
    ty = (H - T) / 2
    mx = x + 30
    dm, wm, bm = text("cs", "jbx", 112, mx, ty + T - 52, -0.04)
    under = f'<rect x="{bm[2] + 8:.1f}" y="{ty + T - 58:.1f}" width="34" height="11" fill="{tink}"/>'
    xh = 0.5 * size
    dw, _, _ = text("cybersolved", "sg6", size, x + T + gap - bw[0], H / 2 + (bw[3] - bw[1]) / 2 - (bw[3] + bw[1] - bw[1]) * 0 - 8 - (bw[3] - bw[1]) * 0, -0.035)
    _, _, bb = text("cybersolved", "sg6", size, 0, 0, -0.035)
    base = H / 2 + (-(bb[1] + bb[3]) / 2)
    dw, _, _ = text("cybersolved", "sg6", size, x + T + gap - bw[0], base, -0.035)
    return svg(W, H, bg, f'<rect x="{x:.1f}" y="{ty:.1f}" width="{T}" height="{T}" rx="44" fill="{tile}"/>'
                         f'<path d="{dm}" fill="{tink}"/>{under}<path d="{dw}" fill="{ink}"/>')


# 6 — Heavy monogram (Unbounded Black) with knocked-out overlap, signal red-orange
def d6(theme):
    bg, ink, red = ("#0B0B0C", "#F5F5F2", "#FF4A1C") if theme == "dark" else ("#F5F5F2", "#0B0B0C", "#FF4A1C")
    msize = 230
    dc, wc, bc = text("C", "unb9", msize)
    ds, wsx, bs = text("S", "unb9", msize)
    ov = 52
    mw = (bc[2] - bc[0]) + (bs[2] - bs[0]) - ov
    size = 82
    _, _, bw = text("cybersolved", "unb5", size, 0, 0, -0.02)
    gap = 60
    total = mw + gap + (bw[2] - bw[0])
    x = (W - total) / 2
    capc = bc[3] - bc[1]
    base = H / 2 + capc / 2
    dc, _, bc2 = text("C", "unb9", msize, x - bc[0], base)
    sx = bc2[2] - ov - bs[0]
    ds, _, bs2 = text("S", "unb9", msize, sx, base)
    m = "m6" + theme
    mask = (f'<mask id="{m}"><rect width="{W}" height="{H}" fill="#fff"/>'
            f'<path d="{ds}" fill="#000" stroke="#000" stroke-width="18" stroke-linejoin="round"/></mask>')
    bw_base = H / 2 + (-(bw[1] + bw[3]) / 2)
    dw, _, _ = text("cybersolved", "unb5", size, bs2[2] + gap - bw[0], bw_base, -0.02)
    return svg(W, H, bg, f'<path d="{dc}" fill="{ink}" mask="url(#{m})"/><path d="{ds}" fill="{red}"/>'
                         f'<path d="{dw}" fill="{ink}"/>', defs=mask)


if __name__ == "__main__":
    os.makedirs(f"{OUT}/svg", exist_ok=True)
    names = ["wide_cursor", "tech_caps", "serif_editorial", "stacked_block", "terminal_tile", "cs_monogram"]
    for i, (n, fn) in enumerate(zip(names, [d1, d2, d3, d4, d5, d6]), 1):
        for t in ("dark", "light"):
            open(f"{OUT}/svg/{i}_{n}_{t}.svg", "w").write(fn(t))
    print("ok")
