"""Icon set in the shape language of the mark: flat blades, chamfered corners, cut-outs instead of outlines.

Every icon lives in a 100 x 100 box (y down) and is a list of parts. A part is (contours, colour); the contours of
one part are filled even-odd, so a contour inside another one is a hole.
"""

from __future__ import annotations

import math

import brandkit as bk
from brandkit import BONE, BRASS, FERN, STONE, Contour, Graphic, Pt

Part = tuple[list[Contour], str]


# ---------------------------------------------------------------- shapes
def cham(x: float, y: float, w: float, h: float, c: float, corners: str = "tl tr br bl") -> Contour:
    """Rectangle with cut corners."""
    on = corners.split()
    out: Contour = []
    out += [(x, y + c), (x + c, y)] if "tl" in on else [(x, y)]
    out += [(x + w - c, y), (x + w, y + c)] if "tr" in on else [(x + w, y)]
    out += [(x + w, y + h - c), (x + w - c, y + h)] if "br" in on else [(x + w, y + h)]
    out += [(x + c, y + h), (x, y + h - c)] if "bl" in on else [(x, y + h)]
    return out


def disc(cx: float, cy: float, r: float, n: int = 64) -> Contour:
    return [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def ellipse(cx: float, cy: float, rx: float, ry: float, n: int = 64) -> Contour:
    return [(cx + rx * math.cos(2 * math.pi * i / n), cy + ry * math.sin(2 * math.pi * i / n)) for i in range(n)]


def arc(cx: float, cy: float, r: float, a0: float, a1: float, width: float, n: int = 40) -> Contour:
    """Band along a circle, angles in degrees (0 = right, 90 = down)."""
    pts = [math.radians(a0 + (a1 - a0) * i / n) for i in range(n + 1)]
    outer = [(cx + (r + width / 2) * math.cos(a), cy + (r + width / 2) * math.sin(a)) for a in pts]
    inner = [(cx + (r - width / 2) * math.cos(a), cy + (r - width / 2) * math.sin(a)) for a in pts]
    return outer + inner[::-1]


def stroke(pts: list[Pt], width: float) -> Contour:
    """Open polyline with mitred joints and flat ends."""

    def side(sign: float) -> list[Pt]:
        out = []
        for i, (x, y) in enumerate(pts):
            dirs = []
            if i > 0:
                dirs.append((x - pts[i - 1][0], y - pts[i - 1][1]))
            if i < len(pts) - 1:
                dirs.append((pts[i + 1][0] - x, pts[i + 1][1] - y))
            ns = [(-dy / math.hypot(dx, dy), dx / math.hypot(dx, dy)) for dx, dy in dirs]
            nx, ny = sum(n[0] for n in ns) / len(ns), sum(n[1] for n in ns) / len(ns)
            k = nx * nx + ny * ny
            out.append((x + sign * nx / k * width / 2, y + sign * ny / k * width / 2))
        return out

    return side(1) + side(-1)[::-1]


def star(cx: float, cy: float, r: float, inner: float = 0.45, points: int = 5) -> Contour:
    out = []
    for i in range(points * 2):
        a = -math.pi / 2 + i * math.pi / points
        k = r if i % 2 == 0 else r * inner
        out.append((cx + k * math.cos(a), cy + k * math.sin(a)))
    return out


def rotate(contours: list[Contour], deg: float, cx: float = 50, cy: float = 50) -> list[Contour]:
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return [[(cx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c) for x, y in k] for k in contours]


def mirror(contours: list[Contour], cx: float = 50) -> list[Contour]:
    return [[(2 * cx - x, y) for x, y in k] for k in contours]


def glyph(ch: str, size: float, cx: float, cy: float) -> list[Contour]:
    """A letter from the brand font, centred on (cx, cy)."""
    c = bk.text(ch, "ExtraBold", size, 0, 0)
    xs, ys = [p[0] for k in c for p in k], [p[1] for k in c for p in k]
    dx, dy = cx - (min(xs) + max(xs)) / 2, cy - (min(ys) + max(ys)) / 2
    return [[(x + dx, y + dy) for x, y in k] for k in c]


def fern(parts: list[int], color: str, box: float = 96) -> list[Part]:
    """Some parts of the mark (0 = stem, 1..9 = blades from the bottom up, 10 = fiddlehead), fitted into the box."""
    full = bk.fern_mark()
    cs = [full[i] for i in parts]
    xs, ys = [p[0] for c in cs for p in c], [p[1] for c in cs for p in c]
    w, h = max(xs) - min(xs), max(ys) - min(ys)
    s = box / max(w, h)
    dx, dy = 50 - (min(xs) + max(xs)) / 2 * s, 50 - (min(ys) + max(ys)) / 2 * s
    return [([c], color) for c in bk.transform(cs, s, dx, dy)]


def fiddle(color: str) -> list[Part]:
    """The curled tip alone, much bolder than in the mark so it survives at 20 px."""
    cx, cy, r0, r1, turns, n = 56.0, 36.0, 27.0, 5.0, 1.4, 90
    outer, inner = [], []
    for k in range(n + 1):
        t = k / n
        a = math.pi + t * turns * 2 * math.pi
        r, w = r0 + (r1 - r0) * t**0.9, 12.5 * (1 - 0.5 * t)
        outer.append((cx + (r + w / 2) * math.cos(a), cy + (r + w / 2) * math.sin(a)))
        inner.append((cx + (r - w / 2) * math.cos(a), cy + (r - w / 2) * math.sin(a)))
    x = cx - r0
    stem = [(x - 6.25, cy), (x + 6.25, cy), (x + 8, 90), (x - 8, 97)]
    return [([outer + inner[::-1]], color), ([stem], color)]


# ---------------------------------------------------------------- the icons
def icon_set() -> dict[str, list[Part]]:
    i: dict[str, list[Part]] = {}
    i["fern"] = fern(list(range(11)), FERN)

    # channels and topics
    i["rules"] = [([[(20, 6), (62, 6), (82, 26), (82, 94), (20, 94)], bk.rect(33, 36, 36, 8), bk.rect(33, 53, 36, 8), bk.rect(33, 70, 22, 8)], FERN)]
    i["news"] = [
        ([[(6, 36), (30, 36), (70, 12), (70, 80), (30, 56), (6, 56)]], FERN),
        ([[(14, 62), (30, 62), (38, 90), (22, 90)]], FERN),
        ([stroke([(78, 32), (92, 24)], 8)], BRASS),
        ([stroke([(79, 46), (95, 46)], 8)], BRASS),
        ([stroke([(78, 60), (92, 68)], 8)], BRASS),
    ]
    pad = [(24, 24), (76, 24), (92, 40), (98, 78), (84, 84), (68, 64), (32, 64), (16, 84), (2, 78), (8, 40)]
    plus = [(27, 34), (34, 34), (34, 41), (41, 41), (41, 48), (34, 48), (34, 55), (27, 55), (27, 48), (20, 48), (20, 41), (27, 41)]
    i["games"] = [([pad, plus, disc(63, 50, 5.4), disc(75, 39, 5.4)], FERN)]
    i["roles"] = [([[(8, 8), (52, 8), (94, 50), (50, 94), (8, 52)], disc(29, 29, 8)], FERN)]
    i["support"] = [([[(6, 16), (16, 6), (84, 6), (94, 16), (94, 64), (84, 74), (50, 74), (26, 96), (26, 74), (16, 74), (6, 64)], *glyph("?", 66, 50, 40)], FERN)]
    tick = [(4, 24), (96, 24), (96, 40), (87, 50), (96, 60), (96, 76), (4, 76), (4, 60), (13, 50), (4, 40)]
    i["ticket"] = [(rotate([tick, bk.rect(62, 32, 6, 9), bk.rect(62, 46, 6, 9), bk.rect(62, 60, 6, 9), star(38, 51, 15)], -14), FERN)]
    i["link"] = [([[(36, 10), (90, 10), (90, 64), (73, 64), (73, 39), (23, 89), (11, 77), (61, 27), (36, 27)]], FERN)]
    i["play"] = [([[(16, 6), (92, 50), (16, 94)]], FERN)]
    i["yes"] = [([stroke([(10, 52), (38, 80), (90, 22)], 18)], FERN)]
    i["no"] = [([[(24, 10), (50, 36), (76, 10), (90, 24), (64, 50), (90, 76), (76, 90), (50, 64), (24, 90), (10, 76), (36, 50), (10, 24)]], STONE)]
    up = [(50, 6), (94, 54), (67, 54), (67, 94), (33, 94), (33, 54), (6, 54)]
    i["up"] = [([up], FERN)]
    i["down"] = [([[(x, 100 - y) for x, y in up]], STONE)]
    i["dot"] = [([[(50, 26), (74, 50), (50, 74), (26, 50)]], FERN)]
    legs = [
        stroke([(32, 44), (14, 36), (8, 24)], 7),
        bk.rect(4, 55, 28, 7),
        stroke([(32, 72), (14, 78), (8, 92)], 7),
    ]
    i["bug"] = [([[(34, 28), (40, 12), (60, 12), (66, 28)]], FERN), ([cham(30, 33, 40, 61, 14, "br bl"), bk.rect(46.5, 44, 7, 50)], FERN)]
    i["bug"] += [([c], FERN) for c in legs + mirror(legs)]
    bulb = [p for p in disc(50, 37, 31, 96) if p[1] < 58] + []
    bulb.sort(key=lambda p: math.atan2(p[1] - 37, p[0] - 50) if math.atan2(p[1] - 37, p[0] - 50) > math.pi / 2 else math.atan2(p[1] - 37, p[0] - 50) + 2 * math.pi)
    i["idea"] = [([bulb + [(64, 70), (36, 70)]], BRASS), ([bk.rect(36, 75, 28, 7)], FERN), ([[(36, 87), (64, 87), (56, 97), (44, 97)]], FERN)]
    bow = [(48, 26), (30, 6), (14, 14), (26, 26)]
    i["code"] = [
        ([bk.rect(12, 49, 32, 45), bk.rect(56, 49, 32, 45), bk.rect(6, 28, 38, 16), bk.rect(56, 28, 38, 16)], FERN),
        ([bk.rect(47, 28, 6, 66)], BRASS),
        ([bow], BRASS),
        (mirror([bow]), BRASS),
    ]
    i["lock"] = [
        ([cham(14, 44, 72, 50, 8), [(50, 58), (57, 65), (54, 72), (54, 82), (46, 82), (46, 72), (43, 65)]], FERN),
        ([[(24, 44), (24, 26), (40, 6), (60, 6), (76, 26), (76, 44), (64, 44), (64, 30), (55, 18), (45, 18), (36, 30), (36, 44)]], FERN),
    ]
    i["voice"] = [
        ([cham(35, 4, 30, 54, 11)], FERN),
        ([stroke([(20, 38), (20, 52), (38, 72), (62, 72), (80, 52), (80, 38)], 9)], FERN),
        ([bk.rect(45.5, 72, 9, 14)], FERN),
        ([bk.rect(28, 86, 44, 9)], FERN),
    ]
    i["people"] = [
        ([disc(35, 28, 17)], FERN),
        ([[(4, 90), (4, 66), (18, 52), (52, 52), (66, 66), (66, 90)]], FERN),
        ([disc(72, 34, 13)], STONE),
        ([[(73, 90), (73, 62), (65, 54), (82, 54), (97, 68), (97, 90)]], STONE),
    ]
    i["clock"] = [([disc(50, 50, 45), disc(50, 50, 33)], FERN), ([stroke([(50, 26), (50, 52), (67, 62)], 9)], FERN)]
    i["bell"] = [
        ([[(43, 4), (57, 4), (57, 12), (76, 26), (80, 60), (94, 78), (6, 78), (20, 60), (24, 26), (43, 12)]], FERN),
        ([[(36, 83), (64, 83), (50, 97)]], BRASS),
    ]
    i["globe"] = [
        ([disc(50, 50, 46), disc(50, 50, 37)], FERN),
        ([ellipse(50, 50, 23, 42), ellipse(50, 50, 14.5, 38)], FERN),
        ([bk.rect(10, 45.5, 80, 9)], FERN),
    ]
    i["heart"] = [([[(50, 92), (6, 46), (6, 26), (24, 8), (40, 10), (50, 22), (60, 10), (76, 8), (94, 26), (94, 46)]], FERN)]
    i["star"] = [([star(50, 53, 50, 0.46)], BRASS)]

    # team
    i["founder"] = [([[(4, 22), (29, 48), (50, 10), (71, 48), (96, 22), (87, 72), (13, 72)], ], BRASS), ([bk.rect(13, 79, 74, 11)], BRASS)]
    i["developer"] = [
        ([stroke([(32, 20), (8, 50), (32, 80)], 13)], FERN),
        ([stroke([(68, 20), (92, 50), (68, 80)], 13)], FERN),
        ([[(53, 10), (64, 10), (47, 90), (36, 90)]], FERN),
    ]
    i["moderator"] = [([[(50, 4), (90, 18), (90, 52), (50, 97), (10, 52), (10, 18)], stroke([(28, 47), (45, 63), (73, 32)], 11)], "#4FB3A5")]
    i["creator"] = [([cham(2, 24, 64, 54, 10)], "#E8806A"), ([[(71, 43), (98, 24), (98, 78), (71, 59)]], "#E8806A")]
    i["tester"] = [
        ([[(32, 4), (68, 4), (68, 14), (61, 14), (61, 38), (92, 88), (86, 96), (14, 96), (8, 88), (39, 38), (39, 14), (32, 14)], [(34, 63), (66, 63), (78, 84), (22, 84)]], "#B39DDB"),
        ([[(38, 70), (62, 70), (67, 78), (33, 78)]], "#B39DDB"),
    ]

    # level roles: the fern grows
    i["spore"] = [([[(50, 26), (74, 50), (50, 74), (26, 50)]], "#C9CFC4"), ([[(20, 14), (30, 24), (20, 34), (10, 24)]], "#8A9089"), ([[(82, 68), (90, 76), (82, 84), (74, 76)]], "#8A9089")]
    leaf = [(54, 58), (62, 30), (94, 14), (88, 44)]
    i["sprout"] = [([[(45, 96), (46, 50), (54, 50), (55, 92)]], "#C5E59A"), ([leaf], "#C5E59A"), (mirror([[(54, 66), (60, 44), (84, 32), (80, 54)]]), "#C5E59A")]
    i["fiddlehead"] = fiddle("#9BDB7D")
    i["frond"] = fern([0, 3, 4, 5, 6, 10], "#63C97C")
    i["fern_level"] = fern(list(range(11)), "#2FB37E")
    gem = [(50, 0), (93, 25), (93, 75), (50, 100), (7, 75), (7, 25)]
    i["ancient"] = [([gem, [(50 + (x - 50) * 0.87, 50 + (y - 50) * 0.87) for x, y in gem]], "#12C2A0")]
    i["ancient"] += [(bk.transform(c, 0.62, 19, 19), "#12C2A0") for c, _ in fern(list(range(11)), "")]
    return i


def place(g: Graphic, parts: list[Part], x: float, y: float, size: float, color: str | None = None) -> None:
    """Draws an icon into a graphic; colour overrides the icon's own colours."""
    for contours, col in parts:
        g.add(bk.transform(contours, size / 100, x, y), color or col)


def graphic(parts: list[Part], size: int = 128, margin: float = 0.02) -> Graphic:
    g = Graphic(size, size)
    m = size * margin
    place(g, parts, m, m, size - 2 * m)
    return g


__all__ = ["BONE", "Part", "icon_set", "place", "graphic", "cham", "disc", "stroke", "star"]
