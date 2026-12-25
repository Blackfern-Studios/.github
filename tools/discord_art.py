"""Discord graphics: message banners, game cards, server art, emojis, role icons and stickers.

Called by build.py. Source pictures live in ../art, results go to ../assets/discord.
"""

from __future__ import annotations

import math
import os

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps

import brandkit as bk
import icons
from brandkit import BLACK, BONE, BRASS, FERN, GRAPHITE, MOSS, STONE, Graphic

ART = os.path.join(bk.ROOT, "art")
OUT = os.path.join(bk.ROOT, "assets", "discord")
ICONS = icons.icon_set()


# ---------------------------------------------------------------- raster helpers
def cover(name: str, w: int, h: int, cx: float = 0.5, cy: float = 0.5, zoom: float = 1.0) -> Image.Image:
    """Source picture cropped to w x h around the point (cx, cy), given as fractions."""
    im = Image.open(os.path.join(ART, name + ".jpg")).convert("RGB")
    s = max(w / im.width, h / im.height) * zoom
    im = im.resize((max(w, round(im.width * s)), max(h, round(im.height * s))), Image.LANCZOS)
    x = min(max(round(im.width * cx - w / 2), 0), im.width - w)
    y = min(max(round(im.height * cy - h / 2), 0), im.height - h)
    return im.crop((x, y, x + w, y + h))


def _lut(stops: list[tuple[int, str]]) -> list[list[int]]:
    cols = [(p, bk._hex(c)) for p, c in stops]
    out: list[list[int]] = [[], [], []]
    for v in range(256):
        lo = max((c for c in cols if c[0] <= v), key=lambda c: c[0])
        hi = min((c for c in cols if c[0] >= v), key=lambda c: c[0])
        t = 0.0 if hi[0] == lo[0] else (v - lo[0]) / (hi[0] - lo[0])
        for ch in range(3):
            out[ch].append(round(lo[1][ch] + (hi[1][ch] - lo[1][ch]) * t))
    return out


MOSS_TONE = [(0, "#090C0A"), (70, "#18251C"), (150, MOSS), (215, "#5B7F50"), (255, "#A5C095")]


def duotone(im: Image.Image, stops: list[tuple[int, str]] | None = None) -> Image.Image:
    """Any picture in brand colours, so pastel and realistic games sit side by side."""
    grey = ImageOps.autocontrast(im.convert("L"), cutoff=1)
    return Image.merge("RGB", [grey.point(lut) for lut in _lut(stops or MOSS_TONE)])


def poly_mask(w: int, h: int, pts: list[bk.Pt], ss: int = 4) -> Image.Image:
    m = Image.new("L", (w * ss, h * ss), 0)
    ImageDraw.Draw(m).polygon([(x * ss, y * ss) for x, y in pts], fill=255)
    return m.resize((w, h), Image.LANCZOS)


def ramp(w: int, h: int, x0: float, x1: float, a0: float, a1: float) -> Image.Image:
    """Horizontal gradient mask: a0 left of x0, a1 right of x1 (0..1)."""
    row = Image.new("L", (w, 1))
    row.putdata([round(255 * (a0 + (a1 - a0) * min(max((x - x0) / (x1 - x0), 0), 1))) for x in range(w)])
    return row.resize((w, h))


def vramp(w: int, h: int, y0: float, y1: float, a0: float, a1: float) -> Image.Image:
    col = Image.new("L", (1, h))
    col.putdata([round(255 * (a0 + (a1 - a0) * min(max((y - y0) / (y1 - y0), 0), 1))) for y in range(h)])
    return col.resize((w, h))


def stamp(base: Image.Image, g: Graphic, ss: int = 3) -> None:
    over = bk.rasterize(g, ss)
    base.paste(over, (0, 0), over)


def logo(name: str, width: int) -> Image.Image:
    im = Image.open(os.path.join(ART, f"logo-{name}.png")).convert("RGBA")
    return im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)


