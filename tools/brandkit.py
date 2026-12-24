"""Blackfern Studios brand kit: geometry, text-to-path, SVG writer and PNG rasterizer.

Every graphic is a list of layers. A layer is a set of closed polygons (even-odd fill) with one colour and an
opacity, so the SVG and the PNG come from exactly the same geometry.
"""

from __future__ import annotations

import math
import os
from dataclasses import dataclass, field

from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont
from PIL import Image, ImageChops, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FONTS = os.path.join(ROOT, "fonts")

# ---------------------------------------------------------------- palette
BLACK = "#0C0F0D"  # Blackfern Black (backgrounds)
GRAPHITE = "#171C19"  # panels, cards
MOSS = "#2F4A36"  # deep green, secondary surfaces
FERN = "#7DA36B"  # primary accent
BONE = "#E9E5D8"  # primary text on dark
BRASS = "#C8A24A"  # small highlights only
STONE = "#8A9089"  # secondary text

Pt = tuple[float, float]
Contour = list[Pt]


@dataclass
class Layer:
    contours: list[Contour]
    color: str
    opacity: float = 1.0


@dataclass
class Graphic:
    width: int
    height: int
    background: str | None = None  # None = transparent
    layers: list[Layer] = field(default_factory=list)
    glow: tuple[float, float, float, str, float] | None = None  # cx, cy, radius, colour, opacity

    def add(self, contours: list[Contour], color: str, opacity: float = 1.0) -> None:
        if contours:
            self.layers.append(Layer(contours, color, opacity))


# ---------------------------------------------------------------- geometry helpers
def bezier2(p0: Pt, p1: Pt, p2: Pt, n: int = 16) -> list[Pt]:
    out = []
    for i in range(n + 1):
        t = i / n
        a, b, c = (1 - t) ** 2, 2 * (1 - t) * t, t * t
        out.append((a * p0[0] + b * p1[0] + c * p2[0], a * p0[1] + b * p1[1] + c * p2[1]))
    return out


def transform(contours: list[Contour], scale: float, dx: float, dy: float) -> list[Contour]:
    return [[(x * scale + dx, y * scale + dy) for x, y in c] for c in contours]


def rect(x: float, y: float, w: float, h: float) -> Contour:
    return [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]


def line(p0: Pt, p1: Pt, width: float) -> Contour:
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    length = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / length * width / 2, dx / length * width / 2
    return [(p0[0] + nx, p0[1] + ny), (p1[0] + nx, p1[1] + ny), (p1[0] - nx, p1[1] - ny), (p0[0] - nx, p0[1] - ny)]


def corner_brackets(x: float, y: float, w: float, h: float, arm: float, t: float) -> list[Contour]:
    """HUD-style corner marks around a box."""
    out = []
    for cx, cy, sx, sy in ((x, y, 1, 1), (x + w, y, -1, 1), (x, y + h, 1, -1), (x + w, y + h, -1, -1)):
        out.append(rect(min(cx, cx + sx * arm), min(cy, cy + sy * t), arm, t))
        out.append(rect(min(cx, cx + sx * t), min(cy, cy + sy * arm), t, arm))
    return out


