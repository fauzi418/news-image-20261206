#!/usr/bin/env python3
"""Compose the front page: Sunday 6 December 2026 world news in one image.

Three layout variants over eight realistic 3D-rendered scenes — every main
story carries its own scene — and the same twelve verified stories,
reworded in sharper newspaper English; every name, number and place
unchanged.

  A  classic broadsheet — big masthead, one dominant hero, tidy columns
  B  picture magazine   — large scenes dominate, short strong headlines
  C  modern dark cover  — dark ground, cinematic hero, bold accents

render() writes variant A (the entry image); render_all() writes all three.
"""

import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "assets")

W = H = 1024
MARGIN = 34
PAPER = (250, 247, 240)
INK = (24, 26, 32)
MUTED = (84, 88, 98)
NAVY = (16, 32, 58)
RED = (172, 32, 38)
RULE = (196, 190, 178)
DARK = (15, 18, 24)
CARD = (28, 33, 43)
WHITE = (245, 246, 248)
GREY = (172, 179, 192)
ACCENT = (232, 64, 64)

SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SERIF_I = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"

HERO = ("FORT HOOD, TEXAS · UNITED STATES",
        "Fort Hood gunman put to death by firing squad",
        "Nidal Hasan, who murdered 13 people at the Texas base in 2009, "
        "was executed on Saturday — the first US military firing-squad "
        "execution since 1945.")
PAKISTAN = ("PAKISTAN", "Eight hostages killed as gunmen storm mine",
            "Gunmen seized the Reko Diq mine and killed eight hostages; "
            "every attacker died too.")
CHINA = ("CHINA", "26 dead as lorry fire fills tunnel",
         "A lorry caught fire inside an expressway tunnel in the east, "
         "state media reported.")
HORMUZ = ("STRAIT OF HORMUZ", "US F-16 lost over the strait; pilot safe",
          "The jet came down near the Strait of Hormuz, and early signs "
          "point to friendly fire, US officials said.")
WASHINGTON = ("WASHINGTON", "Trump hands Waltz the White House podium",
              "UN ambassador Mike Waltz becomes press secretary from "
              "1 January.")
BEIRUT = ("BEIRUT", "Hezbollah vows to keep protesting",
          "A fifth day of unrest as the group presses Lebanon's "
          "government over its weapons.")
F1 = ("ABU DHABI GRAND PRIX", "Hadjar snatches a maiden pole",
      "Isack Hadjar starts the finale from the front — his first "
      "Formula 1 pole.")
BRENTFORD = ("PREMIER LEAGUE", "Thiago's late strike denies City",
             "Igor Thiago cancelled out Erling Haaland's opener as "
             "Brentford held Manchester City 1–1.")
ALSO = ("John Bolton, once Trump's adviser, jailed for six months  ·  "
        "OpenAI and Anthropic say their models found cracks in internet "
        "encryption  ·  Bitcoin slips below $41,000  ·  More than 600,000 "
        "Russian troops killed in Ukraine, Britain's spy chief says")


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    lines, line = [], ""
    for word in text.split():
        trial = word if not line else line + " " + word
        if draw.textlength(trial, font=fnt) <= width:
            line = trial
        else:
            lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


def block(draw, x, y, width, text, fnt, fill, leading):
    for line in wrap(draw, text, fnt, width):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def scene(page, name, x, y, width, height, focus=0.5):
    """Paste an asset cropped to fill the box; focus 0=top, 1=bottom."""
    img = Image.open(os.path.join(ASSETS, name)).convert("RGB")
    scale = max(width / img.width, height / img.height)
    img = img.resize((round(img.width * scale), round(img.height * scale)),
                     Image.LANCZOS)
    left = (img.width - width) // 2
    top = round((img.height - height) * focus)
    page.paste(img.crop((left, top, left + width, top + height)), (x, y))
    return y + height


def rule(draw, x0, x1, y, fill=RULE, width=1):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


def story(draw, x, y, width, item, head_size=23, dark=False):
    kick, headline, body = item
    draw.text((x, y), kick, font=font(SANS_B, 13),
              fill=ACCENT if dark else RED)
    y += 18
    y = block(draw, x, y, width, headline, font(SERIF_B, head_size),
              WHITE if dark else INK, head_size + 3)
    y += 2
    y = block(draw, x, y, width, body, font(SERIF, 15),
              GREY if dark else MUTED, 20)
    return y


def pictured(page, draw, x, y, width, img, img_h, item,
             head_size=23, dark=False, focus=0.5):
    """A story with its own scene above the text."""
    y = scene(page, img, x, y, width, img_h, focus=focus)
    return story(draw, x, y + 6, width, item, head_size=head_size,
                 dark=dark)


