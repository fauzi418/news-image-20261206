#!/usr/bin/env python3
"""Draw the 6 December 2026 world-news magazine front page (1024x1024).

Pure drawing code: Pillow + system DejaVu/Liberation fonts, no network,
no external files except fonts. Run: python3 generate.py
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

NAVY = (16, 35, 63)
NAVY2 = (24, 52, 88)
RED = (178, 34, 34)
RED_L = (214, 48, 49)
PAPER = (250, 247, 240)
CARD = (255, 255, 255)
INK = (22, 22, 22)
GREY = (90, 90, 90)
LINE = (200, 196, 188)
GOLD = (176, 132, 24)
GREEN = (27, 120, 62)
TEAL = (18, 110, 110)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_I = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS_I = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf"


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()


def wrap(draw, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, x, y, text, fnt, color, max_w, leading=None):
    if leading is None:
        leading = int(fnt.size * 1.25)
    lines = wrap(draw, text, fnt, max_w)
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=color)
        y += leading
    return y


def badge(draw, x, y, label, fill):
    f = font(SANS_B, 11)
    w = int(draw.textlength(label, font=f)) + 14
    draw.rounded_rectangle([x, y, x + w, y + 19], radius=3, fill=fill)
    draw.text((x + 7, y + 3), label, font=f, fill=(255, 255, 255))
    return w


def pin(draw, x, y, n, d=26):
    draw.ellipse([x, y, x + d, y + d], fill=RED, outline=(255, 255, 255), width=2)
    f = font(SANS_B, 14)
    t = str(n)
    tw = draw.textlength(t, font=f)
    draw.text((x + (d - tw) / 2, y + 4), t, font=f, fill=(255, 255, 255))


def card_box(draw, x, y, w, h):
    draw.rounded_rectangle([x, y, x + w, y + h], radius=6,
                           fill=CARD, outline=LINE, width=1)


# ---------------- scenes (all drawn shapes, no photos) ----------------

def scene_flag(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(178, 34, 34))
    sh = (y1 - y0) / 13.0
    for i in range(0, 13, 2):
        d.rectangle([x0, y0 + i * sh, x1, y0 + (i + 1) * sh], fill=(255, 255, 255))
    cw, ch = (x1 - x0) * 0.40, (y1 - y0) * 7 / 13.0
    d.rectangle([x0, y0, x0 + cw, y0 + ch], fill=(28, 52, 102))
    for r in range(4):
        for c in range(5):
            cx = x0 + 14 + c * (cw - 24) / 4
            cy = y0 + 10 + r * (ch - 18) / 3
            d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=(255, 255, 255))
    d.rectangle([x0, y1 - 6, x1, y1], fill=(120, 90, 40))


def scene_mine(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(196, 214, 232))
    d.polygon([(x0, y1), (x0 + (x1 - x0) * 0.25, y0 + 18),
               (x0 + (x1 - x0) * 0.5, y1)], fill=(122, 102, 78))
    d.polygon([(x0 + (x1 - x0) * 0.35, y1), (x0 + (x1 - x0) * 0.62, y0 + 6),
               (x1, y1)], fill=(94, 78, 58))
    d.polygon([(x0 + (x1 - x0) * 0.25, y0 + 18),
               (x0 + (x1 - x0) * 0.32, y0 + 30),
               (x0 + (x1 - x0) * 0.18, y0 + 30)], fill=(255, 255, 255))
    d.rectangle([x0, y1 - 34, x1, y1], fill=(74, 60, 44))
    mx = (x0 + x1) // 2
    d.pieslice([mx - 34, y1 - 52, mx + 34, y1 + 8], 180, 360, fill=(12, 12, 12))
    d.rectangle([mx - 34, y1 - 22, mx + 34, y1 - 18], fill=(150, 110, 60))


def scene_fire(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(58, 58, 66))
    d.rectangle([x0, y0, x1, y0 + 26], fill=(96, 120, 90))
    cx = (x0 + x1) // 2
    d.pieslice([max(x0, cx - 58), y0 + 14, min(x1, cx + 58), y1 + 40], 180, 360, fill=(16, 16, 16))
    for (fx, fy, fr, col) in [(cx - 22, y1 - 52, 22, (255, 120, 0)),
                              (cx + 6, y1 - 58, 24, (255, 170, 0)),
                              (cx - 4, y1 - 40, 16, (255, 220, 60)),
                              (cx + 26, y1 - 34, 12, (255, 120, 0))]:
        d.ellipse([fx - fr, fy - fr, fx + fr, fy + fr], fill=col)
    d.rectangle([x0, y1 - 12, x1, y1], fill=(40, 40, 40))
    for lx in (x0 + 18, x1 - 26):
        d.rectangle([lx, y0 + 30, lx + 8, y1 - 12], fill=(220, 220, 220))


def scene_jet(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(135, 190, 225))
    d.rectangle([x0, y1 - 26, x1, y1], fill=(24, 90, 140))
    d.ellipse([x0 + 12, y0 + 8, x0 + 52, y0 + 26], fill=(255, 255, 255))
    d.ellipse([x0 + 44, y0 + 14, x0 + 88, y0 + 30], fill=(255, 255, 255))
    # Big bright jet in the sky band (above the sea) so it reads clearly:
    # near-white body with a dark rim, blue canopy, red tail, orange exhaust.
    cx, cy = (x0 + x1) // 2, y0 + 26
    jet = (238, 244, 250)
    edge = (18, 32, 48)
    d.polygon([(cx - 92, cy - 3), (cx - 74, cy), (cx - 92, cy + 3)],
              fill=(255, 150, 0), outline=edge)
    d.polygon([(cx - 74, cy), (cx + 44, cy - 10), (cx + 78, cy),
               (cx + 44, cy + 10)], fill=jet, outline=edge)
    d.polygon([(cx - 52, cy), (cx - 30, cy - 20), (cx - 12, cy)],
              fill=jet, outline=edge)
    d.polygon([(cx - 52, cy), (cx - 30, cy + 18), (cx - 12, cy)],
              fill=jet, outline=edge)
    d.polygon([(cx - 74, cy), (cx - 62, cy - 16), (cx - 48, cy)],
              fill=jet, outline=edge)
    d.polygon([(cx - 74, cy - 4), (cx - 58, cy), (cx - 74, cy + 4)],
              fill=(214, 48, 49))
    d.ellipse([cx + 30, cy - 7, cx + 58, cy + 3], fill=(30, 120, 200),
              outline=(255, 255, 255), width=2)
    # Pilot parachute, top right — bigger canopy with white rim, bold lines.
    px, py = x1 - 46, y0 + 24
    d.pieslice([px - 26, py - 16, px + 26, py + 16], 180, 360,
               fill=(214, 48, 49), outline=(255, 255, 255), width=2)
    d.line([(px - 24, py + 4), (px - 6, py + 32)], fill=(255, 255, 255), width=3)
    d.line([(px + 24, py + 4), (px + 6, py + 32)], fill=(255, 255, 255), width=3)
    d.ellipse([px - 6, py + 28, px + 6, py + 38], fill=(40, 40, 40),
              outline=(255, 255, 255), width=2)
    d.arc([x0 + 10, y1 - 34, x0 + 60, y1 - 14], 180, 360, fill=(255, 255, 255), width=2)
    d.arc([x0 + 70, y1 - 32, x0 + 120, y1 - 16], 180, 360, fill=(255, 255, 255), width=2)


def scene_whitehouse(d, x0, y0, x1, y1):
    h = y1 - y0
    d.rectangle([x0, y0, x1, y1], fill=(168, 200, 230))
    d.rectangle([x0, y1 - 10, x1, y1], fill=(90, 140, 80))
    cx = (x0 + x1) // 2
    top = y0 + int(h * 0.28)
    bot = y1 - 10
    d.rectangle([cx - 70, top, cx + 70, bot], fill=(245, 245, 240))
    d.polygon([(cx - 78, top), (cx + 78, top), (cx, y0 + int(h * 0.08))],
              fill=(235, 235, 228))
    d.pieslice([cx - 22, y0, cx + 22, y0 + int(h * 0.30)], 180, 360,
               fill=(245, 245, 240))
    for i in range(5):
        px = cx - 56 + i * 28
        d.rectangle([px, top + 8, px + 10, bot], fill=(210, 210, 200))
    d.rectangle([cx - 12, bot - 16, cx + 12, bot], fill=(60, 60, 60))
    d.rectangle([x0 + 8, top + 14, cx - 82, bot], fill=(238, 238, 232))
    d.rectangle([cx + 82, top + 14, x1 - 8, bot], fill=(238, 238, 232))
    for wx in (x0 + 22, x0 + 52, cx + 96, cx + 126):
        d.rectangle([wx, top + 20, wx + 14, top + 36], fill=(40, 70, 100))


def scene_crowd(d, x0, y0, x1, y1):
    h = y1 - y0
    d.rectangle([x0, y0, x1, y1], fill=(232, 150, 80))
    d.ellipse([x1 - 40, y0 + 4, x1 - 10, y0 + 34], fill=(255, 214, 130))
    mid = y0 + int(h * 0.42)
    d.rectangle([x0, mid, x1, y1], fill=(70, 62, 70))
    for i in range(7):
        bx = x0 + 8 + i * ((x1 - x0 - 16) // 7)
        d.rectangle([bx, mid, bx + 18, mid + int(h * 0.20)], fill=(52, 48, 56))
        d.rectangle([bx + 3, mid + 3, bx + 15, mid + 12], fill=(255, 220, 130))
    for i in range(9):
        hx = x0 + 10 + i * ((x1 - x0 - 20) // 9)
        d.ellipse([hx, y1 - 26, hx + 22, y1 - 8], fill=(28, 24, 30))
        d.polygon([(hx - 4, y1), (hx + 26, y1), (hx + 11, y1 - 16)],
                  fill=(28, 24, 30))
    d.rectangle([x0 + 30, mid + int(h * 0.22), x0 + 130, mid + int(h * 0.38)],
                fill=(214, 48, 49))
    d.text((x0 + 38, mid + int(h * 0.22) + 1), "PROTEST",
           font=font(SANS_B, 10), fill=(255, 255, 255))


def scene_f1(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(200, 220, 235))
    d.rectangle([x0, y1 - 30, x1, y1], fill=(70, 70, 78))
    d.rectangle([x0, y1 - 34, x1, y1 - 30], fill=(255, 255, 255))
    cx, cy = (x0 + x1) // 2, y1 - 62
    d.polygon([(cx - 72, cy + 12), (cx - 40, cy - 6), (cx + 30, cy - 6),
               (cx + 72, cy + 8), (cx + 60, cy + 16), (cx - 60, cy + 16)],
              fill=(200, 30, 30))
    d.polygon([(cx - 10, cy - 6), (cx + 8, cy - 6), (cx + 2, cy - 22),
               (cx - 16, cy - 22)], fill=(30, 30, 30))
    d.ellipse([cx - 46, cy + 4, cx - 18, cy + 32], fill=(20, 20, 20))
    d.ellipse([cx + 34, cy + 4, cx + 62, cy + 32], fill=(20, 20, 20))
    d.ellipse([cx - 38, cy + 12, cx - 26, cy + 24], fill=(180, 180, 180))
    d.ellipse([cx + 42, cy + 12, cx + 54, cy + 24], fill=(180, 180, 180))
    for r in range(3):
        for c in range(3):
            col = (20, 20, 20) if (r + c) % 2 == 0 else (255, 255, 255)
            d.rectangle([x1 - 44 + c * 12, y0 + 8 + r * 12,
                         x1 - 32 + c * 12, y0 + 20 + r * 12], fill=col)
    d.rectangle([x1 - 44, y0 + 8, x1 - 8, y0 + 44], outline=(20, 20, 20), width=2)


def scene_ball(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(46, 139, 66))
    for i in range(5):
        d.rectangle([x0 + i * ((x1 - x0) // 5), y0,
                     x0 + (i + 1) * ((x1 - x0) // 5), y1],
                    fill=(52, 148, 72) if i % 2 else (46, 139, 66))
    d.ellipse([x0 + 6, y0 + 6, x1 - 6, y1 - 6], outline=(255, 255, 255), width=3)
    d.line([(x0 + (x1 - x0) // 2, y0), (x0 + (x1 - x0) // 2, y1)],
           fill=(255, 255, 255), width=3)
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    d.ellipse([cx - 34, cy - 34, cx + 34, cy + 34], fill=(255, 255, 255),
              outline=(30, 30, 30), width=2)
    d.polygon([(cx, cy - 14), (cx + 13, cy - 4), (cx + 8, cy + 11),
               (cx - 8, cy + 11), (cx - 13, cy - 4)], fill=(20, 20, 20))
    for (px, py) in [(cx - 20, cy - 20), (cx + 20, cy - 20), (cx - 26, cy + 8),
                     (cx + 26, cy + 8), (cx, cy + 26)]:
        d.ellipse([px - 4, py - 4, px + 4, py + 4], fill=(20, 20, 20))


def scene_map(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(214, 232, 240))
    # schematic continents (abstract blobs, not to scale)
    d.polygon([(x0 + 30, y0 + 22), (x0 + 78, y0 + 12), (x0 + 108, y0 + 34),
               (x0 + 88, y0 + 66), (x0 + 48, y0 + 62)], fill=(178, 196, 150))
    d.polygon([(x0 + 70, y0 + 72), (x0 + 108, y0 + 70), (x0 + 118, y0 + 100),
               (x0 + 92, y0 + 118), (x0 + 66, y0 + 96)], fill=(178, 196, 150))
    d.polygon([(x0 + 250, y0 + 14), (x0 + 330, y0 + 10), (x0 + 360, y0 + 44),
               (x0 + 320, y0 + 74), (x0 + 258, y0 + 58)], fill=(178, 196, 150))
    d.polygon([(x0 + 250, y0 + 82), (x0 + 300, y0 + 78), (x0 + 312, y0 + 108),
               (x0 + 272, y0 + 122), (x0 + 248, y0 + 100)], fill=(190, 205, 160))
    d.polygon([(x0 + 400, y0 + 30), (x0 + 470, y0 + 22), (x0 + 500, y0 + 56),
               (x0 + 460, y0 + 84), (x0 + 404, y0 + 66)], fill=(178, 196, 150))
    d.polygon([(x0 + 470, y0 + 92), (x0 + 520, y0 + 90), (x0 + 530, y0 + 118),
               (x0 + 486, y0 + 126), (x0 + 466, y0 + 108)], fill=(190, 205, 160))
    pins = [(1, 0.13, 0.46), (2, 0.68, 0.36), (3, 0.84, 0.32),
            (4, 0.56, 0.42), (5, 0.15, 0.28), (6, 0.47, 0.34),
            (7, 0.64, 0.58), (8, 0.42, 0.20)]
    for n, fx, fy in pins:
        pin(d, x0 + int(fx * (x1 - x0)) - 12, y0 + int(fy * (y1 - y0)) - 12, n, 24)
    d.text((x0 + 8, y1 - 18), "MAP — NOT TO SCALE",
           font=font(SANS_B, 10), fill=GREY)


BADGE_FILL = {"CONFIRMED": GREEN, "REPORTED": (176, 110, 20), "OFFICIAL": NAVY2}


def story_card(d, x, y, w, h, n, scene, place, headline, deck, why, badge_label):
    card_box(d, x, y, w, h)
    sh = 62
    scene(d, x + 4, y + 4, x + w - 4, y + sh)
    pin(d, x + 10, y + 10, n)
    ty = y + sh + 8
    d.text((x + 12, ty), place, font=font(SANS_B, 11), fill=RED)
    bw = badge(d, x + w - 92, ty - 1, badge_label, BADGE_FILL[badge_label])
    ty += 18
    ty = text_block(d, x + 12, ty, headline, font(SERIF_B, 16), INK, w - 24, 19)
    ty = text_block(d, x + 12, ty + 2, deck, font(SANS, 12), (50, 50, 50), w - 24, 14)
    ty += 5
    d.text((x + 12, ty), "WHY IT MATTERS:", font=font(SANS_B, 10), fill=NAVY)
    text_block(d, x + 12, ty + 13, why, font(SANS, 11), (50, 50, 50), w - 24, 13)


def build(out_path=None):
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead ----
    d.rectangle([0, 0, W, 98], fill=NAVY)
    d.text((18, 16), "THE WORLD TODAY", font=font(SERIF_B, 46), fill=(255, 255, 255))
    d.text((W - 18 - 268, 20), "SUNDAY", font=font(SANS_B, 15), fill=(200, 210, 225))
    d.text((W - 18 - 268, 40), "6 DECEMBER 2026", font=font(SERIF_B, 24),
           fill=(255, 255, 255))
    d.rectangle([0, 98, W, 103], fill=RED)
    d.text((18, 110), "The World in One Day — 12 dated, sourced stories, 8 drawn scenes",
           font=font(SERIF_I, 16), fill=(60, 60, 60))
    d.text((W - 18 - 118, 112), "6 DEC 2026", font=font(SANS_B, 13), fill=RED)

    # ---- row 1: lead + Pakistan / China ----
    y0 = 138
    # lead card
    lx, lw, lh = 12, 592, 252
    card_box(d, lx, y0, lw, lh)
    scene_flag(d, lx + 4, y0 + 4, lx + lw - 4, y0 + 118)
    pin(d, lx + 12, y0 + 12, 1, 30)
    badge(d, lx + lw - 106, y0 + 12, "CONFIRMED", GREEN)
    ty = y0 + 126
    d.text((lx + 14, ty), "FORT HOOD, TEXAS, USA", font=font(SANS_B, 12), fill=RED)
    ty += 20
    ty = text_block(d, lx + 14, ty, "Firing squad executes Fort Hood gunman",
                    font(SERIF_B, 24), INK, lw - 28, 28)
    ty = text_block(d, lx + 14, ty + 2,
                    "Nidal Hasan, who killed 13 in the 2009 attack, was put to death on Saturday.",
                    font(SANS, 13), (50, 50, 50), lw - 28, 17)
    d.text((lx + 14, y0 + lh - 24), "WHY IT MATTERS: The first US military firing-squad execution since 1945.",
           font=font(SANS, 11), fill=(50, 50, 50))

    # right column, two compact cards: scene left, text right
    rx, rw = 616, 396
    for i, (n, scene, place, head, deck, why, bl) in enumerate([
        (2, scene_mine, "REKO DIQ, PAKISTAN", "Eight hostages killed in mine attack",
         "Gunmen stormed the Reko Diq mine; all the attackers were killed.",
         "A deadly attack on a major mine site.", "REPORTED"),
        (3, scene_fire, "EASTERN CHINA", "26 killed in tunnel fire",
         "A lorry caught fire inside a motorway tunnel.",
         "One of the day's deadliest accidents.", "REPORTED"),
    ]):
        cy = y0 + i * 130
        chh = 122
        card_box(d, rx, cy, rw, chh)
        scene(d, rx + 4, cy + 4, rx + 112, cy + chh - 4)
        pin(d, rx + 10, cy + 10, n)
        tx = rx + 122
        d.text((tx, cy + 8), place, font=font(SANS_B, 10), fill=RED)
        badge(d, rx + rw - 96, cy + 7, bl, BADGE_FILL[bl])
        ty2 = text_block(d, tx, cy + 28, head, font(SERIF_B, 16), INK, rw - 132, 19)
        text_block(d, tx, ty2 + 2, deck, font(SANS, 11), (50, 50, 50), rw - 132, 14)
        d.text((tx, cy + chh - 18), "WHY: " + why, font=font(SANS_I, 10), fill=GREY)

    # ---- row 2: Hormuz / Washington / Beirut ----
    y2 = 398
    cw2 = 325
    stories = [
        (4, scene_jet, "STRAIT OF HORMUZ", "US F-16 goes down; pilot rescued",
         "Jet fell near the Strait of Hormuz; early signs point to friendly fire, US officials said.",
         "A US jet lost near a tense waterway.", "REPORTED"),
        (5, scene_whitehouse, "WASHINGTON", "Trump names Waltz press secretary",
         "UN ambassador Mike Waltz takes the White House podium from 1 January.",
         "A new voice for the White House.", "CONFIRMED"),
        (6, scene_crowd, "BEIRUT", "Hezbollah vows protests will go on",
         "Unrest entered a fifth day as the group presses Lebanon over its weapons.",
         "Protests press on into day five.", "REPORTED"),
    ]
    for i, (n, scene, place, head, deck, why, bl) in enumerate(stories):
        x = 12 + i * (cw2 + 8)
        story_card(d, x, y2, cw2, 196, n, scene, place, head, deck, why, bl)

    # ---- sport strip ----
    y3 = 602
    d.text((12, y3), "SPORT", font=font(SANS_B, 13), fill=RED)
    d.line([(70, y3 + 8), (W - 12, y3 + 8)], fill=LINE, width=2)
    y3 += 22
    for i, (n, scene, place, head, deck, why, bl) in enumerate([
        (7, scene_f1, "ABU DHABI GRAND PRIX", "Hadjar takes first F1 pole",
         "Isack Hadjar took his first pole at the season finale in Abu Dhabi.",
         "A first pole on the final day of the season.", "OFFICIAL"),
        (8, scene_ball, "PREMIER LEAGUE", "Brentford hold Man City 1–1",
         "A late Igor Thiago equaliser cancelled out Erling Haaland's opener.",
         "City held by a late equaliser.", "OFFICIAL"),
    ]):
        x = 12 + i * 504
        w = 496
        card_box(d, x, y3, w, 108)
        scene(d, x + 4, y3 + 4, x + 148, y3 + 104)
        pin(d, x + 10, y3 + 10, n)
        tx = x + 160
        d.text((tx, y3 + 8), place, font=font(SANS_B, 10), fill=RED)
        badge(d, x + w - 92, y3 + 7, bl, BADGE_FILL[bl])
        ty2 = text_block(d, tx, y3 + 28, head, font(SERIF_B, 17), INK, w - 172, 20)
        text_block(d, tx, ty2 + 2, deck, font(SANS, 11), (50, 50, 50), w - 172, 14)
        d.text((tx, y3 + 108 - 18), "WHY: " + why, font=font(SANS_I, 10), fill=GREY)

    # ---- numbers strip ----
    y4 = 740
    d.rectangle([12, y4, W - 12, y4 + 64], fill=NAVY)
    d.text((24, y4 + 5), "THE DAY IN NUMBERS", font=font(SANS_B, 12),
           fill=(255, 210, 90))
    nums = [("13", "killed in the 2009\nFort Hood attack"),
            ("8", "hostages killed\nat Reko Diq"),
            ("26", "killed in the China\ntunnel fire"),
            ("600,000+", "Russian troops killed,\nper UK spy chief"),
            ("$41,000", "Bitcoin below"),
            ("1–1", "Brentford –\nMan City")]
    col_w = (W - 24) // 6
    for i, (num, lab) in enumerate(nums):
        x = 12 + i * col_w
        d.text((x + 12, y4 + 23), num, font=font(SERIF_B, 18), fill=(255, 255, 255))
        yy = y4 + 44
        for ln in lab.split("\n"):
            d.text((x + 12, yy), ln, font=font(SANS, 9), fill=(200, 210, 225))
            yy += 11

    # ---- map + also today ----
    y5 = 812
    d.text((12, y5), "WHERE IT HAPPENED", font=font(SANS_B, 13), fill=RED)
    d.text((624, y5), "ALSO TODAY", font=font(SANS_B, 13), fill=RED)
    y5 += 22
    scene_map(d, 12, y5, 600, y5 + 148)
    d.rectangle([12, y5, 600, y5 + 148], outline=LINE, width=1)
    also = [
        "Ex-Trump adviser John Bolton jailed for six months.",
        "OpenAI and Anthropic say their models found flaws in internet encryption.",
        "Bitcoin falls below $41,000.",
        "UK spy chief: more than 600,000 Russian troops killed in Ukraine.",
    ]
    ax, aw = 624, 388
    ay = y5
    for item in also:
        card_box(d, ax, ay, aw, 34)
        badge(d, ax + 8, ay + 8, "REPORTED", BADGE_FILL["REPORTED"])
        text_block(d, ax + 96, ay + 4, item, font(SANS, 11), INK, aw - 106, 14)
        ay += 38

    # ---- footer ----
    d.rectangle([0, 988, W, H], fill=NAVY)
    d.text((18, 996), "Every story first reported on Sunday 6 December 2026.",
           font=font(SANS, 12), fill=(255, 255, 255))
    d.text((W - 18 - 218, 996), "Drawn in code — no photographs.",
           font=font(SANS_I, 12), fill=(200, 210, 225))

    path = out_path or OUT
    img.save(path, "PNG", optimize=True)
    return path


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else None
    print(build(target))