# ---------------------------------------------------------------- the mark
def fern_mark() -> list[Contour]:
    """The Blackfern mark in a 1000 x 1000 box (y down): an angular fern frond whose tip unrolls into a fiddlehead."""
    cx = 500.0
    gap = 16.0  # negative space between stem and pinnae
    out: list[Contour] = []

    # stem, tapering, with an angled cut at the base
    y_bot, y_top = 950.0, 300.0
    w_bot, w_top = 42.0, 22.0
    out.append(
        [
            (cx - w_bot / 2, y_bot),
            (cx - w_top / 2, y_top - 8),  # reaches into the spiral so no seam shows
            (cx + w_top / 2, y_top - 8),
            (cx + w_bot / 2, y_bot - 24),
        ]
    )

    # pinnae: pointed blades that curve upward, alternating left/right. Lanceolate outline:
    # widest just above the base, narrowing to the tip.
    pairs = 5
    for k in range(pairs):
        f = k / (pairs - 1)
        length = 330 * (0.78 + 0.22 * min(1.0, f / 0.3)) * (1 - 0.8 * f**1.3)
        thick = 60 * (1 - 0.45 * f)
        ang = math.radians(30 + 18 * f)
        for side in (1, -1):
            if k == pairs - 1 and side == 1:
                continue  # the fiddlehead takes the place of the top right pinna
            y0 = 830 - k * 112 + (0 if side == 1 else 56)
            stem_half = (w_bot / 2) + (w_top / 2 - w_bot / 2) * (y_bot - y0) / (y_bot - y_top)
            x0 = cx + side * (stem_half + gap)
            tip = (x0 + side * length * math.cos(ang), y0 - thick / 2 - length * math.sin(ang) - 14 * (1 - f))
            top0 = (x0, y0 - thick / 2)
            bot0 = (x0, y0 + thick / 2)
            # upper edge bows up a little, lower edge sweeps up more: the blade curls at its tip
            c_up = (x0 + side * length * 0.55, top0[1] - length * 0.40 * math.sin(ang) - 4)
            c_lo = (x0 + side * length * 0.72, bot0[1] - length * 0.16 * math.sin(ang))
            upper = bezier2(top0, c_up, tip)
            lower = bezier2(tip, c_lo, bot0)
            out.append(upper + lower[1:])

    # fiddlehead: the stem tip continues into a tapering spiral that curls to the right
    turns = 1.45
    r0, r1 = 104.0, 14.0
    centre = (cx + r0, y_top - 4)
    n = 90
    outer, inner = [], []
    for i in range(n + 1):
        t = i / n
        a = math.pi + t * turns * 2 * math.pi  # start on the left of the centre = the stem tip
        r = r0 + (r1 - r0) * t**0.85
        w = w_top * (1 - 0.72 * t)
        px, py = centre[0] + r * math.cos(a), centre[1] + r * math.sin(a)
        # normal points away from the centre
        nx, ny = math.cos(a), math.sin(a)
        outer.append((px + nx * w / 2, py + ny * w / 2))
        inner.append((px - nx * w / 2, py - ny * w / 2))
    out.append(outer + inner[::-1])
    return out


def mark_bounds() -> tuple[float, float, float, float]:
    pts = [p for c in fern_mark() for p in c]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


def placed_mark(x: float, y: float, height: float) -> list[Contour]:
    """Mark scaled so its bounding box has the given height, top-left corner at (x, y)."""
    x0, y0, x1, y1 = mark_bounds()
    s = height / (y1 - y0)
    return transform(fern_mark(), s, x - x0 * s, y - y0 * s)


def add_mark(g: Graphic, x: float, y: float, height: float, color: str, opacity: float = 1.0) -> None:
    """Each part of the mark is its own layer, so overlapping parts merge instead of cutting holes."""
    for c in placed_mark(x, y, height):
        g.add([c], color, opacity)


def mark_width(height: float) -> float:
    x0, y0, x1, y1 = mark_bounds()
    return (x1 - x0) * height / (y1 - y0)


# ---------------------------------------------------------------- text
class _FlatPen(BasePen):
    def __init__(self, glyphset):
        super().__init__(glyphset)
        self.contours: list[Contour] = []
        self.cur: Contour = []

    def _moveTo(self, p):
        self.cur = [p]

    def _lineTo(self, p):
        self.cur.append(p)

    def _curveToOne(self, p1, p2, p3):
        p0 = self.cur[-1]
        for i in range(1, 11):
            t = i / 10
            a, b, c, d = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t**3
            self.cur.append(
                (
                    a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0],
                    a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1],
                )
            )

    def _qCurveToOne(self, p1, p2):
        p0 = self.cur[-1]
        self.cur.extend(bezier2(p0, p1, p2, 8)[1:])

    def _closePath(self):
        if len(self.cur) > 2:
            self.contours.append(self.cur)
        self.cur = []

    _endPath = _closePath


_font_cache: dict[str, TTFont] = {}


def font(name: str) -> TTFont:
    if name not in _font_cache:
        _font_cache[name] = TTFont(os.path.join(FONTS, f"BarlowCondensed-{name}.ttf"))
    return _font_cache[name]


def text_width(s: str, weight: str, size: float, tracking: float = 0.0) -> float:
    f = font(weight)
    upem = f["head"].unitsPerEm
    cmap = f.getBestCmap()
    w = sum(f["hmtx"][cmap[ord(ch)]][0] for ch in s) * size / upem
    return w + tracking * size * (len(s) - 1)


def cap_height(weight: str, size: float) -> float:
    f = font(weight)
    return f["OS/2"].sCapHeight * size / f["head"].unitsPerEm


