#!/usr/bin/env python3
"""Draw "The Sunday World" — one newspaper page summing up the world news
of Sunday 6 December 2026 (UTC).

Usage: python3 draw.py [1|2|3]   (variant number, default 1)
Writes variants/v<variant>.png (1024x1024, deterministic).

Every story is real, dated 6 December 2026 and named with its source on
the page (see NOTES.md for the research). The drawing is done with PIL
primitives only: flat vector-style scenes, no external assets, no network.
"""

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (248, 244, 233)
INK = (26, 26, 26)
GRAY = (96, 90, 78)
LINE = (60, 55, 48)

FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")


def font(name, size):
    return ImageFont.truetype(str(FONT_DIR / name), size)


SERIF_B = "DejaVuSerif-Bold.ttf"
SERIF = "DejaVuSerif.ttf"
SANS_B = "DejaVuSans-Bold.ttf"
SANS = "DejaVuSans.ttf"
SANS_I = "DejaVuSans.ttf"  # no italic DejaVu installed; use regular


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns list of lines that fit max_w."""
    words, lines, cur = text.split(), [], ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, lines, x, y, fnt, fill, leading):
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def scene_mine(d, x, y, w, h):
    """Desert mine at dusk: sun, mountains, headframe."""
    d.rectangle([x, y, x + w, y + h], fill=(233, 196, 138))
    d.ellipse([x + w - 52, y + 8, x + w - 16, y + 44], fill=(214, 122, 54))
    d.polygon([(x, y + h), (x + w * 0.35, y + h * 0.25),
               (x + w * 0.7, y + h)], fill=(176, 124, 72))
    d.polygon([(x + w * 0.45, y + h), (x + w * 0.8, y + h * 0.35),
               (x + w, y + h)], fill=(150, 102, 58))
    d.rectangle([x, y + h - 14, x + w, y + h], fill=(122, 84, 48))
    # headframe (A-frame + wheel)
    bx, by = x + 26, y + h - 14
    d.line([bx, by, bx + 16, by - 52], fill=(40, 36, 30), width=4)
    d.line([bx + 32, by, bx + 16, by - 52], fill=(40, 36, 30), width=4)
    d.line([bx + 4, by - 26, bx + 28, by - 26], fill=(40, 36, 30), width=3)
    d.ellipse([bx + 8, by - 62, bx + 24, by - 46], outline=(40, 36, 30), width=3)
    d.line([bx + 16, by - 54, bx + 58, by - 12], fill=(40, 36, 30), width=2)


def scene_jet(d, x, y, w, h):
    """Jet over the sea near the strait."""
    d.rectangle([x, y, x + w, y + h], fill=(168, 200, 224))
    d.ellipse([x + w - 46, y + 6, x + w - 10, y + 42], fill=(244, 238, 214))
    d.rectangle([x, y + h - 26, x + w, y + h], fill=(38, 92, 128))
    d.rectangle([x, y + h - 26, x + w, y + h - 22], fill=(120, 170, 200))
    # jet silhouette
    jx, jy = x + w * 0.45, y + h * 0.42
    d.polygon([(jx - 52, jy), (jx + 34, jy - 8), (jx + 58, jy),
               (jx + 34, jy + 6)], fill=(52, 58, 66))
    d.polygon([(jx - 6, jy - 4), (jx + 8, jy - 26), (jx + 16, jy - 4)],
              fill=(52, 58, 66))
    d.polygon([(jx - 30, jy + 4), (jx - 16, jy + 20), (jx - 6, jy + 4)],
              fill=(52, 58, 66))
    for i, r in enumerate((3, 5, 7)):
        d.ellipse([jx - 66 - i * 14, jy - r, jx - 66 - i * 14 + 2 * r,
                   jy + r], fill=(235, 235, 235))


def scene_skyline(d, x, y, w, h):
    """City skyline at dusk with a smoke column."""
    d.rectangle([x, y, x + w, y + h], fill=(226, 190, 150))
    d.ellipse([x + 12, y + 8, x + 44, y + 40], fill=(240, 214, 160))
    base = y + h
    for bx, bw, bh in ((0, 46, 52), (48, 34, 70), (84, 52, 44),
                       (138, 38, 62), (178, 44, 48), (224, 40, 66),
                       (266, 38, 40)):
        d.rectangle([x + bx, base - bh, x + bx + bw, base], fill=(74, 66, 60))
    d.rectangle([x + 120, y + 6, x + 134, y + 44], fill=(120, 112, 104))
    d.ellipse([x + 114, y + 2, x + 140, y + 18], fill=(120, 112, 104))
    d.ellipse([x + 122, y + 26, x + 132, y + 38], fill=(120, 112, 104))


def scene_dam(d, x, y, w, h):
    """Hydroelectric dam and river."""
    d.rectangle([x, y, x + w, y + h], fill=(178, 205, 226))
    d.rectangle([x, y + h - 30, x + w, y + h], fill=(64, 120, 160))
    d.rectangle([x, y + h - 34, x + w, y + h - 30], fill=(150, 190, 215))
    d.polygon([(x, y + h - 30), (x + w, y + h - 30),
               (x + w, y + h * 0.55), (x, y + h * 0.55)],
              fill=(120, 122, 118))
    for i in range(5):
        ax = x + 18 + i * 56
        d.arc([ax, y + h * 0.55, ax + 44, y + h * 0.55 + 34],
              180, 360, fill=(90, 92, 88), width=3)
    # pylon
    px = x + w - 40
    d.line([px, y + 8, px + 12, y + 44], fill=(60, 60, 60), width=3)
    d.line([px + 24, y + 8, px + 12, y + 44], fill=(60, 60, 60), width=3)
    d.line([px - 2, y + 14, px + 26, y + 14], fill=(60, 60, 60), width=2)


def scene_court(d, x, y, w, h):
    """Courthouse columns."""
    d.rectangle([x, y, x + w, y + h], fill=(210, 208, 196))
    d.polygon([(x + w * 0.5, y + 6), (x + 14, y + 30), (x + w - 14, y + 30)],
              fill=(96, 92, 84))
    d.rectangle([x + 14, y + 30, x + w - 14, y + 38], fill=(96, 92, 84))
    for i in range(4):
        cx = x + 30 + i * 66
        d.rectangle([cx, y + 38, cx + 16, y + h - 12], fill=(150, 146, 134))
        d.rectangle([cx - 4, y + 38, cx + 20, y + 44], fill=(120, 116, 106))
        d.rectangle([cx - 4, y + h - 18, cx + 20, y + h - 12],
                    fill=(120, 116, 106))
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(96, 92, 84))


def scene_ballot(d, x, y, w, h):
    """Ballot box with Gambia's colours."""
    d.rectangle([x, y, x + w, y + h], fill=(214, 228, 214))
    d.rectangle([x, y, x + w, y + h * 0.22], fill=(206, 48, 48))
    d.rectangle([x, y + h * 0.22, x + w, y + h * 0.39], fill=(36, 64, 160))
    d.rectangle([x, y + h * 0.39, x + w, y + h * 0.56], fill=(36, 128, 64))
    bx, by, bw, bh = x + w * 0.32, y + h * 0.52, w * 0.36, h * 0.42
    d.rectangle([bx, by, bx + bw, by + bh], fill=(240, 236, 222),
                outline=(60, 56, 48), width=3)
    d.rectangle([bx + bw * 0.28, by - 8, bx + bw * 0.72, by + 2],
                fill=(60, 56, 48))
    d.rectangle([bx + 8, by + 10, bx + bw - 8, by + 18], fill=(36, 128, 64))
    d.line([bx + bw * 0.2, by + bh * 0.55, bx + bw * 0.45, by + bh * 0.8,
            bx + bw * 0.85, by + bh * 0.3], fill=(160, 30, 30), width=4)


