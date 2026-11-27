"""Sum up 27 November's world news in one image — make.fun bounty ($100).
Entry for @ardanfthllh. Run: python3 main.py

Draws a deterministic 1024x1024 newspaper-style front page with PIL:
six verified stories from Friday 27 November 2026, across regions and
fields, plus a ticker with two more headlines. No network, no randomness,
no timestamps — two runs write identical bytes to /output/entry.png
(or ./entry.png when /output does not exist).
"""

import math
import os

# Gate: PNG ≤1 MiB, ≤1024x1024, deterministic — two runs write identical bytes.
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 243, 232)
NAVY = (20, 33, 61)
GOLD = (232, 163, 23)
INK = (24, 24, 24)
GREY = (90, 90, 90)
CARD = (255, 255, 255)
BORDER = (216, 210, 192)

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Wrap text to lines that fit max_w pixels."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_icon(draw, kind, cx, cy, r, color):
    """Draw a simple pictogram for a story inside a circle."""
    if kind == "burst":  # drone strike / explosion
        pts = []
        for i in range(16):
            ang = math.pi * i / 8
            rad = r if i % 2 == 0 else r * 0.45
            pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
        draw.polygon(pts, fill=color)
    elif kind == "globe":  # diplomacy
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=color, width=4)
        draw.ellipse([cx - r * 0.45, cy - r, cx + r * 0.45, cy + r],
                     outline=color, width=3)
        draw.line([cx - r, cy, cx + r, cy], fill=color, width=3)
    elif kind == "bank":  # central bank
        draw.polygon([(cx - r, cy - r * 0.4), (cx + r, cy - r * 0.4),
                      (cx, cy - r)], fill=color)
        for dx in (-r * 0.62, 0, r * 0.62):
            draw.line([cx + dx, cy - r * 0.3, cx + dx, cy + r * 0.75],
                      fill=color, width=5)
        draw.line([cx - r, cy + r * 0.85, cx + r, cy + r * 0.85],
                  fill=color, width=5)
    elif kind == "virus":  # outbreak
        for i in range(8):
            ang = math.pi * i / 4
            x1 = cx + r * 0.45 * math.cos(ang)
            y1 = cy + r * 0.45 * math.sin(ang)
            x2 = cx + r * math.cos(ang)
            y2 = cy + r * math.sin(ang)
            draw.line([x1, y1, x2, y2], fill=color, width=4)
        draw.ellipse([cx - r * 0.42, cy - r * 0.42, cx + r * 0.42, cy + r * 0.42],
                     fill=color)
    elif kind == "waves":  # flood
        for k, y0 in enumerate((-r * 0.35, r * 0.25)):
            pts = []
            for x in range(-r, r + 1, 4):
                y = y0 + 7 * math.sin(x / 9.0 + k)
                pts.append((cx + x, cy + y))
            draw.line(pts, fill=color, width=5, joint="curve")
    elif kind == "snow":  # blizzard
        for i in range(3):
            ang = math.pi * i / 3
            x1 = cx - r * math.cos(ang)
            y1 = cy - r * math.sin(ang)
            x2 = cx + r * math.cos(ang)
            y2 = cy + r * math.sin(ang)
            draw.line([x1, y1, x2, y2], fill=color, width=4)
        draw.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=color)


# Six verified stories from Friday 27 November 2026.
# Sources: 10things.news daily briefing, multimedianews.org day-in-pictures,
# and same-day wire round-ups (Kuwait drone strike, Trump/Putin, ECB, Ebola,
# Indonesia mine flood, US Thanksgiving blizzard).
STORIES = [
    {
        "kicker": "MIDDLE EAST  •  KUWAIT",
        "headline": "Drone strike kills two Italians in Kuwait",
        "summary": "Two Italians died in a drone strike; Iran was "
                   "blamed, denies it.",
        "color": (180, 35, 24),
        "icon": "burst",
    },
    {
        "kicker": "DIPLOMACY  •  UKRAINE",
        "headline": "Trump presses Putin to end the war",
        "summary": "US also approved a fresh $621.9m military aid "
                   "package for Ukraine.",
        "color": (23, 92, 211),
        "icon": "globe",
    },
    {
        "kicker": "EUROPE  •  ECONOMY",
        "headline": "De Cos chosen as next ECB president",
        "summary": "Pablo Hernández de Cos succeeds Christine Lagarde "
                   "at the ECB.",
        "color": (6, 118, 71),
        "icon": "bank",
    },
    {
        "kicker": "AFRICA  •  HEALTH",
        "headline": "Congo Ebola cases pass 12,000",
        "summary": "Fighting disrupts aid as the outbreak grows, "
                   "officials warn.",
        "color": (181, 71, 8),
        "icon": "virus",
    },
    {
        "kicker": "ASIA  •  INDONESIA",
        "headline": "Gold mine flood kills at least 13",
        "summary": "Rescuers race to reach trapped miners in the "
                   "flooded site.",
        "color": (14, 116, 144),
        "icon": "waves",
    },
    {
        "kicker": "AMERICAS  •  WEATHER",
        "headline": "Thanksgiving blizzard hits US East Coast",
        "summary": "The storm cut power and delayed flights across "
                   "the East Coast.",
        "color": (105, 65, 198),
        "icon": "snow",
    },
]