def text(s: str, weight: str, size: float, x: float, baseline: float, tracking: float = 0.0) -> list[Contour]:
    """Text as polygons. size = em size in px, tracking in em."""
    f = font(weight)
    upem = f["head"].unitsPerEm
    cmap = f.getBestCmap()
    gs = f.getGlyphSet()
    s_ = size / upem
    out: list[Contour] = []
    pen_x = x
    for ch in s:
        g = cmap[ord(ch)]
        pen = _FlatPen(gs)
        gs[g].draw(pen)
        for c in pen.contours:
            out.append([(pen_x + px * s_, baseline - py * s_) for px, py in c])
        pen_x += f["hmtx"][g][0] * s_ + tracking * size
    return out


# ---------------------------------------------------------------- output
def _hex(c: str) -> tuple[int, int, int]:
    c = c.lstrip("#")
    return int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)


def write_svg(g: Graphic, path: str) -> None:
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{g.width}" height="{g.height}" '
        f'viewBox="0 0 {g.width} {g.height}">'
    ]
    if g.glow:
        cx, cy, r, col, op = g.glow
        parts.append(
            f'<defs><radialGradient id="glow" cx="{cx}" cy="{cy}" r="{r}" gradientUnits="userSpaceOnUse">'
            f'<stop offset="0" stop-color="{col}" stop-opacity="{op}"/>'
            f'<stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient></defs>'
        )
    if g.background:
        parts.append(f'<rect width="{g.width}" height="{g.height}" fill="{g.background}"/>')
    if g.glow:
        parts.append(f'<rect width="{g.width}" height="{g.height}" fill="url(#glow)"/>')
    for layer in g.layers:
        d = " ".join("M" + " L".join(f"{x:.2f},{y:.2f}" for x, y in c) + " Z" for c in layer.contours)
        op = f' fill-opacity="{layer.opacity:g}"' if layer.opacity < 1 else ""
        parts.append(f'<path d="{d}" fill="{layer.color}" fill-rule="evenodd"{op}/>')
    parts.append("</svg>")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(parts))


def rasterize(g: Graphic, ss: int = 4) -> Image.Image:
    W, H = g.width * ss, g.height * ss
    base = Image.new("RGBA", (W, H), (*_hex(g.background), 255) if g.background else (0, 0, 0, 0))
    if g.glow:
        cx, cy, r, col, op = g.glow
        grad = Image.radial_gradient("L").resize((int(2 * r * ss), int(2 * r * ss)), Image.BILINEAR)
        alpha = grad.point(lambda v: int((255 - v) * op))  # radial_gradient is 0 at centre
        glow = Image.new("RGBA", grad.size, (*_hex(col), 0))
        glow.putalpha(alpha)
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        layer.paste(glow, (int((cx - r) * ss), int((cy - r) * ss)), glow)
        base = Image.alpha_composite(base, layer)
    for lay in g.layers:
        mask = Image.new("1", (W, H), 0)
        for c in lay.contours:
            pts = [(x * ss, y * ss) for x, y in c]
            xs, ys = [p[0] for p in pts], [p[1] for p in pts]
            x0, y0 = max(int(min(xs)) - 1, 0), max(int(min(ys)) - 1, 0)
            x1, y1 = min(int(max(xs)) + 2, W), min(int(max(ys)) + 2, H)
            if x1 <= x0 or y1 <= y0:
                continue
            tile = Image.new("1", (x1 - x0, y1 - y0), 0)
            ImageDraw.Draw(tile).polygon([(x - x0, y - y0) for x, y in pts], fill=1)
            region = mask.crop((x0, y0, x1, y1))
            mask.paste(ImageChops.logical_xor(region, tile), (x0, y0))
        alpha = mask.convert("L")
        if lay.opacity < 1:
            alpha = alpha.point(lambda v, o=lay.opacity: int(v * o))
        col = Image.new("RGBA", (W, H), (*_hex(lay.color), 0))
        col.putalpha(alpha)
        base = Image.alpha_composite(base, col)
    return base.resize((g.width, g.height), Image.LANCZOS)


def render_png(g: Graphic, path: str, ss: int = 4) -> None:
    rasterize(g, ss).save(path, optimize=True)


def export(g: Graphic, out_dir: str, name: str, svg: bool = True) -> None:
    os.makedirs(out_dir, exist_ok=True)
    if svg:
        write_svg(g, os.path.join(out_dir, name + ".svg"))
    render_png(g, os.path.join(out_dir, name + ".png"))