def scene_coin(d, x, y, w, h):
    """Gold coin with a B."""
    d.rectangle([x, y, x + w, y + h], fill=(24, 30, 44))
    cx, cy, r = x + w // 2, y + h // 2, min(w, h) // 2 - 8
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(232, 178, 44),
              outline=(180, 128, 20), width=3)
    d.ellipse([cx - r + 8, cy - r + 8, cx + r - 8, cy + r - 8],
              outline=(180, 128, 20), width=2)
    bf = font(SANS_B, r)
    d.text((cx, cy - r // 2 - 4), "B", font=bf, fill=(120, 72, 8),
           anchor="ma")
    d.line([cx - 8, cy - r + 12, cx - 8, cy + r - 12], fill=(120, 72, 8),
           width=3)
    d.line([cx + 8, cy - r + 12, cx + 8, cy + r - 12], fill=(120, 72, 8),
           width=3)
    for sx, sy in ((x + 14, y + 12), (x + w - 30, y + h - 26),
                   (x + w - 24, y + 16)):
        d.ellipse([sx, sy, sx + 8, sy + 8], fill=(232, 178, 44))

STORIES = {
    "lead": {
        "kicker": "LEAD  ·  PAKISTAN",
        "headline": "Eight hostages killed as army ends siege at Reko Diq mine",
        "body": ("Pakistan's army stormed the Reko Diq copper-gold mine in "
                 "Balochistan to end a hostage siege. Eight hostages died — "
                 "one Australian, two South Africans and five Pakistanis."),
        "source": "Reuters · 6 Dec 2026",
        "scene": scene_mine,
    },
    "f16": {
        "kicker": "MIDDLE EAST",
        "headline": "F-16 down near Hormuz; friendly fire probed",
        "body": ("A US Air Force F-16 went down near the Strait of Hormuz "
                 "on Friday; the pilot ejected and was rescued. The "
                 "Pentagon is investigating whether friendly fire "
                 "brought it down."),
        "source": "Jerusalem Post / CNN · 6 Dec 2026",
        "scene": scene_jet,
    },
    "gaza": {
        "kicker": "GAZA",
        "headline": "Israel says it killed Hamas military chief",
        "body": ("Israel announced it had killed the military chief of "
                 "Hamas in Gaza. Israeli agencies also reported killing "
                 "two Hamas operatives in Khan Yunis and Gaza City."),
        "source": "IDF / Shin Bet · 6 Dec 2026",
        "scene": scene_skyline,
    },
    "ukraine": {
        "kicker": "UKRAINE",
        "headline": "Twelve dead in Russian strikes; Kaniv dam hit",
        "body": ("Russian attacks killed 12 people across Ukraine, with "
                 "the Kaniv hydroelectric station a main target. Drones "
                 "also hit people near a Christmas tree in Zaporizhzhia."),
        "source": "Officials via One Turn · 6 Dec 2026",
        "scene": scene_dam,
    },
    "hasan": {
        "kicker": "UNITED STATES",
        "headline": "Army executes Fort Hood gunman by firing squad",
        "body": ("Nidal Hasan was executed on Saturday, the first US "
                 "military execution since 1961. Two witnesses called "
                 "the event \"surreal\" and nearly silent."),
        "source": "Axios · 6 Dec 2026",
        "scene": scene_court,
    },
    "gambia": {
        "kicker": "THE GAMBIA",
        "headline": "Gambia votes as Barrow seeks a third term",
        "body": ("Voting closed in Gambia's presidential election, with "
                 "President Adama Barrow seeking a third term in office."),
        "source": "News wires · 6 Dec 2026",
        "scene": scene_ballot,
    },
    "bitcoin": {
        "kicker": "MARKETS",
        "headline": "Bitcoin falls below $42,000",
        "body": ("Bitcoin dropped below $42,000 for the first time in "
                 "three years, extending a sharp slide in crypto "
                 "markets."),
        "source": "Market wires · 6 Dec 2026",
        "scene": scene_coin,
    },
}

ALSO = ("Hadjar takes maiden F-1 pole in Abu Dhabi  ·  Chelsea beat "
        "Liverpool 3–0  ·  Australia's under-16 social-media ban hits "
        "1.5m accounts  ·  China tested a satellite missile intercept "
        "(Reuters)")

VARIANTS = {
    1: {"accent": (160, 30, 30), "lead": "split-right",
        "mast": "THE SUNDAY WORLD"},
    2: {"accent": (30, 58, 95), "lead": "split-left",
        "mast": "THE SUNDAY WORLD"},
    3: {"accent": (20, 83, 45), "lead": "band",
        "mast": "THE SUNDAY WORLD"},
}


def card(d, x, y, w, h, story, accent):
    d.rectangle([x, y, x + w, y + h], outline=LINE, width=1)
    ih = 84
    story["scene"](d, x + 1, y + 1, w - 2, ih)
    d.line([x, y + ih + 1, x + w, y + ih + 1], fill=LINE, width=1)
    tx = x + 12
    cy = y + ih + 10
    d.text((tx, cy), story["kicker"], font=font(SANS_B, 13), fill=accent)
    cy += 20
    hl = wrap(d, story["headline"], font(SERIF_B, 20), w - 24)
    cy = draw_lines(d, hl[:2], tx, cy, font(SERIF_B, 20), INK, 24)
    cy += 4
    bl = wrap(d, story["body"], font(SANS, 14), w - 24)
    cy = draw_lines(d, bl[:4], tx, cy, font(SANS, 14), (52, 48, 42), 18)
    d.text((tx, y + h - 18), "Source: " + story["source"],
           font=font(SANS_I, 12), fill=GRAY)


def masthead(d, accent, title):
    d.text((W // 2, 30), title, font=font(SERIF_B, 58), fill=INK,
           anchor="ma")
    d.line([36, 96, W - 36, 96], fill=INK, width=3)
    d.line([36, 100, W - 36, 100], fill=INK, width=1)
    d.text((36, 108), "SUNDAY 6 DECEMBER 2026", font=font(SANS_B, 15),
           fill=accent)
    d.text((W - 36, 108), "ONE DAY · ONE PAGE · ALL THE NEWS",
           font=font(SANS_B, 15), fill=INK, anchor="ra")
    d.line([36, 132, W - 36, 132], fill=INK, width=1)


def lead_split(d, story, accent, art_left):
    """Lead story: text on one side, illustration on the other."""
    y0, y1 = 146, 392
    d.line([36, y0, W - 36, y0], fill=INK, width=1)
    tx = 36 if not art_left else 36 + 372 + 24
    ax = 36 + 596 + 24 if not art_left else 36
    aw = 340
    d.text((tx, y0 + 12), story["kicker"], font=font(SANS_B, 15),
           fill=accent)
    hl = wrap(d, story["headline"], font(SERIF_B, 33), 572)
    hy = draw_lines(d, hl[:3], tx, y0 + 36, font(SERIF_B, 33), INK, 40)
    bl = wrap(d, story["body"], font(SANS, 16), 572)
    by = draw_lines(d, bl[:3], tx, hy + 8, font(SANS, 16), (52, 48, 42), 21)
    d.text((tx, y1 - 24), "Source: " + story["source"],
           font=font(SANS_I, 14), fill=GRAY)
    story["scene"](d, ax, y0 + 12, aw, y1 - y0 - 36)
    d.rectangle([ax, y0 + 14, ax + aw, y1 - 26], outline=LINE, width=1)
    d.line([36, y1, W - 36, y1], fill=INK, width=1)


def lead_band(d, story, accent):
    """Lead story: illustration band on top, headline below."""
    y0, y1 = 146, 392
    d.line([36, y0, W - 36, y0], fill=INK, width=1)
    story["scene"](d, 36, y0 + 10, W - 72, 92)
    d.rectangle([36, y0 + 10, W - 36, y0 + 102], outline=LINE, width=1)
    ty = y0 + 114
    d.text((36, ty), story["kicker"], font=font(SANS_B, 15), fill=accent)
    d.text((W - 36, ty), "Source: " + story["source"],
           font=font(SANS_I, 14), fill=GRAY, anchor="ra")
    hl = wrap(d, story["headline"], font(SERIF_B, 28), W - 72)
    hy = draw_lines(d, hl[:2], 36, ty + 24, font(SERIF_B, 28), INK, 34)
    bl = wrap(d, story["body"], font(SANS, 15), W - 72)
    draw_lines(d, bl[:2], 36, hy + 6, font(SANS, 15), (52, 48, 42), 19)
    d.line([36, y1, W - 36, y1], fill=INK, width=1)


def footer(d, accent):
    y0 = 950
    d.line([36, y0, W - 36, y0], fill=INK, width=2)
    d.text((36, y0 + 8), "ALSO TODAY", font=font(SANS_B, 14), fill=accent)
    lines = wrap(d, ALSO, font(SANS, 14), W - 72)
    draw_lines(d, lines[:2], 36, y0 + 28, font(SANS, 14), (52, 48, 42), 18)


def build(variant):
    cfg = VARIANTS[variant]
    accent = cfg["accent"]
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    masthead(d, accent, cfg["mast"])
    if cfg["lead"] == "split-right":
        lead_split(d, STORIES["lead"], accent, art_left=False)
    elif cfg["lead"] == "split-left":
        lead_split(d, STORIES["lead"], accent, art_left=True)
    else:
        lead_band(d, STORIES["lead"], accent)
    rows = (("f16", "gaza", "ukraine"), ("hasan", "gambia", "bitcoin"))
    ys = (404, 676)
    cw, gap = 304, 8
    for row, y in zip(rows, ys):
        for i, key in enumerate(row):
            x = 36 + i * (cw + gap)
            card(d, x, y, cw, 264, STORIES[key], accent)
    footer(d, accent)
    return img


def main():
    variant = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    out = Path(__file__).resolve().parent / "variants"
    out.mkdir(exist_ok=True)
    img = build(variant)
    path = out / f"v{variant}.png"
    img.save(path, optimize=True)
    print(f"variant {variant}: {path} {img.size} "
          f"{path.stat().st_size} bytes")


if __name__ == "__main__":
    main()
