#!/usr/bin/env python3
"""THE WORLD IN ONE PAGE — a newspaper front page for Saturday 5 December 2026.

Draws a landscape broadsheet front page (1024x768) with Python + Pillow:
a masthead with the date in the image itself, one lead story, one secondary
story and four briefs. Every story was reported on 5 December 2026.

Deterministic: no randomness, no network, no clock. Running it twice writes
the same bytes. Output: $MAKEFUN_OUTPUT_DIR/entry.png (default /output).
"""

import os
import shutil

try:
    from PIL import Image, ImageDraw, ImageFont

    HAVE_PIL = True
except Exception:  # pragma: no cover - harness fallback
    HAVE_PIL = False

W, H = 1024, 768
PAPER = (247, 242, 231)
INK = (26, 24, 20)
RED = (166, 22, 32)
NAVY = (24, 42, 74)
SKY = (214, 230, 240)
ORANGE = (216, 130, 30)
GREY = (92, 88, 80)
WHITE = (255, 255, 255)

FONT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


SERIF = "LiberationSerif-Bold.ttf"
SERIF_R = "LiberationSerif-Regular.ttf"
SANS = "LiberationSans-Regular.ttf"
SANS_B = "LiberationSans-Bold.ttf"


def wrap(draw, text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        trial = (cur + " " + w_).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, xy, text, fnt, fill, max_w, leading=1.18):
    x, y = xy
    for line in wrap(draw, text, fnt, max_w):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += int(fnt.size * leading)
    return y


def kicker(draw, xy, text, fill=RED):
    draw.text(xy, text, font=font(SANS_B, 17), fill=fill)


def rule(draw, x0, x1, y, width=2, fill=INK):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


# ---------------------------------------------------------------- stories
LEAD = {
    "kicker": "INDONESIA · PAPUA",
    "headline": "Riots over Papua self-rule leave 62 dead",
    "body": (
        "Unrest after the independence anniversary swept towns across Papua, "
        "Indonesian police said, as the death toll rose to 62 and calls grew "
        "for talks on the region's future."
    ),
}
SECOND = {
    "kicker": "CLIMATE · UN / WMO",
    "headline": "Strongest El Niño on record, UN warns",
    "body": (
        "The supersized El Niño will persist into 2027, the WMO says, pushing "
        "temperatures into uncharted territory and prolonging extreme-weather "
        "risk around the world."
    ),
}
BRIEFS = [
    {
        "kicker": "WILDLIFE · INDIA",
        "headline": "Four cheetah cubs born at Kuno",
        "body": "A Botswana-born cheetah's litter lifts India's cheetah count to 66.",
        "art": "cheetah",
    },
    {
        "kicker": "CHESS · GENEVA",
        "headline": "Gukesh draws Game 7 of title match",
        "body": "The champion holds off Uzbekistan's Sindarov.",
        "art": "chess",
    },
    {
        "kicker": "JAPAN · THE COURTS",
        "headline": "Court recognises overseas same-sex marriage",
        "body": "A landmark ruling on marriages celebrated abroad.",
        "art": "japan",
    },
    {
        "kicker": "SPACE · CALIFORNIA",
        "headline": "Falcon 9 lifts spy satellites aloft",
        "body": "NROL-132: California's record 81st launch of 2026.",
        "art": "rocket",
    },
]