def also_today(draw, y, dark=False):
    rule(draw, MARGIN, W - MARGIN, y, fill=CARD if dark else RULE)
    y += 8
    draw.text((MARGIN, y), "ALSO TODAY", font=font(SANS_B, 13),
              fill=ACCENT if dark else RED)
    y += 18
    return block(draw, MARGIN, y, W - 2 * MARGIN, ALSO, font(SERIF, 15),
                 WHITE if dark else INK, 20)


def columns(n, gap=20):
    width = (W - 2 * MARGIN - gap * (n - 1)) // n
    return width, [MARGIN + i * (width + gap) for i in range(n)]


# ---------------------------------------------------------------- variant A
def build_a():
    page = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(page)
    d.rectangle([0, 0, W, 84], fill=NAVY)
    d.text((MARGIN, 16), "THE WORLD TODAY", font=font(SERIF_B, 50),
           fill=(255, 255, 255))
    date = "SUNDAY 6 DECEMBER 2026"
    f = font(SANS_B, 19)
    d.text((W - MARGIN - d.textlength(date, font=f), 20), date, font=f,
           fill=(255, 255, 255))
    sub = "The day's world news in one picture"
    f = font(SERIF_I, 17)
    d.text((W - MARGIN - d.textlength(sub, font=f), 48), sub, font=f,
           fill=(196, 206, 224))
    d.rectangle([0, 84, W, 88], fill=RED)

    top = 100
    hero_w = 592
    rail_x = MARGIN + hero_w + 26
    rail_w = W - MARGIN - rail_x

    d.text((MARGIN, top), HERO[0], font=font(SANS_B, 15), fill=RED)
    y = block(d, MARGIN, top + 21, hero_w, HERO[1], font(SERIF_B, 39),
              INK, 45)
    y = block(d, MARGIN, y + 3, hero_w, HERO[2], font(SERIF, 18),
              MUTED, 24)
    y = scene(page, "hero.jpg", MARGIN, y + 8, hero_w, 138, focus=0.22)
    d.text((MARGIN, y + 4), "Dawn over Fort Hood, Texas.",
           font=font(SERIF_I, 15), fill=MUTED)
    hero_bottom = y + 23

    y = pictured(page, d, rail_x, top, rail_w, "mine.jpg", 80,
                 PAKISTAN, head_size=24, focus=0.45)
    rule(d, rail_x, rail_x + rail_w, y + 8)
    rail_bottom = pictured(page, d, rail_x, y + 15, rail_w, "tunnel.jpg",
                           80, CHINA, head_size=24, focus=0.55)

    mid = max(hero_bottom, rail_bottom) + 10
    rule(d, MARGIN, W - MARGIN, mid, fill=INK, width=2)
    mid += 11
    col_w, xs = columns(3, gap=22)
    ends = [
        pictured(page, d, xs[0], mid, col_w, "f16.jpg", 88, HORMUZ,
                 head_size=23, focus=0.3),
        pictured(page, d, xs[1], mid, col_w, "whitehouse.jpg", 88,
                 WASHINGTON, head_size=23, focus=0.4),
        pictured(page, d, xs[2], mid, col_w, "beirut.jpg", 88, BEIRUT,
                 head_size=23, focus=0.45),
    ]

    sy = max(ends) + 10
    rule(d, MARGIN, W - MARGIN, sy, fill=INK, width=2)
    d.text((MARGIN, sy + 8), "SPORT", font=font(SANS_B, 13), fill=RED)
    sy += 28
    half, xs = columns(2, gap=22)
    e1 = pictured(page, d, xs[0], sy, half, "f1.jpg", 92, F1,
                  head_size=23, focus=0.45)
    e2 = pictured(page, d, xs[1], sy, half, "football.jpg", 92,
                  BRENTFORD, head_size=23, focus=0.45)
    also_today(d, max(e1, e2) + 9)
    return page


