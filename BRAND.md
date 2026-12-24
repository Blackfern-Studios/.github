# Blackfern Studios: Brand Guide

## Idea
A fern frond whose tip is still unrolling: something that grows, built from hard, angular blades.
Black stands for the dark, grounded, realistic look of our games. Fern green is the one strong accent.

## Logo
| File | Use |
|---|---|
| `assets/mark.svg` / `.png` | The mark on its own: avatars, favicons, app icons, watermarks |
| `assets/logo-horizontal.svg` | Main logo (mark + wordmark) on dark backgrounds |
| `assets/logo-horizontal-dark.png` | Same, with the black background baked in |
| `assets/logo-stacked-dark.svg` | Square formats (splash screens, thumbnails) |
| `assets/logo-horizontal-mono-bone.svg` / `-mono-black.svg` | One-colour uses (overlays, print, light backgrounds) |
| `assets/mark-bone.svg` / `mark-black.svg` | One-colour mark |
| `assets/avatar.png` | GitHub / Discord / Roblox group avatar (1024 x 1024) |
| `assets/banner.png` | Profile and README header (1500 x 500) |
| `assets/social-*.png` | GitHub social previews (1280 x 640) |
| `assets/discord/banners/*.jpg` | Discord message headers, game cards and update headers |
| `assets/discord/emojis/`, `roles/`, `stickers/` | Discord emojis (128 px), role icons, stickers |
| `assets/discord/server/*.jpg` | Server banner, invite background, bot avatar and bot banner |

**Rules**
- Clear space around the logo: at least the width of one fern blade (≈ 15 % of the mark height).
- Minimum size: mark 16 px high; horizontal logo 120 px wide.
- Do not stretch, rotate, outline, add shadows or recolour the mark outside the palette.
- On light backgrounds use the black one-colour versions. Never put the green mark on a busy photo without a dark panel.

## Colours
| Name | Hex | Use |
|---|---|---|
| Blackfern Black | `#0C0F0D` | Backgrounds |
| Graphite | `#171C19` | Panels, cards |
| Moss | `#2F4A36` | Secondary surfaces, rules, glows |
| Fern | `#7DA36B` | Primary accent: the mark, "FERN", highlights |
| Bone | `#E9E5D8` | Primary text on dark |
| Stone | `#8A9089` | Secondary text |
| Brass | `#C8A24A` | Tiny highlights only (underline accents, a single icon). Never large areas |

## Typography
**Barlow Condensed** (SIL Open Font License, files and licence in `fonts/`).
- Headlines and wordmark: ExtraBold, uppercase, tracking ≈ +1.5 %.
- Labels and taglines: SemiBold, uppercase, wide tracking (+20 % or more).
- Body text: Medium or the regular Barlow family.

## Icons and pictures
- **Icons** (`tools/icons.py`) speak the language of the mark: flat blades, cut corners, holes instead of outlines.
  Fern is the default colour, Brass marks one detail at most.
- **Pictures of our games** keep their own colours only where the post is about that game. In studio headers they are
  toned in Moss, so a pink pond and a grey harbour can sit next to each other.
- **The slanted edge** (one Fern blade, two Moss ones) separates picture and text. Always the same angle.

## Voice
Short, factual, confident. We show work instead of hype. English for public material; German is fine internally.
No brand names of real weapon manufacturers anywhere: models get neutral names (e.g. "SMG9", "M4-style carbine").

## Rebuilding the assets
All graphics are generated from code, so they stay consistent:
```bash
pip install fonttools pillow
python tools/build.py      # writes assets/*.svg and assets/*.png
```
Discord graphics alone: `python tools/discord_art.py`. Their source pictures are in `art/`.

The geometry of the mark is in `tools/brandkit.py` (`fern_mark`). Change it there, never by editing the exported files.