TICKER = ("ALSO TODAY:  US partners reject new tariff case    •    "
          "UN: maritime trade to stall in 2026")


def build_image():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    # Masthead.
    draw.rectangle([0, 0, W, 104], fill=NAVY)
    title = font(FONT_BOLD, 56)
    draw.text((W // 2, 52), "THE WORLD IN ONE DAY", font=title,
              fill=(255, 255, 255), anchor="mm")

    # Date strip.
    draw.rectangle([0, 104, W, 148], fill=GOLD)
    date_font = font(FONT_BOLD, 30)
    draw.text((W // 2, 126), "FRIDAY, 27 NOVEMBER 2026", font=date_font,
              fill=NAVY, anchor="mm")

    # Story cards: 2 columns x 3 rows.
    margin, gap = 28, 16
    cw = (W - 2 * margin - gap) // 2
    ch = 244
    top = 164
    kick_font = font(FONT_BOLD, 17)
    head_font = font(FONT_BOLD, 27)
    body_font = font(FONT_REG, 20)
    for i, story in enumerate(STORIES):
        col, row = i % 2, i // 2
        x = margin + col * (cw + gap)
        y = top + row * (ch + gap)
        color = story["color"]
        draw.rectangle([x, y, x + cw, y + ch], fill=CARD,
                       outline=BORDER, width=2)
        draw.rectangle([x, y, x + cw, y + 8], fill=color)
        # Icon disc + pictogram.
        cx, cy = x + 46, y + 52
        draw.ellipse([cx - 32, cy - 32, cx + 32, cy + 32],
                     fill=(240, 240, 240), outline=color, width=3)
        draw_icon(draw, story["icon"], cx, cy, 20, color)
        # Kicker.
        draw.text((x + 90, y + 52), story["kicker"], font=kick_font,
                  fill=color, anchor="lm")
        # Headline (max 2 lines).
        lines = wrap(draw, story["headline"], head_font, cw - 56)[:2]
        hy = y + 102
        for line in lines:
            draw.text((x + 28, hy), line, font=head_font, fill=INK)
            hy += 33
        # Summary (max 2 lines, so it never leaves the card).
        blines = wrap(draw, story["summary"], body_font, cw - 56)[:2]
        by = hy + 6
        for line in blines:
            draw.text((x + 28, by), line, font=body_font, fill=(60, 60, 60))
            by += 27

    # Ticker strip with two more headlines (font shrinks until it fits).
    ty = top + 3 * ch + 2 * gap + 14
    draw.rectangle([0, ty, W, ty + 50], fill=NAVY)
    tick_size = 20
    tick_font = font(FONT_BOLD, tick_size)
    while draw.textlength(TICKER, font=tick_font) > W - 44 and tick_size > 12:
        tick_size -= 1
        tick_font = font(FONT_BOLD, tick_size)
    draw.text((W // 2, ty + 25), TICKER, font=tick_font,
              fill=(255, 255, 255), anchor="mm")

    # Footer.
    foot_font = font(FONT_REG, 16)
    draw.text((W // 2, H - 18),
              "Six stories that defined the day  •  Drawn from Friday's reporting",
              font=foot_font, fill=GREY, anchor="mm")
    return img


def main():
    img = build_image()
    out_dir = "/output" if os.path.isdir("/output") else "."
    out_path = os.path.join(out_dir, "entry.png")
    img.save(out_path, format="PNG")
    size = os.path.getsize(out_path)
    print(f"Wrote {out_path}: {img.size[0]}x{img.size[1]} PNG, {size} bytes")


if __name__ == "__main__":
    main()
