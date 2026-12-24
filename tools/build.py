"""Builds every Blackfern Studios brand asset into ../assets (SVG + PNG). Run: python tools/build.py"""

from __future__ import annotations

import os

import brandkit as bk
import discord_art
from brandkit import BLACK, BONE, BRASS, FERN, GRAPHITE, MOSS, STONE, Graphic

OUT = os.path.join(bk.ROOT, "assets")


# ---------------------------------------------------------------- building blocks
def wordmark(g: Graphic, x: float, cap: float, top: float, studios_color: str = STONE, mono: str | None = None) -> float:
    """BLACK|FERN over a tracked-out STUDIOS line. cap = cap height of BLACKFERN in px. Returns the width."""
    size = cap / (bk.cap_height("ExtraBold", 1000) / 1000)
    base = top + cap
    trk = 0.015
    w_black = bk.text_width("BLACK", "ExtraBold", size, trk) + trk * size
    g.add(bk.text("BLACK", "ExtraBold", size, x, base, trk), mono or BONE)
    g.add(bk.text("FERN", "ExtraBold", size, x + w_black, base, trk), mono or FERN)
    width = bk.text_width("BLACKFERN", "ExtraBold", size, trk)
    # STUDIOS, justified to the full wordmark width
    s_cap = cap * 0.30
    s_size = s_cap / (bk.cap_height("SemiBold", 1000) / 1000)
    natural = bk.text_width("STUDIOS", "SemiBold", s_size)
    s_trk = (width - natural) / (s_size * 6)
    g.add(bk.text("STUDIOS", "SemiBold", s_size, x, base + cap * 0.30 + s_cap, s_trk), mono or studios_color)
    return width


def wordmark_height(cap: float) -> float:
    return cap * 1.60


def horizontal_logo(g: Graphic, x: float, y: float, height: float, mono: str | None = None) -> float:
    """Mark + rule + wordmark. height = mark height. Returns total width."""
    bk.add_mark(g, x, y, height, mono or FERN)
    mw = bk.mark_width(height)
    cap = height / 1.60 * 0.82
    wh = wordmark_height(cap)
    rule_x = x + mw + height * 0.16
    g.add([bk.rect(rule_x, y + height * 0.08, max(1.0, height * 0.012), height * 0.84)], mono or MOSS)
    wx = rule_x + height * 0.16
    ww = wordmark(g, wx, cap, y + (height - wh) / 2, mono=mono)
    return wx + ww - x


def hatch(g: Graphic, x0: float, y0: float, x1: float, y1: float, step: float, width: float, color: str, op: float):
    """45 degree hatching (bottom-left to top-right) clipped to a box."""
    w, h = x1 - x0, y1 - y0
    cs = []
    k = -h
    while k < w:
        t0, t1 = max(0.0, -k / h), min(1.0, (w - k) / h)
        if t1 > t0:
            a = (x0 + k + t0 * h, y1 - t0 * h)
            b = (x0 + k + t1 * h, y1 - t1 * h)
            cs.append(bk.line(a, b, width))
        k += step
    g.add(cs, color, op)


def chip(g: Graphic, x: float, y: float, label: str, cap: float, color: str) -> float:
    size = cap / (bk.cap_height("SemiBold", 1000) / 1000)
    tw = bk.text_width(label, "SemiBold", size, 0.12)
    pad_x, h = cap * 1.1, cap * 2.6
    w = tw + 2 * pad_x
    t = max(1.5, cap * 0.09)
    g.add([bk.rect(x, y, w, h), bk.rect(x + t, y + t, w - 2 * t, h - 2 * t)], color, 0.9)
    g.add(bk.text(label, "SemiBold", size, x + pad_x, y + h / 2 + cap / 2, 0.12), color)
    return w


def backdrop(g: Graphic, big_mark_x: float, big_mark_h: float, frame: float) -> None:
    """Dark field: faint oversized mark bleeding off the right edge, hatching, HUD corner brackets."""
    bk.add_mark(g, big_mark_x, g.height * 0.5 - big_mark_h * 0.52, big_mark_h, FERN, 0.06)
    hatch(g, g.width * 0.62, 0, g.width, g.height * 0.16, g.height * 0.022, 1.2, STONE, 0.10)
    m = frame
    g.add(bk.corner_brackets(m, m, g.width - 2 * m, g.height - 2 * m, g.height * 0.05, 2.0), STONE, 0.55)


