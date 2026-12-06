"""Draw the world news of Sunday 6 December 2026 as one newspaper page.

Reads nothing, reaches no network: every word and every picture below
is baked into this file, drawn with Pillow onto a 1024x1024 canvas and
saved as entry.png next to this script. Run it, then look at the image.

Stories were picked from what the wires reported on 6 December 2026:
the Fort Hood firing-squad execution, the Pakistan mine attack, the
China tunnel fire, the F-16 lost over the Strait of Hormuz, Waltz named
White House press secretary, Hezbollah's Beirut protests, and sport
from Abu Dhabi and Brentford. Nothing here is invented: where a detail
was still unconfirmed at press time, the wording says so.
"""

import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024

PAPER = (247, 242, 231)      # newsprint cream
CARD = (255, 253, 246)       # story card
INK = (24, 30, 48)           # near-black navy ink
NAVY = (22, 35, 63)          # masthead band
RED = (178, 34, 24)          # kicker red
GREY = (96, 93, 86)          # secondary text
FAINT = (214, 208, 194)      # hairlines
GOLD = (196, 148, 44)
SKY = (158, 196, 224)
GREEN = (46, 110, 72)
ORANGE = (224, 110, 30)
FLAME_Y = (240, 178, 44)

DJ = "/usr/share/fonts/truetype/dejavu/"
SERIF = DJ + "DejaVuSerif.ttf"
SERIF_B = DJ + "DejaVuSerif-Bold.ttf"
SERIF_I = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
SANS = DJ + "DejaVuSans.ttf"
SANS_B = DJ + "DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(d, text, fnt, width):
    """Greedy word wrap; returns a list of lines that fit `width`."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(d, x, y, text, fnt, fill, width, leading=None):
    """Draw wrapped text; returns the y just below the last line."""
    if leading is None:
        leading = int(fnt.size * 1.28)
    for line in wrap(d, text, fnt, width):
        d.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def kicker(d, x, y, label):
    fnt = font(SANS_B, 14)
    d.text((x, y), label.upper(), font=fnt, fill=RED)
    return y + 22


def card(d, x, y, w, h):
    d.rounded_rectangle([x, y, x + w, y + h], radius=6,
                        fill=CARD, outline=INK, width=2)


# ---------------------------------------------------------------- icons
# Each icon draws a small flat scene inside its box. They are simple
# shapes on purpose: at 300 pixels across, a clean silhouette reads
# better than a fussy picture.

def icon_flag(d, x, y, w, h):
    """A US flag on a pole."""
    d.rectangle([x, y, x + 5, y + h], fill=(120, 110, 96))
    d.ellipse([x - 2, y - 6, x + 12, y + 6], fill=GOLD)
    fx, fy, fw, fh = x + 8, y + 4, w - 8, h - 8
    stripe = fh / 13.0
    for i in range(13):
        c = (178, 34, 52) if i % 2 == 0 else (245, 245, 240)
        d.rectangle([fx, fy + i * stripe, fx + fw, fy + (i + 1) * stripe],
                    fill=c)
    cw, ch = fw * 0.4, stripe * 7
    d.rectangle([fx, fy, fx + cw, fy + ch], fill=(28, 48, 96))
    for r in range(5):
        for cix in range(6):
            cx = fx + 6 + cix * (cw - 10) / 5.0
            cy = fy + 5 + r * (ch - 10) / 4.0
            d.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=(245, 245, 240))


def icon_mine(d, x, y, w, h):
    """A dark mountain with a lit mine entrance."""
    d.polygon([(x, y + h), (x + w * 0.5, y + 6), (x + w, y + h)],
              fill=(58, 58, 66))
    d.polygon([(x + w * 0.62, y + h * 0.42), (x + w * 0.82, y + h * 0.30),
               (x + w, y + h)], fill=(120, 118, 128))
    d.pieslice([x + w * 0.32, y + h * 0.52, x + w * 0.68, y + h * 1.05],
               180, 360, fill=(20, 20, 26))
    d.ellipse([x + w * 0.46, y + h * 0.62, x + w * 0.54, y + h * 0.70],
              fill=FLAME_Y)
    d.rectangle([x, y + h - 4, x + w, y + h], fill=(96, 82, 66))


def icon_fire(d, x, y, w, h):
    """Flames rising out of a tunnel mouth."""
    d.rectangle([x, y, x + w, y + h], fill=(34, 34, 40))
    d.pieslice([x + w * 0.18, y + h * 0.30, x + w * 0.82, y + h * 1.02],
               180, 360, fill=(12, 12, 16))
    d.polygon([(x + w * 0.30, y + h * 0.78), (x + w * 0.42, y + h * 0.28),
               (x + w * 0.50, y + h * 0.55), (x + w * 0.60, y + h * 0.22),
               (x + w * 0.70, y + h * 0.78)], fill=ORANGE)
    d.polygon([(x + w * 0.38, y + h * 0.78), (x + w * 0.46, y + h * 0.45),
               (x + w * 0.54, y + h * 0.62), (x + w * 0.62, y + h * 0.78)],
              fill=FLAME_Y)


def icon_jet(d, x, y, w, h):
    """A jet over the sea, with a parachute below it."""
    d.rectangle([x, y, x + w, y + h], fill=SKY)
    d.rectangle([x, y + h * 0.72, x + w, y + h], fill=(46, 96, 140))
    d.polygon([(x + w * 0.10, y + h * 0.42), (x + w * 0.52, y + h * 0.30),
               (x + w * 0.92, y + h * 0.44), (x + w * 0.52, y + h * 0.52)],
              fill=(52, 58, 70))
    d.polygon([(x + w * 0.52, y + h * 0.30), (x + w * 0.62, y + h * 0.16),
               (x + w * 0.66, y + h * 0.34)], fill=(52, 58, 70))
    d.polygon([(x + w * 0.52, y + h * 0.52), (x + w * 0.60, y + h * 0.66),
               (x + w * 0.66, y + h * 0.50)], fill=(52, 58, 70))
    d.pieslice([x + w * 0.66, y + h * 0.52, x + w * 0.88, y + h * 0.70],
               180, 360, fill=(232, 232, 226))
    d.line([x + w * 0.70, y + h * 0.62, x + w * 0.77, y + h * 0.78],
           fill=(60, 60, 60), width=2)
    d.line([x + w * 0.84, y + h * 0.62, x + w * 0.77, y + h * 0.78],
           fill=(60, 60, 60), width=2)
    d.ellipse([x + w * 0.74, y + h * 0.76, x + w * 0.80, y + h * 0.82],
              fill=(60, 60, 60))


def icon_whitehouse(d, x, y, w, h):
    """The White House: columns, pediment, flag."""
    d.rectangle([x, y, x + w, y + h], fill=(196, 214, 232))
    d.rectangle([x + w * 0.46, y + 6, x + w * 0.46 + 3, y + h * 0.30],
                fill=(90, 88, 82))
    d.rectangle([x + w * 0.49, y + 8, x + w * 0.68, y + 20], fill=RED)
    d.rectangle([x + w * 0.49, y + 12, x + w * 0.68, y + 16],
                fill=(245, 245, 240))
    bx, by = x + w * 0.12, y + h * 0.34
    bw, bh = w * 0.76, h * 0.60
    d.rectangle([bx, by, bx + bw, by + bh], fill=(250, 250, 246))
    d.polygon([(bx - 6, by), (bx + bw + 6, by),
               (bx + bw * 0.5, by - h * 0.16)], fill=(250, 250, 246))
    for i in range(5):
        cx = bx + 8 + i * (bw - 16) / 4.0
        d.rectangle([cx - 4, by + 8, cx + 4, by + bh - 14], fill=(210, 208, 198))
    d.rectangle([bx, by + bh - 14, bx + bw, by + bh], fill=(210, 208, 198))
    d.rectangle([x, y + h - 6, x + w, y + h], fill=GREEN)


def icon_crowd(d, x, y, w, h):
    """A street crowd with placards under a city skyline."""
    d.rectangle([x, y, x + w, y + h], fill=(232, 214, 176))
    for i, bh in enumerate([0.42, 0.60, 0.50, 0.68, 0.46]):
        bx = x + i * w / 5.0
        d.rectangle([bx + 3, y + h * (0.52 - bh * 0.5), bx + w / 5.0 - 3,
                     y + h * 0.52], fill=(150, 138, 122))
    d.rectangle([x, y + h * 0.52, x + w, y + h], fill=(88, 84, 92))
    for i in range(6):
        cx = x + 10 + i * (w - 20) / 5.0
        d.ellipse([cx - 8, y + h * 0.56, cx + 8, y + h * 0.72],
                  fill=(232, 220, 200))
    d.rectangle([x + w * 0.14, y + h * 0.16, x + w * 0.42, y + h * 0.40],
                fill=CARD, outline=INK, width=2)
    d.rectangle([x + w * 0.58, y + h * 0.10, x + w * 0.86, y + h * 0.34],
                fill=CARD, outline=INK, width=2)
    for px, py, pw2 in ((0.17, 0.22, 0.22), (0.17, 0.30, 0.16),
                        (0.61, 0.16, 0.22), (0.61, 0.24, 0.16)):
        d.line([x + w * px, y + h * py, x + w * (px + pw2), y + h * py],
               fill=GREY, width=2)


def icon_flag_chequer(d, x, y, w, h):
    """A chequered flag and a low racing car."""
    sq = w / 8.0
    for r in range(4):
        for c in range(8):
            if (r + c) % 2 == 0:
                d.rectangle([x + c * sq, y + r * sq,
                             x + (c + 1) * sq, y + (r + 1) * sq],
                            fill=INK)
            else:
                d.rectangle([x + c * sq, y + r * sq,
                             x + (c + 1) * sq, y + (r + 1) * sq],
                            fill=(245, 245, 240))
    d.rectangle([x, y + 4 * sq, x + w, y + 4 * sq + 3], fill=INK)
    cy = y + h * 0.66
    d.polygon([(x + w * 0.10, cy + 12), (x + w * 0.22, cy - 8),
               (x + w * 0.55, cy - 8), (x + w * 0.68, cy + 2),
               (x + w * 0.90, cy + 6), (x + w * 0.90, cy + 12)],
              fill=(178, 34, 24))
    for cx in (0.28, 0.72):
        d.ellipse([x + w * cx - 9, cy + 8, x + w * cx + 9, cy + 26],
                  fill=INK)
        d.ellipse([x + w * cx - 3, cy + 14, x + w * cx + 3, cy + 20],
                  fill=(200, 200, 200))


def icon_ball(d, x, y, w, h):
    """A football on a striped pitch."""
    for i in range(5):
        c = (74, 148, 92) if i % 2 == 0 else (58, 128, 78)
        d.rectangle([x, y + i * h / 5.0, x + w, y + (i + 1) * h / 5.0],
                    fill=c)
    cx, cy, r = x + w / 2.0, y + h / 2.0, min(w, h) * 0.32
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(250, 250, 246),
              outline=INK, width=2)
    d.polygon([(cx, cy - r * 0.45), (cx + r * 0.43, cy - r * 0.14),
               (cx + r * 0.26, cy + r * 0.36), (cx - r * 0.26, cy + r * 0.36),
               (cx - r * 0.43, cy - r * 0.14)], fill=INK)


# ---------------------------------------------------------------- page

def draw():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # Masthead.
    d.rectangle([0, 0, W, 106], fill=NAVY)
    d.text((28, 22), "THE WORLD TODAY", font=font(SERIF_B, 56), fill=(250, 248, 240))
    d.text((996, 26), "SUNDAY", font=font(SANS_B, 17), fill=(196, 214, 232),
           anchor="ra")
    d.text((996, 50), "6 DECEMBER 2026", font=font(SANS_B, 27),
           fill=(250, 248, 240), anchor="ra")
    d.rectangle([0, 106, W, 112], fill=RED)
    d.text((W // 2, 126), "The day's world news in one picture",
           font=font(SERIF_I, 21), fill=GREY, anchor="ma")

    # ---- Lead story: Fort Hood execution.
    x, y, w, h = 28, 158, 612, 318
    card(d, x, y, w, h)
    tx = x + 22
    yy = kicker(d, tx, y + 16, "United States  ·  Fort Hood, Texas")
    yy = text_block(d, tx, yy + 2, "Firing squad executes Fort Hood gunman",
                    font(SERIF_B, 33), INK, 330, leading=38)
    yy = text_block(d, tx, yy + 8,
                    "Nidal Hasan, who killed 13 people in the 2009 attack, "
                    "was put to death on Saturday — the first US military "
                    "execution by firing squad since 1945.",
                    font(SANS, 16), (58, 56, 50), 330, leading=21)
    icon_flag(d, x + 386, y + 96, 200, 190)
    d.text((x + 386, y + 292), "Fort Hood, Texas", font=font(SERIF_I, 15),
           fill=GREY)

    # ---- Right column: Pakistan, then China. Icon on the left,
    # headline + deck on the right, so nothing overflows the card.
    x, w = 656, 340
    y, h = 158, 158
    card(d, x, y, w, h)
    icon_mine(d, x + 14, y + 44, 72, 62)
    yy = kicker(d, x + 100, y + 12, "Pakistan")
    yy = text_block(d, x + 100, yy, "Eight hostages killed in mine attack",
                    font(SERIF_B, 22), INK, 222, leading=25)
    text_block(d, x + 100, yy + 5,
               "Gunmen stormed the Reko Diq mine; all attackers were killed.",
               font(SANS, 13), (58, 56, 50), 222, leading=17)

    y, h = 328, 148
    card(d, x, y, w, h)
    icon_fire(d, x + 14, y + 48, 72, 62)
    yy = kicker(d, x + 100, y + 12, "China")
    yy = text_block(d, x + 100, yy, "26 killed in tunnel fire",
                    font(SERIF_B, 22), INK, 222, leading=25)
    text_block(d, x + 100, yy + 5,
               "A lorry caught fire inside an expressway tunnel in the east, "
               "state media reports.",
               font(SANS, 14), (58, 56, 50), 222, leading=18)

    # ---- Middle row: Hormuz, Washington, Beirut.
    mid = [
        ("Strait of Hormuz", "US F-16 goes down; pilot rescued",
         "The jet crashed near the Strait of Hormuz. Early signs point to "
         "friendly fire, US officials say.", icon_jet),
        ("Washington", "Trump names Waltz press secretary",
         "UN ambassador Mike Waltz takes the White House podium from "
         "1 January.", icon_whitehouse),
        ("Beirut", "Hezbollah vows protests will go on",
         "Unrest enters a fifth day as the group presses Lebanon's "
         "government over its arms.", icon_crowd),
    ]
    y, h, pw = 492, 252, 312
    for i, (kick, head, deck, icon) in enumerate(mid):
        x = 28 + i * (pw + 16)
        card(d, x, y, pw, h)
        icon(d, x + 14, y + 14, pw - 28, 96)
        yy = kicker(d, x + 16, y + 122, kick)
        yy = text_block(d, x + 16, yy, head, font(SERIF_B, 21), INK,
                        pw - 32, leading=25)
        text_block(d, x + 16, yy + 5, deck, font(SANS, 14), (58, 56, 50),
                   pw - 32, leading=18)

    # ---- Sport strip: Abu Dhabi GP, then Brentford.
    y, h = 760, 158
    for i, (kick, head, deck, icon) in enumerate([
            ("Abu Dhabi Grand Prix", "Hadjar takes first F1 pole",
             "Isack Hadjar claims a maiden pole at the season finale in "
             "Abu Dhabi.", icon_flag_chequer),
            ("Premier League", "Brentford hold Man City 1–1",
             "Igor Thiago's late equaliser cancels out Erling Haaland's "
             "opener.", icon_ball)]):
        x = 28 + i * 510
        card(d, x, y, 494, h)
        icon(d, x + 16, y + 18, 122, 122)
        yy = kicker(d, x + 156, y + 18, kick)
        yy = text_block(d, x + 156, yy, head, font(SERIF_B, 23), INK,
                        322, leading=27)
        text_block(d, x + 156, yy + 6, deck, font(SANS, 14), (58, 56, 50),
                   322, leading=18)

    # ---- Footer: also today.
    d.line([28, 936, 996, 936], fill=INK, width=2)
    d.text((28, 950), "ALSO TODAY", font=font(SANS_B, 15), fill=RED)
    text_block(d, 28, 972,
               "Ex-Trump adviser John Bolton jailed for six months  ·  "
               "OpenAI and Anthropic say their models found flaws in internet "
               "encryption  ·  Bitcoin falls below $41,000  ·  UK spy chief: "
               "more than 600,000 Russian troops killed in Ukraine",
               font(SANS, 15), INK, 968, leading=20)
    return img


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(here, "entry.png")
    draw().save(out, "PNG")
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