def paste_logo(base: Image.Image, im: Image.Image, x: int, y: int, shadow: float = 0.55, blur: int = 14) -> None:
    if shadow:
        pad = blur * 3
        sh = Image.new("L", (im.width + 2 * pad, im.height + 2 * pad), 0)
        sh.paste(im.getchannel("A"), (pad, pad))
        sh = sh.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: round(v * shadow))
        base.paste(Image.new("RGB", sh.size, (4, 6, 5)), (x - pad, y - pad + blur // 2), sh)
    base.paste(im, (x, y), im)


def save(im: Image.Image, folder: str, name: str) -> None:
    d = os.path.join(OUT, folder)
    os.makedirs(d, exist_ok=True)
    if im.mode == "RGB":
        im.save(os.path.join(d, name + ".jpg"), quality=92, subsampling=0, optimize=True, progressive=True)
    else:
        im.save(os.path.join(d, name + ".png"), optimize=True)


def em(cap: float, weight: str) -> float:
    return cap / (bk.cap_height(weight, 1000) / 1000)


def field(w: int, h: int, glow: tuple[float, float, float, str, float] | None) -> Image.Image:
    return bk.rasterize(Graphic(w, h, BLACK, glow=glow), 1).convert("RGB")


# ---------------------------------------------------------------- banners
W, H = 1600, 400


def header(name: str, title: str, label: str, icon: str, art: str, cx: float = 0.5, cy: float = 0.5, zoom: float = 1.0,
           stops: list[tuple[int, str]] | None = None, accent: str = FERN) -> None:
    """Section header: icon tile, title and label on black, a moss-toned picture behind a slanted edge."""
    base = field(W, H, (250, 200, 460, MOSS, 0.34))
    slant, x_top = 96, 1010
    x_bot = x_top - slant
    pic = duotone(cover(art, W - x_bot, H, cx, cy, zoom), stops)
    pic = Image.composite(Image.new("RGB", pic.size, bk._hex(BLACK)), pic, ramp(*pic.size, 0, 260, 0.45, 0.0))
    mask = poly_mask(W - x_bot, H, [(slant, 0), (W - x_bot, 0), (W - x_bot, H), (0, H)])
    base.paste(pic, (x_bot, 0), mask)

    g = Graphic(W, H)
    # the edge: one bright blade and two fading ones, all on the same angle
    for off, wid, col, op in ((0, 7, accent, 1.0), (-26, 9, MOSS, 0.9), (-54, 5, MOSS, 0.55)):
        g.add([[(x_top + off, 0), (x_top + off + wid, 0), (x_bot + off + wid, H), (x_bot + off, H)]], col, op)
    # icon tile
    tx, ty, ts = 84, 116, 168
    g.add([icons.cham(tx, ty, ts, ts, 24)], GRAPHITE)
    ring = icons.cham(tx, ty, ts, ts, 24), icons.cham(tx + 4, ty + 4, ts - 8, ts - 8, 22.5)
    g.add(list(ring), MOSS)
    icons.place(g, ICONS[icon], tx + 31, ty + 31, ts - 62)
    # title: shrink long ones so they stay clear of the edge
    x, room = tx + ts + 52, x_bot - 90 - (tx + ts + 52)
    cap = 104.0
    width = bk.text_width(title, "ExtraBold", em(cap, "ExtraBold"), 0.012)
    cap *= min(1.0, room / width)
    size = em(cap, "ExtraBold")
    lcap = 25.0
    lsize = em(lcap, "SemiBold")
    lw = bk.text_width(label, "SemiBold", lsize, 0.16)
    lcap *= min(1.0, room / lw)
    lsize = em(lcap, "SemiBold")
    block = cap + 34 + lcap
    top = 200 - block / 2
    g.add(bk.text(title, "ExtraBold", size, x - size * 0.03, top + cap, 0.012), BONE)
    g.add(bk.text(label, "SemiBold", lsize, x, top + cap + 34 + lcap, 0.16), accent)
    stamp(base, g)
    save(base, "banners", name)


# our games as (picture, centre x, centre y, zoom)
PANELS = [("sakura-hero", 0.755, 0.42, 1.0), ("gold-pool", 0.715, 0.5, 1.0), ("hamster-hero", 0.728, 0.5, 1.0),
          ("retake-harbour", 0.47, 0.5, 1.0)]


def panels(base: Image.Image, x0: float, pw: float, slant: float, gap: float, last_extra: float = 0.0,
           tone: list[tuple[int, str]] | None = None) -> None:
    """Our games side by side in slanted full-height panels; the last one may run on to the right edge."""
    h = base.height
    for n, (art, cx, cy, zoom) in enumerate(PANELS):
        xt = x0 + slant + n * (pw + gap)
        xb, wide = xt - slant, pw + (last_extra if n == len(PANELS) - 1 else 0)
        left, right = int(xb), int(xt + wide) + 1
        pic = cover(art, right - left, h, cx, cy, zoom)
        if tone:
            pic = duotone(pic, tone)
        mask = poly_mask(right - left, h, [(xt - left, 0), (xt + wide - left, 0), (xb + wide - left, h), (xb - left, h)])
        base.paste(pic, (left, 0), mask)


def hero() -> None:
    """Top of the start channel: the studio on the left, our games on the right."""
    w, h = 1600, 640
    base = field(w, h, (330, 330, 560, MOSS, 0.42))
    slant, pw, gap, x0 = 120, 228, 12, 610
    panels(base, x0, pw, slant, gap, 160)
    shade = Image.new("RGB", (w, h), bk._hex(BLACK))
    base = Image.composite(shade, base, ImageChops.multiply(vramp(w, h, h * 0.62, h, 0.0, 0.8), ramp(w, h, x0 - 20, x0 + 40, 0, 1)))
    g = Graphic(w, h)
    for off, wid, col, op in ((-26, 8, FERN, 1.0), (-52, 9, MOSS, 0.9), (-80, 5, MOSS, 0.55)):
        g.add([[(x0 + slant + off, 0), (x0 + slant + off + wid, 0), (x0 + off + wid, h), (x0 + off, h)]], col, op)
    # logo block
    mh = 224
    bk.add_mark(g, 72, 139, mh, FERN)
    x = 72 + bk.mark_width(mh) + 42
    cap = 72
    size = em(cap, "ExtraBold")
    g.add(bk.text("BLACK", "ExtraBold", size, x, 148 + cap, 0.012), BONE)
    g.add(bk.text("FERN", "ExtraBold", size, x, 148 + 2 * cap + 17, 0.012), FERN)
    width, s = bk.text_width("BLACK", "ExtraBold", size, 0.012), em(27, "SemiBold")
    track = (width - bk.text_width("STUDIOS", "SemiBold", s)) / (s * 6)
    g.add(bk.text("STUDIOS", "SemiBold", s, x + 2, 148 + 2 * cap + 17 + 49, track), STONE)
    g.add([bk.rect(72, 436, 56, 6)], BRASS)
    g.add(bk.text("GAMES FOR ROBLOX", "SemiBold", em(27, "SemiBold"), 72, 502, 0.16), BONE)
    stamp(base, g)
    for n, (key, lw) in enumerate((("sakura-pond", 182), ("dive-into-gold", 186), ("hamster-power", 190), ("retake", 196))):
        im = logo(key, lw)
        cx = x0 + slant * 0.19 + n * (pw + gap) + pw / 2 + (6 if key == "retake" else 0)
        paste_logo(base, im, round(cx - lw / 2), round(h - 34 - im.height / 2 - 66))
    save(base, "banners", "start")


GAMES = {
    "sakura-pond": dict(art="sakura-hero", focus=(0.60, 0.38, 1.0), logo=(76, 470), shade=("#6B3B7A", 0.55), tone="#FF8FB1"),
    "dive-into-gold": dict(art="gold-pool", focus=(0.5, 0.5, 1.0), logo=(76, 500), shade=("#0B4FA3", 0.55), tone="#FFC83D"),
    "hamster-power": dict(art="hamster-hero", focus=(0.5, 0.56, 1.0), logo=(76, 430), shade=("#3A1C96", 0.6), tone="#9B5CFF"),
    "retake": dict(art="retake-harbour", focus=(0.5, 0.52, 1.0), logo=(84, 560), shade=("#07090B", 0.86), tone="#D9534F"),
}


def game_card(key: str) -> None:
    """Wide key art with the game's own logo."""
    w, h = 1600, 560
    c = GAMES[key]
    base = cover(c["art"], w, h, *c["focus"])
    tint = Image.new("RGB", (w, h), bk._hex(c["shade"][0]))
    base = Image.composite(tint, base, ramp(w, h, 260, 1010, c["shade"][1], 0.0))
    x, lw = c["logo"]
    im = logo(key, lw)
    paste_logo(base, im, x, round((h - im.height) / 2), 0.4)
    save(base, "banners", f"game-{key}")


def update_header(key: str, word: str) -> None:
    """Header for a game's news posts: key art and logo, then a slanted black field with the kind of post."""
    c = GAMES[key]
    base = field(W, H, (1330, 200, 420, MOSS, 0.34))
    slant, x_top = 96, 1130
    x_bot = x_top - slant
    art = cover(c["art"], x_top + 8, H, c["focus"][0], c["focus"][1], c["focus"][2])
    tint = Image.new("RGB", art.size, bk._hex(c["shade"][0]))
    art = Image.composite(tint, art, ramp(*art.size, 180, 800, c["shade"][1], 0.0))
    base.paste(art, (0, 0), poly_mask(*art.size, [(0, 0), (x_top, 0), (x_bot, H), (0, H)]))
    g = Graphic(W, H)
    for off, wid, col, op in ((0, 8, c["tone"], 1.0), (22, 9, MOSS, 0.9), (50, 5, MOSS, 0.55)):
        g.add([[(x_top + off, 0), (x_top + off + wid, 0), (x_bot + off + wid, H), (x_bot + off, H)]], col, op)
    cap = 74.0
    left, right = x_top + 60, W - 70
    size = em(cap, "ExtraBold")
    width = bk.text_width(word, "ExtraBold", size, 0.012)
    cap *= min(1.0, (right - left) / width)
    size = em(cap, "ExtraBold")
    width = bk.text_width(word, "ExtraBold", size, 0.012)
    mid = (left + right) / 2 - 18
    mh = 122
    bk.add_mark(g, mid - bk.mark_width(mh) / 2, 78, mh, FERN)
    g.add(bk.text(word, "ExtraBold", size, mid - width / 2, 240 + cap, 0.012), BONE)
    stamp(base, g)
    lw = round(c["logo"][1] * 0.86)
    im = logo(key, lw)
    paste_logo(base, im, 70, round((H - im.height) / 2), 0.4)
    save(base, "banners", f"update-{key}")


def build_banners() -> None:
    hero()
    for key in GAMES:
        game_card(key)
    update_header("sakura-pond", "UPDATE")
    update_header("dive-into-gold", "UPDATE")
    update_header("hamster-power", "UPDATE")
    update_header("retake", "DEVLOG")
    header("rules", "RULES", "SHORT AND SIMPLE", "rules", "retake-cloister", 0.72, 0.42)
    header("games", "OUR GAMES", "PLAY THEM ON ROBLOX", "games", "gold-animals", 0.45, 0.52)
    header("roles", "ROLES", "PICK WHAT YOU CARE ABOUT", "roles", "sakura-friends", 0.52, 0.55)
    header("support", "SUPPORT", "PRIVATE HELP FROM THE TEAM", "support", "retake-lab", 0.62, 0.5)
    header("news", "NEWS", "FROM THE STUDIO", "news", "retake-harbour", 0.55, 0.45)
    header("giveaway", "GIVEAWAY", "PRESS THE BUTTON TO ENTER", "code", "gold-coins", 0.55, 0.5)
    header("rooms", "YOUR ROOM", "JOIN, TALK, MAKE IT YOURS", "voice", "sakura-friends", 0.3, 0.45, 1.15)
    header("welcome", "WELCOME", "GOOD TO HAVE YOU HERE", "fern", "sakura-hero", 0.62, 0.45)
    header("boost", "THANK YOU", "FOR BOOSTING THE SERVER", "heart", "gold-space", 0.72, 0.5)
    header("team", "TEAM GUIDE", "HOW THIS SERVER WORKS", "developer", "retake-lab", 0.62, 0.5)
    header("ticket", "YOUR TICKET", "WE ANSWER AS SOON AS WE CAN", "ticket", "retake-alley", 0.5, 0.42)


# ---------------------------------------------------------------- server art (needs boosts) and the bot profile
def server_art() -> None:
    """Server banner (Level 2) and invite background (Level 1): our games edge to edge."""
    w, h = 1920, 1080
    slant, gap = 200, 16
    pw = (w + slant - (len(PANELS) - 1) * gap) / len(PANELS)
    shade = Image.new("RGB", (w, h), bk._hex(BLACK))

    def games(tone: list[tuple[int, str]] | None = None) -> Image.Image:
        base = Image.new("RGB", (w, h), bk._hex(BLACK))
        panels(base, -slant, pw, slant, gap, slant + 4, tone)
        return base

    # the client writes the server name over the top left corner: keep that part dark
    banner = Image.composite(shade, games(), vramp(w, h, 0, h * 0.42, 0.82, 0.0))
    save(banner, "server", "server-banner")

    splash = Image.composite(shade, games(), vramp(w, h, h * 0.55, h, 0.0, 0.88))
    g = Graphic(w, h)
    bk.add_mark(g, w / 2 - bk.mark_width(96) / 2, h - 152, 96, FERN)
    stamp(splash, g, 2)
    save(splash, "server", "invite-background")


def bot_art() -> None:
    """Profile of the bot in this server: the mark on moss, inside an orbit."""
    s = 1024
    g = Graphic(s, s, MOSS, glow=(s / 2, s * 0.46, s * 0.62, FERN, 0.42))
    r = s * 0.42
    g.add([icons.arc(s / 2, s / 2, r, -40, 288, 18, 160)], BONE, 0.6)
    a = math.radians(-56)
    g.add([icons.disc(s / 2 + r * math.cos(a), s / 2 + r * math.sin(a), 38)], BRASS)
    mh = s * 0.60
    bk.add_mark(g, (s - bk.mark_width(mh)) / 2, (s - mh) / 2, mh, BONE)
    im = bk.rasterize(g, 2).convert("RGB")
    save(im, "server", "bot-avatar")

    w, h = 1360, 480
    base = field(w, h, (300, 240, 460, MOSS, 0.5))
    slant, x0 = 100, 600
    pw, gap = 176, 10
    panels(base, x0, pw, slant, gap, 160)
    g = Graphic(w, h)
    for off, wid, col, op in ((-22, 7, FERN, 1.0), (-46, 8, MOSS, 0.9), (-70, 5, MOSS, 0.55)):
        g.add([[(x0 + slant + off, 0), (x0 + slant + off + wid, 0), (x0 + off + wid, h), (x0 + off, h)]], col, op)
    stamp(base, g)
    save(base, "server", "bot-banner")


# ---------------------------------------------------------------- emojis, role icons, stickers
UI = ("fern rules news games roles support ticket link play yes no up down bug idea code lock voice people clock bell globe "
      "heart star founder developer moderator creator tester").split()
LEVELS = {"spore": "spore", "sprout": "sprout", "fiddlehead": "fiddlehead", "frond": "frond", "fern": "fern_level", "ancient": "ancient"}
PICKS = ("petal koi swan lantern coin gem kingduck flamingo capybara gecko "
         "hamster goldhamster unihamster wheel bolt bulb").split()
STICKERS = {"gecko": "gecko", "capybara": "capybara", "king-duck": "kingduck", "ghost": "ghost", "panda": "panda",
            "hamster": "hardhat", "golden-hamster": "goldhamster", "unicorn-hamster": "unihamster"}


def app_icon(key: str, size: int = 128) -> Image.Image:
    """A game as a small rounded tile."""
    big = size * 4
    if key == "retake":
        # the worn letters of the logo turn to mush at this size: the same two colours, set clean and slanted
        g = Graphic(100, 100, "#141012")
        pt, lean = em(50, "ExtraBold"), 0.16
        r, t = bk.text_width("R", "ExtraBold", pt), bk.text_width("T", "ExtraBold", pt)
        x = 50 - (r + t) / 2 - 1
        for ch, px, col in (("R", x, BONE), ("T", x + r, "#D22B30")):
            g.add([[(qx + (50 - qy) * lean, qy) for qx, qy in c] for c in bk.text(ch, "ExtraBold", pt, px, 70)], col)
        g.add([[(17, 80), (80, 80), (79, 87), (16, 87)]], "#D22B30")
        im = bk.rasterize(g, 8 * big // 100).resize((big, big), Image.LANCZOS).convert("RGB")
    else:
        im = Image.open(os.path.join(ART, f"icon-{key}.jpg")).convert("RGB")
        box = {"sakura-pond": (150, 60, 500, 410), "dive-into-gold": (110, 20, 420, 330), "hamster-power": (30, 60, 440, 470)}[key]
        im = im.crop(box).resize((big, big), Image.LANCZOS)
    mask = Image.new("L", (big, big), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, big - 1, big - 1), radius=big * 0.23, fill=255)
    im = im.convert("RGBA")
    im.putalpha(mask)
    return im.resize((size, size), Image.LANCZOS)


def fitted(name: str, size: int, margin: int = 2) -> Image.Image:
    im = Image.open(os.path.join(ART, "icons", name + ".png")).convert("RGBA")
    k = (size - 2 * margin) / max(im.size)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(im, ((size - im.width) // 2, (size - im.height) // 2))
    return out


def sticker(name: str) -> Image.Image:
    """Die-cut look: the picture with a thick bone-white border."""
    s = 320
    big = Image.new("RGBA", (s * 2, s * 2), (0, 0, 0, 0))
    im = Image.open(os.path.join(ART, "icons", name + ".png")).convert("RGBA")
    k = (s * 2 - 72) / max(im.size)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    pos = (s - im.width // 2, s - im.height // 2)
    big.paste(im, pos)
    a = big.getchannel("A").point(lambda v: 255 if v > 40 else 0)
    edge = a.filter(ImageFilter.GaussianBlur(9)).point(lambda v: 255 if v > 14 else 0).filter(ImageFilter.GaussianBlur(1.6))
    out = Image.new("RGBA", big.size, (255, 255, 255, 0))
    out.putalpha(edge)
    out.alpha_composite(big)
    return out.resize((s, s), Image.LANCZOS)


def build_small() -> None:
    for name in UI:
        save(bk.rasterize(icons.graphic(ICONS[name])), "emojis", "bf_" + name)
    for name, icon in LEVELS.items():
        save(bk.rasterize(icons.graphic(ICONS[icon])), "emojis", "lvl_" + name)
    for key in GAMES:
        save(app_icon(key), "emojis", key.replace("-", "_"))
    for name in PICKS:
        save(fitted(name, 128), "emojis", name)
    for name in ("founder", "developer", "moderator", "creator", "tester"):
        save(bk.rasterize(icons.graphic(ICONS[name], 128, 0.06)), "roles", name)
    for name, icon in LEVELS.items():
        save(bk.rasterize(icons.graphic(ICONS[icon], 128, 0.04)), "roles", "level-" + name)
    for key in GAMES:
        save(app_icon(key), "roles", key)
    for name, src in STICKERS.items():
        save(sticker(src), "stickers", name)


def build() -> None:
    build_banners()
    server_art()
    bot_art()
    build_small()


if __name__ == "__main__":
    build()