# ---------------------------------------------------------------- variant B
def build_b():
    page = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(page)

    d.rectangle([0, 0, W, 62], fill=NAVY)
    d.text((MARGIN, 12), "THE WORLD TODAY", font=font(SERIF_B, 37),
           fill=(255, 255, 255))
    date = "SUNDAY 6 DECEMBER 2026"
    f = font(SANS_B, 18)
    d.text((W - MARGIN - d.textlength(date, font=f), 23), date, font=f,
           fill=(255, 255, 255))
    d.rectangle([0, 62, W, 66], fill=RED)

    # Full-bleed hero scene, headline in a navy band at its foot
    scene(page, "hero.jpg", 0, 66, W, 184, focus=0.3)
    d.rectangle([0, 250, W, 328], fill=NAVY)
    d.text((MARGIN, 258), HERO[0], font=font(SANS_B, 13),
           fill=(255, 150, 150))
    block(d, MARGIN, 278, W - 2 * MARGIN, HERO[1], font(SERIF_B, 32),
          (255, 255, 255), 38)

    # Three scenes across, then two, then the sport pair
    y = 338
    col_w, xs = columns(3, gap=18)
    ends = [
        pictured(page, d, xs[0], y, col_w, "mine.jpg", 96, PAKISTAN,
                 head_size=22, focus=0.45),
        pictured(page, d, xs[1], y, col_w, "tunnel.jpg", 96, CHINA,
                 head_size=22, focus=0.55),
        pictured(page, d, xs[2], y, col_w, "f16.jpg", 96, HORMUZ,
                 head_size=22, focus=0.3),
    ]
    y = max(ends) + 9
    rule(d, MARGIN, W - MARGIN, y, fill=INK, width=2)
    y += 10
    half, xs = columns(2, gap=20)
    e1 = pictured(page, d, xs[0], y, half, "whitehouse.jpg", 92,
                  WASHINGTON, head_size=22, focus=0.4)
    e2 = pictured(page, d, xs[1], y, half, "beirut.jpg", 92, BEIRUT,
                  head_size=22, focus=0.45)
    y = max(e1, e2) + 9
    rule(d, MARGIN, W - MARGIN, y, fill=INK, width=2)
    d.text((MARGIN, y + 7), "SPORT", font=font(SANS_B, 13), fill=RED)
    y += 26
    e1 = pictured(page, d, xs[0], y, half, "f1.jpg", 74, F1,
                  head_size=22, focus=0.45)
    e2 = pictured(page, d, xs[1], y, half, "football.jpg", 74,
                  BRENTFORD, head_size=22, focus=0.45)
    also_today(d, max(e1, e2) + 8)
    return page


# ---------------------------------------------------------------- variant C
def build_c():
    page = Image.new("RGB", (W, H), DARK)
    d = ImageDraw.Draw(page)
    d.text((MARGIN, 22), "THE WORLD", font=font(SANS_B, 42), fill=WHITE)
    tw = d.textlength("THE WORLD ", font=font(SANS_B, 42))
    d.text((MARGIN + tw, 22), "TODAY", font=font(SANS_B, 42), fill=ACCENT)
    date = "SUNDAY · 6 DECEMBER 2026"
    f = font(SANS_B, 17)
    d.text((W - MARGIN - d.textlength(date, font=f), 36), date, font=f,
           fill=GREY)
    d.rectangle([MARGIN, 80, W - MARGIN, 83], fill=ACCENT)

    # Cinematic hero with headline over a dark foot band
    y = scene(page, "hero.jpg", MARGIN, 94, W - 2 * MARGIN, 184, focus=0.3)
    d.rectangle([MARGIN, y, W - MARGIN, y + 84], fill=CARD)
    d.text((MARGIN + 18, y + 10), HERO[0], font=font(SANS_B, 13),
           fill=ACCENT)
    block(d, MARGIN + 18, y + 30, W - 2 * MARGIN - 36, HERO[1],
          font(SANS_B, 30), WHITE, 36)
    y += 96

    col_w, xs = columns(3, gap=18)
    ends = [
        pictured(page, d, xs[0], y, col_w, "mine.jpg", 88, PAKISTAN,
                 head_size=22, dark=True, focus=0.45),
        pictured(page, d, xs[1], y, col_w, "tunnel.jpg", 88, CHINA,
                 head_size=22, dark=True, focus=0.55),
        pictured(page, d, xs[2], y, col_w, "f16.jpg", 88, HORMUZ,
                 head_size=22, dark=True, focus=0.3),
    ]
    y = max(ends) + 12
    half, xs = columns(2, gap=20)
    e1 = pictured(page, d, xs[0], y, half, "whitehouse.jpg", 86,
                  WASHINGTON, head_size=22, dark=True, focus=0.4)
    e2 = pictured(page, d, xs[1], y, half, "beirut.jpg", 86, BEIRUT,
                  head_size=22, dark=True, focus=0.45)
    y = max(e1, e2) + 12
    e1 = pictured(page, d, xs[0], y, half, "f1.jpg", 72, F1,
                  head_size=22, dark=True, focus=0.45)
    e2 = pictured(page, d, xs[1], y, half, "football.jpg", 72,
                  BRENTFORD, head_size=22, dark=True, focus=0.45)
    also_today(d, max(e1, e2) + 9, dark=True)
    return page


BUILDERS = {"a": build_a, "b": build_b, "c": build_c}


def render(out_path):
    BUILDERS["a"]().save(out_path, "PNG", optimize=True)
    return out_path


def render_all():
    paths = []
    for key, build in BUILDERS.items():
        path = os.path.join(HERE, "variant-%s.png" % key)
        build().save(path, "PNG", optimize=True)
        paths.append(path)
    return paths


if __name__ == "__main__":
    for path in render_all():
        print(path)
    print(render(os.path.join(HERE, "entry.png")))