def draw_art(draw, kind, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    if kind == "cheetah":
        draw.rectangle(box, fill=(243, 196, 110))
        spots = [(18, 14), (52, 30), (90, 12), (128, 34), (168, 16), (200, 36),
                 (36, 48), (78, 52), (118, 50), (158, 54), (196, 52)]
        for dx, dy in spots:
            r = 5
            draw.ellipse([x0 + dx - r, y0 + dy - r, x0 + dx + r, y0 + dy + r],
                         fill=(60, 40, 20))
        draw.text((x0 + 12, y0 + h - 30), "x4 CUBS", font=font(SANS_B, 20),
                  fill=(90, 50, 10))
    elif kind == "chess":
        s = min(w, h) // 4
        ox, oy = x0 + (w - 4 * s) // 2, y0 + (h - 4 * s) // 2
        for r in range(4):
            for c in range(4):
                fill = INK if (r + c) % 2 else (232, 226, 210)
                draw.rectangle([ox + c * s, oy + r * s, ox + (c + 1) * s,
                                oy + (r + 1) * s], fill=fill)
        draw.rectangle([ox, oy, ox + 4 * s, oy + 4 * s], outline=INK, width=2)
    elif kind == "japan":
        draw.rectangle(box, fill=(238, 236, 230))
        cx, cy, r = (x0 + x1) // 2, (y0 + y1) // 2, min(w, h) // 3
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED)
    elif kind == "rocket":
        draw.rectangle(box, fill=NAVY)
        cx = (x0 + x1) // 2
        draw.polygon([(cx, y0 + 4), (cx - 10, y0 + 22), (cx + 10, y0 + 22)],
                     fill=WHITE)
        draw.rectangle([cx - 10, y0 + 22, cx + 10, y0 + 38], fill=WHITE)
        draw.polygon([(cx - 10, y0 + 32), (cx - 19, y0 + 44), (cx - 10, y0 + 44)],
                     fill=RED)
        draw.polygon([(cx + 10, y0 + 32), (cx + 19, y0 + 44), (cx + 10, y0 + 44)],
                     fill=RED)
        draw.polygon([(cx - 5, y0 + 44), (cx, y0 + 58), (cx + 5, y0 + 44)],
                     fill=ORANGE)
        for sx, sy in [(16, 10), (w - 22, 14), (26, 34), (w - 34, 36)]:
            draw.ellipse([x0 + sx, y0 + sy, x0 + sx + 3, y0 + sy + 3], fill=WHITE)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, "entry.png")
    if not HAVE_PIL:
        # Fallback: ship the exact image this program produces.
        src = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "front-page.png")
        shutil.copyfile(src, out)
        print("wrote", out, os.path.getsize(out), "bytes (fallback copy)")
        return
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 28  # margin

    # ---- masthead
    d.text((M, 14), "EST. 2026 · ONE IMAGE, ALL THE NEWS", font=font(SANS, 14),
           fill=GREY)
    tw = d.textlength("THE WORLD IN ONE PAGE", font=font(SERIF, 56))
    d.text(((W - tw) / 2, 34), "THE WORLD IN ONE PAGE", font=font(SERIF, 56),
           fill=INK)
    rule(d, M, W - M, 108, 4)
    rule(d, M, W - M, 114, 1)

    # ---- date bar
    d.rectangle([M, 124, W - M, 158], fill=INK)
    d.text((M + 14, 131), "SATURDAY · 5 DECEMBER 2026", font=font(SANS_B, 20),
           fill=WHITE)
    right = "THE DAY IN SIX STORIES"
    rw = d.textlength(right, font=font(SANS_B, 20))
    d.text((W - M - 14 - rw, 131), right, font=font(SANS_B, 20), fill=WHITE)

    # ---- lead story (left)
    lx, ly, lw = M, 176, 556
    kicker(d, (lx, ly), LEAD["kicker"])
    y = text_block(d, (lx, ly + 24), LEAD["headline"], font(SERIF, 41), INK,
                   lw, 1.12)
    y = text_block(d, (lx, y + 8), LEAD["body"], font(SANS, 20), INK, lw, 1.25)
    # big number panel
    py = y + 12
    d.rectangle([lx, py, lx + lw, py + 74], fill=NAVY)
    d.text((lx + 18, py + 10), "62", font=font(SERIF, 52), fill=WHITE)
    note = "dead in Papua unrest — the day's gravest toll"
    d.text((lx + 118, py + 27), note, font=font(SANS, 19), fill=SKY)

    # ---- second story (right)
    sx, sy, sw = 616, 176, W - M - 616
    d.line([(600, 176), (600, 470)], fill=GREY, width=1)
    kicker(d, (sx, sy), SECOND["kicker"], fill=NAVY)
    y = text_block(d, (sx, sy + 24), SECOND["headline"], font(SERIF, 31), INK,
                   sw, 1.12)
    y = text_block(d, (sx, y + 8), SECOND["body"], font(SANS, 19), INK, sw, 1.25)
    # wave panel
    wy = y + 12
    d.rectangle([sx, wy, sx + sw, wy + 62], fill=SKY)
    import math
    for row, amp in ((14, 6), (30, 8), (46, 6)):
        pts = []
        for px in range(0, sw, 6):
            pts.append((sx + px, wy + row + amp * math.sin(px / 34.0 + row)))
        d.line(pts, fill=NAVY, width=3)

    rule(d, M, W - M, 486, 2)

    # ---- four briefs
    bw = (W - 2 * M - 3 * 16) // 4
    by = 500
    for i, b in enumerate(BRIEFS):
        bx = M + i * (bw + 16)
        if i:
            d.line([(bx - 8, by), (bx - 8, 716)], fill=GREY, width=1)
        draw_art(d, b["art"], (bx, by, bx + bw, by + 64))
        yy = by + 72
        kicker(d, (bx, yy), b["kicker"])
        yy = text_block(d, (bx, yy + 21), b["headline"], font(SERIF, 20), INK,
                        bw, 1.1)
        text_block(d, (bx, yy + 4), b["body"], font(SANS, 15), INK, bw, 1.18)

    # ---- footer
    rule(d, M, W - M, 728, 2)
    foot = ("Drawn entirely by program — Python + Pillow · Stories as reported "
            "on 5 December 2026")
    fw = d.textlength(foot, font=font(SANS, 14))
    d.text(((W - fw) / 2, 738), foot, font=font(SANS, 14), fill=GREY)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, "entry.png")
    img.save(out, format="PNG", optimize=True)
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