# ---------------------------------------------------------------- deliverables
def build_marks() -> None:
    for name, col in (("mark", FERN), ("mark-bone", BONE), ("mark-black", BLACK)):
        h = 1024
        w = int(bk.mark_width(h * 0.9) / 0.9) + 2
        g = Graphic(w, h)
        bk.add_mark(g, (w - bk.mark_width(h * 0.9)) / 2, h * 0.05, h * 0.9, col)
        bk.export(g, OUT, name)


def build_logos() -> None:
    # horizontal, on dark and transparent
    probe = Graphic(10, 10)
    W = horizontal_logo(probe, 0, 0, 300)
    for name, bg, mono in (
        ("logo-horizontal-dark", BLACK, None),
        ("logo-horizontal", None, None),
        ("logo-horizontal-mono-bone", None, BONE),
        ("logo-horizontal-mono-black", None, BLACK),
    ):
        g = Graphic(int(W + 160), 460, bg)
        horizontal_logo(g, 80, 80, 300, mono)
        bk.export(g, OUT, name)
    # stacked
    g = Graphic(900, 900, BLACK)
    mh = 430
    bk.add_mark(g, (900 - bk.mark_width(mh)) / 2, 110, mh, FERN)
    cap = 120
    ww = bk.text_width("BLACKFERN", "ExtraBold", cap / (bk.cap_height("ExtraBold", 1000) / 1000), 0.015)
    wordmark(g, (900 - ww) / 2, cap, 110 + mh + 60)
    bk.export(g, OUT, "logo-stacked-dark")


def build_avatar() -> None:
    S = 1024
    g = Graphic(S, S, BLACK, glow=(S / 2, S * 0.52, S * 0.48, MOSS, 0.55))
    mh = S * 0.62
    bk.add_mark(g, (S - bk.mark_width(mh)) / 2, (S - mh) / 2, mh, FERN)
    bk.export(g, OUT, "avatar")


def build_banner() -> None:
    W, H = 1500, 500
    g = Graphic(W, H, BLACK, glow=(330, 250, 420, MOSS, 0.35))
    backdrop(g, W * 0.70, H * 1.55, 28)
    lw = horizontal_logo(g, 110, 150, 200)
    # tagline under the logo
    cap = 17
    size = cap / (bk.cap_height("SemiBold", 1000) / 1000)
    g.add(bk.text("HIGH-FIDELITY GAMES FOR ROBLOX", "SemiBold", size, 110, 405, 0.22), BONE, 0.9)
    g.add([bk.rect(110, 378, 46, 3)], BRASS)
    small = 12 / (bk.cap_height("SemiBold", 1000) / 1000)
    g.add(bk.text("PBR ASSETS  /  FIRST-PERSON WEAPONS  /  LUAU", "SemiBold", small, 110, 436, 0.22), STONE)
    bk.export(g, OUT, "banner")


def social(name: str, title: str, subtitle: str, chips: list[str]) -> None:
    W, H = 1280, 640
    g = Graphic(W, H, BLACK, glow=(260, 320, 520, MOSS, 0.30))
    backdrop(g, W * 0.66, H * 1.45, 26)
    horizontal_logo(g, 84, 76, 92)
    # title block
    tcap = 92
    tsize = tcap / (bk.cap_height("ExtraBold", 1000) / 1000)
    g.add([bk.rect(84, 268, 56, 4)], BRASS)
    g.add(bk.text(title, "ExtraBold", tsize, 80, 300 + tcap, 0.01), BONE)
    scap = 26
    ssize = scap / (bk.cap_height("Medium", 1000) / 1000)
    g.add(bk.text(subtitle, "Medium", ssize, 84, 300 + tcap + 58, 0.02), STONE)
    x = 84
    for c in chips:
        x += chip(g, x, 530, c, 13, FERN) + 14
    bk.export(g, OUT, name, svg=False)


def build_social() -> None:
    social("social-org", "BLACKFERN STUDIOS", "High-fidelity games for Roblox", ["ROBLOX", "LUAU", "BLENDER", "PBR"])
    social("social-retake", "RETAKE", "Tactical first-person shooter for Roblox", ["ROBLOX", "LUAU", "ROJO", "PBR"])
    social(
        "social-spielwiese",
        "SPIELWIESE",
        "Sandbox place for assets and first-person mechanics",
        ["LUAU", "ROJO", "ROBLOX STUDIO"],
    )
    social(
        "social-roblox-assets",
        "ASSET LIBRARY",
        "Blender sources, FBX exports and baked PBR textures",
        ["BLENDER", "PBR", "GIT LFS"],
    )


if __name__ == "__main__":
    build_marks()
    build_logos()
    build_avatar()
    build_banner()
    build_social()
    discord_art.build()
    print("built:", sorted(os.listdir(OUT)))
