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

import math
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
    # Soft drop shadow: two offset layers in colours pre-blended
    # against the paper, fading outwards.
    d.rounded_rectangle([x + 1, y + 4, x + w + 1, y + h + 4], radius=6,
                        fill=(231, 226, 215))
    d.rounded_rectangle([x + 2, y + 8, x + w + 2, y + h + 8], radius=6,
                        fill=(238, 233, 222))
    d.rounded_rectangle([x, y, x + w, y + h], radius=6,
                        fill=CARD, outline=INK, width=2)


def lighten(c, f):
    """Move a colour `f` of the way towards white."""
    return tuple(int(v + (255 - v) * f) for v in c)


def star(d, cx, cy, ro, ri, fill):
    """A five-pointed star centred on (cx, cy)."""
    pts = []
    for i in range(10):
        r = ro if i % 2 == 0 else ri
        a = -math.pi / 2 + i * math.pi / 5
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d.polygon(pts, fill=fill)


def vgrad(d, x, y, w, h, top, bottom):
    """Vertical gradient bands, top colour to bottom colour."""
    for i in range(h):
        t = i / max(1, h - 1)
        c = tuple(int(top[j] + (bottom[j] - top[j]) * t) for j in range(3))
        d.line([x, y + i, x + w, y + i], fill=c)


def cloud(d, cx, cy, s):
    """A soft little cloud: overlapping white ellipses."""
    for dx, dy, r in ((-1.1, 0.15, 0.55), (0, -0.25, 0.7),
                      (1.1, 0.15, 0.55), (0, 0.25, 0.8)):
        d.ellipse([cx + dx * s - r * s, cy + dy * s - r * s * 0.6,
                   cx + dx * s + r * s, cy + dy * s + r * s * 0.6],
                  fill=(255, 255, 255))


# ---------------------------------------------------------------- icons
# Each icon draws a small scene inside its box: layered shapes, soft
# gradients and shading so it reads as a real place or object, not a
# flat pictogram. Helpers above (star, vgrad, cloud, sheen) do the
# heavy lifting.

def icon_flag(img, d, x, y, w, h):
    """A US flag on a pole, drawn as real waving cloth.

    The flag is first painted flat on a 2x layer (13 stripes, canton,
    50 five-pointed stars), then warped by a cloth wave whose
    amplitude grows from the hoist (pinned to the pole) to the fly
    end, and shaded fold by fold so the stripes and stars bend with
    the fabric instead of lying flat. No alpha is used anywhere:
    Pillow does not blend alpha on RGBA, so every colour is
    pre-blended by hand.
    """
    # Pole with a highlight edge; the brass finial is drawn last so
    # it sits on top of the cloth.
    d.rectangle([x, y, x + 5, y + h], fill=(110, 100, 86))
    d.rectangle([x + 1, y, x + 2, y + h], fill=(168, 156, 128))
    fx, fy, fw, fh = x + 8, y + 4, w - 8, h - 8
    SS = 2
    W3, H3 = fw * SS, fh * SS
    flat = Image.new("RGB", (W3, H3))
    fd = ImageDraw.Draw(flat)
    stripe = H3 / 13.0
    for i in range(13):
        c = (178, 34, 52) if i % 2 == 0 else (245, 245, 240)
        fd.rectangle([0, i * stripe, W3, (i + 1) * stripe], fill=c)
    cw, ch = W3 * 0.4, stripe * 7
    fd.rectangle([0, 0, cw, ch], fill=(28, 48, 96))
    # 9 rows of five-pointed stars, alternating 6 and 5.
    for r in range(9):
        n = 6 if r % 2 == 0 else 5
        for cix in range(n):
            if n == 6:
                cx = cw * (cix + 0.5) / 6.0
            else:
                cx = cw * (cix + 1) / 6.0
            cy = ch * (r + 0.5) / 9.0
            star(fd, cx, cy, 3.4 * SS, 1.4 * SS, (245, 245, 240))
    # Warp the flat cloth. For each output pixel, sample the flat
    # flag at a displaced position: the cloth ripples vertically,
    # hardest at the fly end, and the ripple drifts slowly down the
    # flag so the folds run diagonally, like a flag in the wind.
    warped = Image.new("RGB", (W3, H3))
    src = flat.load()
    dst = warped.load()
    A0 = 0.055 * H3
    for py in range(H3):
        v = py / H3
        for px in range(W3):
            u = px / W3
            amp = A0 * (0.15 + 0.85 * u * u)
            ph = 2 * math.pi * (1.7 * u + 0.30 * v) + 0.5
            dy = amp * math.sin(ph) + 0.012 * H3 * u * u
            dx = 0.35 * A0 * math.sin(
                2 * math.pi * (0.9 * u + 0.45 * v) + 1.2) * u
            ix = min(max(int(round(px - dx)), 0), W3 - 1)
            iy = min(max(int(round(py - dy)), 0), H3 - 1)
            r, g, b = src[ix, iy]
            # Fold shading: the slope of the wave catches the light
            # on one side of each fold and falls into shadow on the
            # other; the effect strengthens toward the fly end.
            sh = 1.0 + 0.30 * math.cos(ph) * (0.3 + 0.7 * u)
            # A touch of top light, a touch of shade at the foot.
            sh *= 1.0 + 0.05 * (1 - v) - 0.04 * v
            # Fabric weave: every third thread a shade darker, plus
            # a deterministic speckle so the cloth has grain.
            weave = 0.97 if (py % 3 == 0) else 1.0
            hs = ((px * 374761393 + py * 668265263) ^
                  (px * py * 974634)) & 0xFF
            nz = 1.0 + (hs - 128) / 128.0 * 0.035
            f = sh * weave * nz
            dst[px, py] = (max(0, min(255, int(r * f))),
                           max(0, min(255, int(g * f))),
                           max(0, min(255, int(b * f))))
    img.paste(warped.resize((fw, fh), Image.LANCZOS), (fx, fy))
    # Brass finial on top of the pole.
    d.ellipse([x - 2, y - 6, x + 12, y + 6], fill=GOLD)
    d.ellipse([x, y - 4, x + 6, y + 2], fill=(232, 196, 110))


def icon_mine(d, x, y, w, h):
    """A real rocky mountain: faceted slopes, jagged snow, a lit
    mine mouth with cart rails."""
    vgrad(d, x, y, w, int(h * 0.42), (216, 228, 234), (234, 228, 212))
    # Low sun glow, top right.
    d.ellipse([x + w * 0.72 - 8, y + 2, x + w * 0.72 + 8, y + 14],
              fill=(252, 240, 200))
    # Far ridge, snow-dusted peak.
    d.polygon([(x, y + h * 0.52), (x + w * 0.34, y + h * 0.14),
               (x + w * 0.66, y + h * 0.46), (x + w, y + h * 0.34),
               (x + w, y + h), (x, y + h)], fill=(116, 118, 130))
    d.polygon([(x + w * 0.34, y + h * 0.14), (x + w * 0.26, y + h * 0.26),
               (x + w * 0.34, y + h * 0.22), (x + w * 0.42, y + h * 0.28)],
              fill=(238, 238, 234))
    # Near mountain: dark rocky slope, faceted.
    d.polygon([(x, y + h), (x + w * 0.44, y + 2),
               (x + w, y + h * 0.28), (x + w, y + h)],
              fill=(52, 54, 64))
    # Sunlit facets on the left face.
    d.polygon([(x + w * 0.44, y + 2), (x + w * 0.30, y + h * 0.34),
               (x + w * 0.40, y + h * 0.52), (x + w * 0.46, y + h * 0.26)],
              fill=(96, 98, 110))
    d.polygon([(x + w * 0.44, y + 2), (x + w * 0.58, y + h * 0.30),
               (x + w * 0.52, y + h * 0.55), (x + w * 0.46, y + h * 0.26)],
              fill=(70, 72, 84))
    # Shadowed gully on the right face.
    d.polygon([(x + w * 0.62, y + h * 0.22), (x + w * 0.78, y + h * 0.34),
               (x + w * 0.72, y + h * 0.62), (x + w * 0.60, y + h * 0.48)],
              fill=(40, 42, 52))
    # Jagged snow cap on the peak, shaded on its right side.
    d.polygon([(x + w * 0.44, y + 2), (x + w * 0.34, y + h * 0.16),
               (x + w * 0.40, y + h * 0.12), (x + w * 0.44, y + h * 0.18),
               (x + w * 0.50, y + h * 0.13), (x + w * 0.54, y + h * 0.20)],
              fill=(244, 244, 240))
    d.polygon([(x + w * 0.44, y + 2), (x + w * 0.50, y + h * 0.13),
               (x + w * 0.54, y + h * 0.20), (x + w * 0.48, y + h * 0.22)],
              fill=(212, 220, 230))
    # A second, lower snow patch.
    d.polygon([(x + w * 0.66, y + h * 0.30), (x + w * 0.72, y + h * 0.36),
               (x + w * 0.70, y + h * 0.42), (x + w * 0.64, y + h * 0.38)],
              fill=(232, 234, 232))
    # Scree speckle on the slopes (deterministic).
    for i in range(26):
        hs = (i * 7919 + 13) % 100
        sx = x + w * (0.06 + 0.88 * ((i * 37) % 100) / 100.0)
        sy = y + h * (0.30 + 0.62 * ((i * 53) % 100) / 100.0)
        c = (96, 96, 104) if hs < 50 else (38, 40, 50)
        d.ellipse([sx, sy, sx + 2, sy + 1], fill=c)
    # Mine entrance: timber-framed arch, warm glow, cart rails.
    ex, ey, ew, eh = x + w * 0.28, y + h * 0.56, w * 0.36, h * 0.44
    d.ellipse([ex - 5, ey - 7, ex + ew + 5, ey + eh + 2],
              fill=(232, 176, 96))
    d.ellipse([ex - 2, ey - 3, ex + ew + 2, ey + eh],
              fill=(248, 204, 128))
    d.rectangle([ex - 2, ey, ex + ew + 2, ey + eh], fill=(74, 56, 40))
    for py in (0.25, 0.55, 0.85):
        d.line([ex - 2, ey + eh * py, ex + ew + 2, ey + eh * py],
               fill=(58, 44, 32), width=1)
    d.pieslice([ex, ey, ex + ew, ey + eh * 1.7], 180, 360, fill=(14, 12, 16))
    d.rectangle([ex, ey + eh * 0.55, ex + ew, ey + eh], fill=(14, 12, 16))
    d.ellipse([ex + ew * 0.30, ey + eh * 0.50, ex + ew * 0.70,
               ey + eh * 0.90], fill=(255, 226, 150))
    # Light spill on the ground in front of the mouth: wide and flat,
    # so it reads as lamplight on stone, not a solid shape.
    d.ellipse([ex - 6, ey + eh - 1, ex + ew + 10, ey + eh + 4],
              fill=(200, 152, 84))
    # Cart rails leading out, bottom left.
    d.line([ex + 2, ey + eh, x + w * 0.06, y + h - 2],
           fill=(30, 28, 26), width=1)
    d.line([ex + ew - 4, ey + eh, x + w * 0.30, y + h - 2],
           fill=(30, 28, 26), width=1)
    # Stony foreground.
    d.rectangle([x, y + h - 3, x + w, y + h], fill=(96, 82, 66))
    for sx, sy, sr in ((0.10, 0.90, 3), (0.84, 0.93, 4), (0.66, 0.88, 2)):
        d.ellipse([x + w * sx, y + h * sy, x + w * sx + sr,
                   y + h * sy + sr - 1], fill=(70, 60, 50))


def icon_fire(d, x, y, w, h):
    """A lorry fire inside a tunnel mouth: layered flames, drifting
    smoke, firelight on concrete and asphalt."""
    vgrad(d, x, y, w, h, (38, 38, 44), (20, 20, 24))
    # Tunnel mouth: concrete ring with speckle, dark bore.
    d.pieslice([x + w * 0.08, y + h * 0.20, x + w * 0.92, y + h * 1.12],
               180, 360, fill=(100, 98, 104))
    for i in range(14):
        hs = (i * 104729 + 7) % 100
        sx = x + w * (0.12 + 0.76 * ((i * 41) % 100) / 100.0)
        sy = y + h * (0.24 + 0.22 * ((i * 29) % 100) / 100.0)
        d.ellipse([sx, sy, sx + 2, sy + 1],
                  fill=(78, 76, 82) if hs < 50 else (118, 116, 122))
    d.pieslice([x + w * 0.17, y + h * 0.28, x + w * 0.83, y + h * 1.04],
               180, 360, fill=(14, 14, 18))
    # Deeper, darker upper bore.
    d.pieslice([x + w * 0.22, y + h * 0.32, x + w * 0.78, y + h * 0.80],
               180, 360, fill=(8, 8, 12))
    # Warm glow spilling from the bore: layered, brightest low.
    d.ellipse([x + w * 0.18, y + h * 0.38, x + w * 0.82, y + h * 0.92],
              fill=(196, 104, 44))
    d.ellipse([x + w * 0.26, y + h * 0.48, x + w * 0.74, y + h * 0.88],
              fill=(232, 150, 80))
    d.ellipse([x + w * 0.34, y + h * 0.58, x + w * 0.66, y + h * 0.84],
              fill=(250, 196, 96))
    # Firelight kissing the ring's lower inner edge.
    d.arc([x + w * 0.17, y + h * 0.28, x + w * 0.83, y + h * 1.04],
          200, 340, fill=(232, 150, 80), width=2)
    # The lorry, a dark shape at the base of the flames.
    d.rectangle([x + w * 0.30, y + h * 0.62, x + w * 0.62, y + h * 0.82],
                fill=(16, 16, 20))
    d.rectangle([x + w * 0.34, y + h * 0.64, x + w * 0.46, y + h * 0.70],
                fill=(64, 74, 88))
    # Flames: three tongues, each layered outer/mid/core, asymmetric.
    # Left tongue, leaning left.
    d.polygon([(x + w * 0.28, y + h * 0.82), (x + w * 0.31, y + h * 0.52),
               (x + w * 0.35, y + h * 0.30), (x + w * 0.40, y + h * 0.56),
               (x + w * 0.44, y + h * 0.82)], fill=ORANGE)
    d.polygon([(x + w * 0.31, y + h * 0.82), (x + w * 0.34, y + h * 0.60),
               (x + w * 0.36, y + h * 0.44), (x + w * 0.40, y + h * 0.62),
               (x + w * 0.42, y + h * 0.82)], fill=FLAME_Y)
    d.polygon([(x + w * 0.34, y + h * 0.82), (x + w * 0.36, y + h * 0.66),
               (x + w * 0.37, y + h * 0.56), (x + w * 0.39, y + h * 0.82)],
              fill=(250, 226, 130))
    # Middle tongue, tallest.
    d.polygon([(x + w * 0.40, y + h * 0.82), (x + w * 0.43, y + h * 0.48),
               (x + w * 0.48, y + h * 0.16), (x + w * 0.54, y + h * 0.22),
               (x + w * 0.56, y + h * 0.50), (x + w * 0.60, y + h * 0.82)],
              fill=ORANGE)
    d.polygon([(x + w * 0.44, y + h * 0.82), (x + w * 0.47, y + h * 0.58),
               (x + w * 0.50, y + h * 0.34), (x + w * 0.54, y + h * 0.60),
               (x + w * 0.57, y + h * 0.82)], fill=FLAME_Y)
    d.polygon([(x + w * 0.48, y + h * 0.82), (x + w * 0.49, y + h * 0.66),
               (x + w * 0.51, y + h * 0.52), (x + w * 0.53, y + h * 0.82)],
              fill=(250, 226, 130))
    # Right tongue, shorter.
    d.polygon([(x + w * 0.56, y + h * 0.82), (x + w * 0.59, y + h * 0.58),
               (x + w * 0.64, y + h * 0.34), (x + w * 0.68, y + h * 0.60),
               (x + w * 0.72, y + h * 0.82)], fill=ORANGE)
    d.polygon([(x + w * 0.60, y + h * 0.82), (x + w * 0.62, y + h * 0.64),
               (x + w * 0.65, y + h * 0.50), (x + w * 0.68, y + h * 0.82)],
              fill=FLAME_Y)
    # Embers rising off the flames.
    for ex2, ey2, er in ((0.36, 0.24, 1), (0.52, 0.12, 2), (0.66, 0.28, 1)):
        d.ellipse([x + w * ex2 - er, y + h * ey2 - er,
                   x + w * ex2 + er, y + h * ey2 + er],
                  fill=(250, 196, 96))
    # Smoke curling up: dark base, lighter top, drifting left.
    for sx, sy, sr in ((0.30, 0.16, 7), (0.50, 0.09, 9), (0.70, 0.17, 6)):
        d.ellipse([x + w * sx - sr, y + h * sy - sr * 0.6,
                   x + w * sx + sr, y + h * sy + sr * 0.8],
                  fill=(104, 102, 106))
        d.ellipse([x + w * sx - sr * 0.7, y + h * sy - sr * 0.7,
                   x + w * sx + sr * 0.6, y + h * sy + sr * 0.2],
                  fill=(172, 170, 172))
    # Road at the foot of the tunnel, firelit.
    d.rectangle([x, y + h - 6, x + w, y + h], fill=(30, 30, 34))
    d.ellipse([x + w * 0.30, y + h - 5, x + w * 0.70, y + h - 1],
              fill=(120, 70, 40))
    d.line([x + 6, y + h - 3, x + w - 6, y + h - 3],
           fill=(220, 200, 120), width=1)


def icon_jet(d, x, y, w, h):
    """An F-16 over the sea at golden hour, pilot under a parachute.

    Layered like a real scene: warm sky with sun glow and shaded
    clouds, a glittering sea, a shaded F-16 with canopy, intake,
    afterburner and panel lines, and a segmented parachute with
    shroud lines and a pilot below it. No alpha anywhere.
    """
    # Sky: warm late-afternoon gradient, sun glow top right.
    vgrad(d, x, y, w, int(h * 0.68), (178, 206, 232), (244, 228, 198))
    sx, sy = x + w * 0.80, y + h * 0.16
    for r, c in ((30, (250, 236, 200)), (20, (252, 244, 214)),
                 (12, (255, 250, 230))):
        d.ellipse([sx - r, sy - r * 0.8, sx + r, sy + r * 0.8], fill=c)
    # Clouds with shaded undersides.
    cloud(d, x + w * 0.14, y + h * 0.14, 24)
    d.ellipse([x + w * 0.14 - 16, y + h * 0.14 + 4, x + w * 0.14 + 16,
               y + h * 0.14 + 12], fill=(206, 216, 226))
    cloud(d, x + w * 0.52, y + h * 0.08, 16)
    d.ellipse([x + w * 0.52 - 10, y + h * 0.08 + 3, x + w * 0.52 + 10,
               y + h * 0.08 + 9], fill=(210, 218, 228))
    # Sea: deep gradient, bright horizon, sun glitter, wave marks.
    sy0 = y + int(h * 0.68)
    vgrad(d, x, sy0, w, y + h - sy0, (72, 134, 172), (28, 66, 104))
    d.rectangle([x, sy0, x + w, sy0 + 2], fill=(150, 190, 216))
    for gx, gl in ((0.68, 26), (0.76, 18), (0.84, 12), (0.72, 10)):
        d.line([x + w * gx, sy0 + 7, x + w * gx + gl, sy0 + 7],
               fill=(244, 208, 140), width=2)
    for wx, wy, wl in ((0.06, 0.80, 0.16), (0.42, 0.86, 0.20),
                       (0.24, 0.92, 0.14), (0.66, 0.90, 0.12),
                       (0.86, 0.82, 0.10)):
        d.line([x + w * wx, y + h * wy, x + w * (wx + wl), y + h * wy],
               fill=(176, 210, 232), width=2)
    # F-16 in side profile, nose right. Fuselage ~0.78w long.
    jx, jy = x + w * 0.06, y + h * 0.30
    fw = w * 0.78
    # Afterburner: layered flame at the tail tip, blue diamond core.
    d.ellipse([jx - 14, jy + 2, jx + 6, jy + 18], fill=(236, 128, 52))
    d.ellipse([jx - 9, jy + 5, jx + 5, jy + 15], fill=(250, 196, 96))
    d.ellipse([jx - 4, jy + 7, jx + 4, jy + 13], fill=(255, 232, 160))
    d.polygon([(jx - 2, jy + 6), (jx + 3, jy + 10), (jx - 2, jy + 14),
               (jx - 6, jy + 10)], fill=(110, 175, 225))
    # Main fuselage: grey-blue with a darker spine and belly shade.
    d.polygon([(jx, jy + 4), (jx + fw * 0.30, jy - 1),
               (jx + fw * 0.62, jy + 2), (jx + fw * 0.92, jy + 6),
               (jx + fw, jy + 9), (jx + fw * 0.88, jy + 12),
               (jx + fw * 0.40, jy + 16), (jx + fw * 0.08, jy + 13),
               (jx, jy + 11)], fill=(88, 97, 112))
    # Top highlight along the spine.
    d.polygon([(jx + fw * 0.06, jy + 4), (jx + fw * 0.32, jy),
               (jx + fw * 0.62, jy + 3), (jx + fw * 0.90, jy + 7),
               (jx + fw * 0.62, jy + 5), (jx + fw * 0.30, jy + 3),
               (jx + fw * 0.06, jy + 6)], fill=(158, 168, 186))
    # Belly shade.
    d.polygon([(jx, jy + 11), (jx + fw * 0.08, jy + 13),
               (jx + fw * 0.40, jy + 16), (jx + fw * 0.88, jy + 12),
               (jx + fw * 0.84, jy + 14), (jx + fw * 0.40, jy + 18),
               (jx + fw * 0.08, jy + 15)], fill=(54, 61, 76))
    # Panel lines across the fuselage.
    for px in (0.28, 0.55):
        d.line([jx + fw * px, jy + 3, jx + fw * (px - 0.02), jy + 14],
               fill=(70, 78, 92), width=1)
    # Nose tip and pitot tube.
    d.polygon([(jx + fw * 0.94, jy + 7), (jx + fw, jy + 9),
               (jx + fw * 0.94, jy + 11)], fill=(64, 71, 86))
    d.line([jx + fw, jy + 9, jx + fw + 10, jy + 9], fill=(70, 78, 92),
           width=2)
    # Canopy: bubble with sky reflection, bright glint on top.
    d.polygon([(jx + fw * 0.50, jy + 1), (jx + fw * 0.60, jy - 2),
               (jx + fw * 0.66, jy + 1), (jx + fw * 0.64, jy + 6),
               (jx + fw * 0.52, jy + 6)], fill=(150, 186, 212))
    d.polygon([(jx + fw * 0.50, jy + 1), (jx + fw * 0.60, jy - 2),
               (jx + fw * 0.66, jy + 1), (jx + fw * 0.64, jy + 3),
               (jx + fw * 0.52, jy + 3)], fill=(206, 226, 238))
    d.line([jx + fw * 0.53, jy + 1, jx + fw * 0.60, jy - 1],
           fill=(255, 255, 255), width=1)
    # Intake under the fuselage.
    d.polygon([(jx + fw * 0.42, jy + 14), (jx + fw * 0.56, jy + 14),
               (jx + fw * 0.54, jy + 19), (jx + fw * 0.44, jy + 19)],
              fill=(28, 32, 40))
    # Vertical tail fin, swept back, with a red band near the top.
    d.polygon([(jx + fw * 0.04, jy + 3), (jx + fw * 0.10, jy - 14),
               (jx + fw * 0.17, jy - 13), (jx + fw * 0.16, jy + 2)],
              fill=(64, 71, 86))
    d.polygon([(jx + fw * 0.085, jy - 9), (jx + fw * 0.115, jy - 13),
               (jx + fw * 0.135, jy - 12), (jx + fw * 0.105, jy - 8)],
              fill=(178, 34, 52))
    # Ventral fins below the tail.
    d.polygon([(jx + fw * 0.06, jy + 13), (jx + fw * 0.10, jy + 24),
               (jx + fw * 0.14, jy + 13)], fill=(58, 64, 78))
    # Main wing, swept back, with a leading-edge highlight.
    d.polygon([(jx + fw * 0.34, jy + 8), (jx + fw * 0.52, jy + 5),
               (jx + fw * 0.64, jy + 26), (jx + fw * 0.46, jy + 25)],
              fill=(70, 78, 94))
    d.line([jx + fw * 0.34, jy + 8, jx + fw * 0.52, jy + 5],
           fill=(170, 180, 196), width=2)
    # Wingtip missile.
    d.line([jx + fw * 0.60, jy + 24, jx + fw * 0.66, jy + 25],
           fill=(40, 44, 52), width=3)
    # Horizontal stabilator at the tail.
    d.polygon([(jx + fw * 0.02, jy + 10), (jx + fw * 0.12, jy + 8),
               (jx + fw * 0.18, jy + 18), (jx + fw * 0.08, jy + 18)],
              fill=(64, 71, 86))
    # Star-and-bars roundel on the rear fuselage.
    rx, ry = jx + fw * 0.24, jy + 9
    d.ellipse([rx - 5, ry - 5, rx + 5, ry + 5], fill=(240, 240, 234))
    d.ellipse([rx - 4, ry - 4, rx + 4, ry + 4], fill=(40, 62, 110))
    star(d, rx, ry, 3.2, 1.3, (240, 240, 234))
    # Parachute: segmented canopy, shroud lines, pilot.
    px, py = x + w * 0.76, y + h * 0.50
    for i, c in enumerate(((240, 240, 234), (232, 118, 48),
                           (240, 240, 234), (232, 118, 48),
                           (240, 240, 234))):
        a0, a1 = 180 + i * 36, 180 + (i + 1) * 36
        d.pieslice([px - 26, py, px + 26, py + 26], a0, a1, fill=c)
    d.arc([px - 26, py, px + 26, py + 26], 180, 360,
          fill=(120, 118, 112), width=1)
    for lx in (-22, -11, 0, 11, 22):
        d.line([px + lx, py + 12, px + lx * 0.12, py + 32],
               fill=(70, 70, 70), width=1)
    # Pilot: helmet, orange vest, dark flight suit.
    d.ellipse([px - 5, py + 30, px + 5, py + 40], fill=(44, 46, 52))
    d.ellipse([px - 4, py + 30, px + 4, py + 37], fill=(70, 74, 82))
    d.polygon([(px - 6, py + 40), (px + 6, py + 40),
               (px + 4, py + 50), (px - 4, py + 50)],
              fill=(232, 118, 48))
    d.polygon([(px - 3, py + 50), (px + 3, py + 50),
               (px + 2, py + 58), (px - 2, py + 58)], fill=(40, 42, 48))
    # Soft shadow of the chute on the sea.
    d.ellipse([px - 16, y + h - 6, px + 16, y + h - 1],
              fill=(24, 56, 90))

def icon_whitehouse(d, x, y, w, h):
    """The White House north facade in warm afternoon light.

    Framed by trees, with a pedimented portico, six fluted Ionic
    columns casting shadows, glass windows with sky reflections
    (one warm-lit), a waving roof flag, a gravel path and a
    mowing-striped lawn. No alpha anywhere.
    """
    # Sky: warm afternoon, sun glow upper left, shaded clouds.
    vgrad(d, x, y, w, int(h * 0.66), (172, 202, 230), (242, 230, 206))
    d.ellipse([x + w * 0.08 - 22, y + h * 0.06 - 16, x + w * 0.08 + 22,
               y + h * 0.06 + 16], fill=(252, 242, 214))
    cloud(d, x + w * 0.80, y + h * 0.12, 20)
    d.ellipse([x + w * 0.80 - 13, y + h * 0.12 + 4, x + w * 0.80 + 13,
               y + h * 0.12 + 10], fill=(208, 218, 228))
    cloud(d, x + w * 0.30, y + h * 0.06, 13)
    # Trees framing the house, darker behind the wings.
    for tx, tr in ((0.02, 26), (0.06, 18), (0.94, 24), (0.90, 16)):
        d.ellipse([x + w * tx - tr, y + h * 0.30 - tr * 0.8,
                   x + w * tx + tr, y + h * 0.30 + tr * 0.8],
                  fill=(52, 96, 64))
        d.ellipse([x + w * tx - tr * 0.6, y + h * 0.30 - tr * 0.9,
                   x + w * tx + tr * 0.6, y + h * 0.30 + tr * 0.2],
                  fill=(74, 122, 84))
    # Side wings, slightly recessed and darker than the centre.
    bx, by = x + w * 0.16, y + h * 0.34
    bw, bh = w * 0.68, h * 0.54
    for wx in (bx - w * 0.13, bx + bw + w * 0.02):
        d.rectangle([wx, by + h * 0.08, wx + w * 0.11, by + bh],
                    fill=(232, 230, 220))
        d.rectangle([wx + 3, by + h * 0.14, wx + w * 0.11 - 3,
                     by + h * 0.20], fill=(70, 82, 96))
        d.rectangle([wx + 3, by + h * 0.30, wx + w * 0.11 - 3,
                     by + h * 0.36], fill=(70, 82, 96))
    # Main face with a shaded right edge.
    d.rectangle([bx, by, bx + bw, by + bh], fill=(252, 252, 248))
    d.rectangle([bx + bw - 8, by, bx + bw, by + bh], fill=(228, 226, 216))
    # Pediment with oculus and dentil line.
    d.polygon([(bx - 6, by), (bx + bw + 6, by),
               (bx + bw * 0.5, by - h * 0.13)], fill=(248, 248, 242))
    d.line([bx - 6, by, bx + bw + 6, by], fill=(206, 204, 194), width=2)
    d.ellipse([bx + bw * 0.5 - 5, by - h * 0.095, bx + bw * 0.5 + 5,
               by - h * 0.095 + 9], fill=(96, 106, 118))
    d.ellipse([bx + bw * 0.5 - 3, by - h * 0.095 + 2, bx + bw * 0.5 + 3,
               by - h * 0.095 + 7], fill=(170, 190, 204))
    # Entablature band with a shadow line underneath.
    d.rectangle([bx, by, bx + bw, by + 5], fill=(234, 232, 224))
    d.line([bx, by + 5, bx + bw, by + 5], fill=(200, 198, 188), width=1)
    # Roofline and chimney behind the pediment.
    d.rectangle([bx + bw * 0.72, by - h * 0.16, bx + bw * 0.78,
                 by - h * 0.10], fill=(226, 224, 214))
    # Flag on the roof, waving gently.
    fx = bx + bw * 0.5
    d.rectangle([fx - 1, by - h * 0.30, fx + 1, by - h * 0.12],
                fill=(90, 88, 82))
    for i in range(4):
        off = 2 * math.sin(i * 1.1)
        c = (178, 34, 52) if i % 2 == 0 else (245, 245, 240)
        d.polygon([(fx + 2, by - h * 0.29 + i * 3 + off),
                   (fx + 22, by - h * 0.29 + i * 3 + off),
                   (fx + 22, by - h * 0.29 + (i + 1) * 3 + off),
                   (fx + 2, by - h * 0.29 + (i + 1) * 3 + off)], fill=c)
    d.rectangle([fx + 2, by - h * 0.29, fx + 9, by - h * 0.29 + 6],
                fill=(40, 62, 110))
    # Six fluted Ionic columns: fluting lines, shaded side, capital,
    # base, and the shadow each column throws on the wall.
    for i in range(6):
        cx = bx + 10 + i * (bw - 20) / 5.0
        d.rectangle([cx + 5, by + 7, cx + 9, by + bh - 12],
                    fill=(216, 214, 204))
        d.rectangle([cx - 5, by + 8, cx + 5, by + bh - 12],
                    fill=(240, 238, 230))
        for fl in (-2, 1):
            d.line([cx + fl, by + 9, cx + fl, by + bh - 13],
                   fill=(214, 212, 202), width=1)
        d.rectangle([cx - 6, by + 6, cx + 6, by + 9], fill=(228, 226, 216))
        d.rectangle([cx - 6, by + bh - 14, cx + 6, by + bh - 11],
                    fill=(228, 226, 216))
    # Windows between the columns: dark glass, sky reflection, pale
    # lintel; one window warm-lit. The centre bay holds the door.
    for i in range(5):
        if i == 2:
            continue
        wx = bx + 10 + (i + 0.5) * (bw - 20) / 5.0
        d.rectangle([wx - 7, by + 13, wx + 7, by + bh - 22],
                    fill=(250, 250, 246))
        lit = (i == 4)
        d.rectangle([wx - 5, by + 15, wx + 5, by + bh - 24],
                    fill=(242, 198, 118) if lit else (64, 76, 92))
        if not lit:
            d.polygon([(wx - 5, by + 15), (wx + 1, by + 15),
                       (wx - 5, by + bh - 30)], fill=(150, 182, 204))
            d.line([wx - 5, by + (bh - 9) // 2, wx + 5,
                    by + (bh - 9) // 2], fill=(150, 150, 144), width=1)
        d.rectangle([wx - 7, by + 11, wx + 7, by + 13],
                    fill=(226, 224, 214))
    # Central door with fanlight, frame and steps.
    d.rectangle([bx + bw * 0.5 - 8, by + bh - 28, bx + bw * 0.5 + 8,
                 by + bh - 12], fill=(52, 58, 66))
    d.pieslice([bx + bw * 0.5 - 8, by + bh - 38, bx + bw * 0.5 + 8,
                by + bh - 24], 180, 360, fill=(190, 204, 216))
    d.rectangle([bx + bw * 0.5 - 9, by + bh - 29, bx + bw * 0.5 + 9,
                 by + bh - 12], outline=(230, 228, 218), width=1)
    d.rectangle([bx - 6, by + bh - 10, bx + bw + 6, by + bh - 6],
                fill=(216, 214, 204))
    d.rectangle([bx - 10, by + bh - 5, bx + bw + 10, by + bh],
                fill=(202, 200, 190))
    # Gravel path from the steps, then the mowing-striped lawn.
    d.polygon([(bx + bw * 0.5 - 12, by + bh), (bx + bw * 0.5 + 12, by + bh),
               (bx + bw * 0.5 + 22, y + h), (bx + bw * 0.5 - 22, y + h)],
              fill=(224, 218, 202))
    for i in range(4):
        c = (66, 128, 82) if i % 2 == 0 else (56, 114, 72)
        d.rectangle([x + i * w / 4.0, y + h - 9, x + (i + 1) * w / 4.0,
                     y + h], fill=c)
    # Redraw the path over the lawn stripes.
    d.polygon([(bx + bw * 0.5 - 12, by + bh), (bx + bw * 0.5 + 12, by + bh),
               (bx + bw * 0.5 + 22, y + h), (bx + bw * 0.5 - 22, y + h)],
              fill=(224, 218, 202))
    # Two shrubs flanking the steps.
    for sx in (0.08, 0.86):
        d.ellipse([x + w * sx, y + h - 16, x + w * sx + 16, y + h - 6],
                  fill=(46, 98, 62))
        d.ellipse([x + w * sx + 3, y + h - 16, x + w * sx + 12,
                   y + h - 10], fill=(70, 124, 84))

def icon_crowd(d, x, y, w, h):
    """A Beirut street at dusk: skyline, low sun, a two-deep crowd
    with raised arms and placards held on sticks."""
    vgrad(d, x, y, w, int(h * 0.55), (242, 216, 172), (216, 184, 140))
    # Low sun glow, top right.
    d.ellipse([x + w * 0.86 - 14, y + 4, x + w * 0.86 + 14, y + 22],
              fill=(252, 234, 190))
    d.ellipse([x + w * 0.86 - 8, y + 8, x + w * 0.86 + 8, y + 18],
              fill=(254, 244, 214))
    # Skyline: varied blocks, one dome, one minaret, lit windows.
    for i, (bw2, bh2) in enumerate([(0.20, 0.30), (0.16, 0.42),
                                    (0.22, 0.34), (0.18, 0.46),
                                    (0.24, 0.32)]):
        bx = x + i * w / 5.0
        top = y + h * (0.55 - bh2)
        d.rectangle([bx + 2, top, bx + w / 5.0 - 2, y + h * 0.55],
                    fill=(158, 146, 128))
        if i == 1:
            # Minaret: thin tower with a small dome.
            d.rectangle([bx + w * 0.06, top - 16, bx + w * 0.10,
                         top], fill=(140, 128, 110))
            d.pieslice([bx + w * 0.045, top - 22, bx + w * 0.115,
                        top - 12], 180, 360, fill=(140, 128, 110))
        if i == 2:
            d.pieslice([bx + w * 0.05, top - 12, bx + w * 0.15, top + 8],
                       180, 360, fill=(140, 128, 110))
        for wy in range(2):
            for wx in range(3):
                lit = (i + wy + wx) % 3 == 0
                d.rectangle([bx + 8 + wx * 14, top + 8 + wy * 12,
                             bx + 13 + wx * 14, top + 13 + wy * 12],
                            fill=(250, 210, 120) if lit else (118, 108, 94))
    # Street.
    d.rectangle([x, y + h * 0.55, x + w, y + h], fill=(80, 76, 84))
    d.line([x, y + h * 0.80, x + w, y + h * 0.80], fill=(112, 108, 116),
           width=1)
    skins = [(232, 196, 160), (214, 178, 142), (196, 158, 122),
             (232, 204, 172)]
    coats = [(52, 62, 88), (120, 52, 48), (88, 96, 66), (70, 70, 78),
             (140, 110, 70)]
    # Back row: smaller, darker, half-step offset, heads just above
    # the front row's shoulders.
    for i in range(10):
        cx = x + 22 + i * (w - 44) / 9.0
        hy = y + h * 0.56
        d.ellipse([cx - 5, hy, cx + 5, hy + 10], fill=skins[i % 4])
        d.polygon([(cx - 9, y + h * 0.86), (cx - 8, hy + 9),
                   (cx + 8, hy + 9), (cx + 9, y + h * 0.86)],
                  fill=tuple(int(v * 0.78) for v in coats[(i + 2) % 5]))
    # Crowd shadows on the street.
    for i in range(9):
        cx = x + 14 + i * (w - 28) / 8.0
        d.ellipse([cx - 12, y + h - 8, cx + 12, y + h - 3],
                  fill=(62, 58, 66))
    # Front row: heads with hair, coats with collars, raised arms.
    for i in range(9):
        cx = x + 14 + i * (w - 28) / 8.0
        hy = y + h * (0.62 + (i % 3) * 0.02)
        skin = skins[i % 4]
        coat = coats[i % 5]
        d.polygon([(cx - 12, y + h), (cx - 11, hy + 12),
                   (cx + 11, hy + 12), (cx + 12, y + h)], fill=coat)
        d.polygon([(cx - 4, hy + 12), (cx, hy + 17), (cx + 4, hy + 12)],
                  fill=lighten(coat, 0.25))
        d.ellipse([cx - 7, hy, cx + 7, hy + 14], fill=skin)
        if i % 4 != 3:
            hair = (40, 32, 26) if i % 2 == 0 else (70, 52, 36)
            d.pieslice([cx - 7, hy, cx + 7, hy + 9], 180, 360, fill=hair)
        else:
            # White cap.
            d.pieslice([cx - 7, hy, cx + 7, hy + 8], 180, 360,
                       fill=(240, 240, 236))
        # Raised arm: two segments plus a hand, on some figures.
        if i % 3 == 1:
            ax, ay = cx + 9, hy + 13
            d.line([ax, ay, ax + 6, ay - 10], fill=coat, width=4)
            d.line([ax + 6, ay - 10, ax + 12, ay - 16], fill=skin, width=3)
            d.ellipse([ax + 9, ay - 19, ax + 15, ay - 13], fill=skin)
    # Placards on sticks, tilted, held from below by the crowd.
    for (pcx, pcy, tilt) in ((0.26, 0.27, 3), (0.74, 0.21, -3)):
        cx2, cy2 = x + w * pcx, y + h * pcy
        pw2, ph2 = w * 0.28, h * 0.22
        # Sticks from hands below up to the placard's bottom edge.
        for sx2 in (-0.09, 0.09):
            d.line([cx2 + w * sx2, cy2 + ph2 / 2 - tilt,
                    cx2 + w * sx2 * 0.7, y + h * 0.64],
                   fill=(96, 78, 54), width=2)
        d.polygon([(cx2 - pw2 / 2, cy2 - ph2 / 2 + tilt),
                   (cx2 + pw2 / 2, cy2 - ph2 / 2 - tilt),
                   (cx2 + pw2 / 2, cy2 + ph2 / 2 - tilt),
                   (cx2 - pw2 / 2, cy2 + ph2 / 2 + tilt)],
                  fill=CARD, outline=INK)
        for ly, lw2 in ((-0.04, 0.20), (0.03, 0.15)):
            d.line([cx2 - w * lw2 / 2, cy2 + h * ly + tilt * 0.4,
                    cx2 + w * lw2 / 2, cy2 + h * ly - tilt * 0.4],
                   fill=GREY, width=2)
    d.ellipse([x + w * 0.31, y + h * 0.24, x + w * 0.35, y + h * 0.28],
              fill=RED)


def icon_flag_chequer(d, x, y, w, h):
    """A waving chequered flag over a proper F1 car on track.

    The flag's squares carry fold shading like the US flag; the
    car is a real low Formula 1 machine — multi-element wings,
    halo, driver helmet, livery stripe, big treaded wheels with
    spoked rims — sitting on speckled asphalt with a kerb and
    tyre marks. No alpha anywhere.
    """
    # Flag pole with highlight and gold finial.
    d.rectangle([x + 2, y, x + 5, y + h * 0.42], fill=(90, 88, 82))
    d.rectangle([x + 3, y, x + 4, y + h * 0.42], fill=(150, 146, 130))
    d.ellipse([x, y - 4, x + 8, y + 4], fill=GOLD)
    d.ellipse([x + 2, y - 3, x + 6, y + 1], fill=(232, 196, 110))
    # Chequered flag: gentle wave with fold shading per square.
    cols, rows = 8, 4
    sq = (w - 8) / cols
    for r in range(rows):
        for c in range(cols):
            ph = (c / cols) * math.pi * 1.2 + r * 0.4
            off = 3 * math.sin(ph)
            sh = 1.0 + 0.16 * math.sin(ph + 0.9)
            if (r + c) % 2 == 0:
                base = (24, 24, 28)
            else:
                base = (245, 245, 240)
            fill = tuple(max(0, min(255, int(v * sh))) for v in base)
            d.polygon([(x + 8 + c * sq, y + 4 + r * sq + off),
                       (x + 8 + (c + 1) * sq, y + 4 + r * sq + off),
                       (x + 8 + (c + 1) * sq, y + 4 + (r + 1) * sq + off),
                       (x + 8 + c * sq, y + 4 + (r + 1) * sq + off)],
                      fill=fill)
    d.rectangle([x, y + 4 * sq + 6, x + w, y + 4 * sq + 9], fill=INK)
    # Track: speckled asphalt, red/white kerb, white line, tyre marks.
    ty = y + h * 0.62
    d.rectangle([x, ty, x + w, y + h], fill=(52, 52, 58))
    for kx in range(10):
        c = (178, 34, 24) if kx % 2 == 0 else (240, 240, 235)
        d.rectangle([x + kx * w / 10.0, ty, x + (kx + 1) * w / 10.0,
                     ty + 4], fill=c)
    d.line([x, ty + 12, x + w, ty + 12], fill=(240, 240, 235), width=2)
    for sx, sy in ((0.1, 0.85), (0.4, 0.9), (0.7, 0.82), (0.9, 0.92),
                   (0.25, 0.95), (0.55, 0.86)):
        d.ellipse([x + w * sx, y + h * sy, x + w * sx + 2, y + h * sy + 1],
                  fill=(70, 70, 76))
    d.arc([x + w * 0.05, ty + 16, x + w * 0.45, ty + 34], 200, 340,
          fill=(38, 38, 42), width=2)
    # Car shadow on the asphalt.
    cy = ty + 14
    d.ellipse([x + w * 0.04, cy + 24, x + w * 0.96, cy + 31],
              fill=(36, 36, 40))
    # Rear wing: endplate and two horizontal elements.
    d.rectangle([x + w * 0.04, cy - 20, x + w * 0.09, cy + 8],
                fill=(96, 18, 16))
    d.rectangle([x + w * 0.03, cy - 20, x + w * 0.13, cy - 16],
                fill=(120, 22, 18))
    d.rectangle([x + w * 0.03, cy - 12, x + w * 0.13, cy - 8],
                fill=(120, 22, 18))
    # Body: low red shape, lit top, dark lower edge, white livery
    # stripe and black engine cover.
    d.polygon([(x + w * 0.09, cy + 10), (x + w * 0.16, cy - 6),
               (x + w * 0.52, cy - 9), (x + w * 0.72, cy - 3),
               (x + w * 0.95, cy + 3), (x + w * 0.95, cy + 10)],
              fill=(178, 34, 24))
    d.polygon([(x + w * 0.09, cy + 10), (x + w * 0.16, cy - 6),
               (x + w * 0.52, cy - 9), (x + w * 0.72, cy - 3),
               (x + w * 0.95, cy + 3), (x + w * 0.95, cy + 6),
               (x + w * 0.52, cy - 3), (x + w * 0.16, cy + 1),
               (x + w * 0.09, cy + 10)], fill=(210, 66, 48))
    d.polygon([(x + w * 0.10, cy + 8), (x + w * 0.94, cy + 8),
               (x + w * 0.94, cy + 10), (x + w * 0.10, cy + 10)],
              fill=(40, 16, 14))
    d.polygon([(x + w * 0.30, cy + 2), (x + w * 0.70, cy - 1),
               (x + w * 0.70, cy + 3), (x + w * 0.30, cy + 4)],
              fill=(245, 245, 240))
    # Shark fin on the engine cover.
    d.polygon([(x + w * 0.30, cy - 9), (x + w * 0.36, cy - 18),
               (x + w * 0.44, cy - 9)], fill=(120, 22, 18))
    # Cockpit opening, halo and driver helmet.
    d.ellipse([x + w * 0.45, cy - 11, x + w * 0.59, cy - 2],
              fill=(22, 22, 26))
    d.arc([x + w * 0.43, cy - 15, x + w * 0.61, cy + 1], 180, 360,
          fill=(28, 28, 32), width=3)
    d.ellipse([x + w * 0.49, cy - 12, x + w * 0.56, cy - 5],
              fill=(240, 200, 60))
    d.line([x + w * 0.49, cy - 9, x + w * 0.56, cy - 9],
           fill=(30, 30, 34), width=2)
    # Number 6 on the nose.
    d.text((x + w * 0.82, cy - 2), "6", font=font(SANS_B, 11),
           fill=(250, 250, 246))
    # Front wing: two slats and an endplate at the nose.
    d.rectangle([x + w * 0.90, cy + 2, x + w * 0.98, cy + 5],
                fill=(120, 22, 18))
    d.rectangle([x + w * 0.90, cy + 6, x + w * 0.98, cy + 9],
                fill=(96, 18, 16))
    # Wheels: treaded tyres, spoked rims, hubs. Rear bigger.
    for cx, rr in ((0.26, 13), (0.74, 11)):
        wx = x + w * cx
        d.ellipse([wx - rr, cy + 6, wx + rr, cy + 6 + 2 * rr],
                  fill=(16, 16, 18))
        for a in range(8):
            ang = math.radians(a * 45)
            d.line([wx + (rr - 2) * math.cos(ang),
                    cy + 6 + rr + (rr - 2) * math.sin(ang),
                    wx + rr * math.cos(ang),
                    cy + 6 + rr + rr * math.sin(ang)],
                   fill=(56, 56, 60), width=1)
        d.ellipse([wx - 6, cy + 6 + rr - 6, wx + 6, cy + 6 + rr + 6],
                  fill=(192, 192, 188))
        for a in range(5):
            ang = math.radians(a * 72 - 90)
            d.line([wx, cy + 6 + rr, wx + 5 * math.cos(ang),
                    cy + 6 + rr + 5 * math.sin(ang)],
                   fill=(90, 90, 88), width=1)
        d.ellipse([wx - 2, cy + 6 + rr - 2, wx + 2, cy + 6 + rr + 2],
                  fill=(90, 90, 88))

def _vnorm(v):
    n = math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2])
    return (v[0] / n, v[1] / n, v[2] / n)


def _rotx(v, a):
    c, s = math.cos(a), math.sin(a)
    return (v[0], c * v[1] - s * v[2], s * v[1] + c * v[2])


def _roty(v, a):
    c, s = math.cos(a), math.sin(a)
    return (c * v[0] + s * v[2], v[1], -s * v[0] + c * v[2])


def _mix(c1, c2, t):
    return (round(c1[0] + (c2[0] - c1[0]) * t),
            round(c1[1] + (c2[1] - c1[1]) * t),
            round(c1[2] + (c2[2] - c1[2]) * t))


def icon_ball(d, x, y, w, h):
    """A real football on a mown pitch: a sphere, not an icon.

    The ball is a truncated icosahedron projected onto a sphere:
    the 12 pentagon centres are the vertices of an icosahedron,
    each pentagon's vertices point at its five neighbours, and
    everything is projected orthographically, so panels foreshorten
    and curve with the surface instead of lying flat. Shading is a
    smooth radial gradient (nested solid circles, no alpha), with a
    specular highlight top-left and a rim light on the lit edge."""
    # Pitch: soft mowing bands, blade speckle, worn patches, touchline.
    for i in range(8):
        c = (76, 150, 94) if i % 2 == 0 else (66, 136, 84)
        d.rectangle([x + i * w / 8.0, y, x + (i + 1) * w / 8.0, y + h],
                    fill=c)
    for i in range(160):
        gx = x + w * ((i * 37 + 11) % 100) / 100.0
        gy = y + h * ((i * 53 + 7) % 100) / 100.0
        ang = ((i * 29) % 60 - 30) * math.pi / 180.0
        ln = 2 + (i % 3)
        d.line([gx, gy, gx + ln * math.cos(ang), gy + ln * math.sin(ang)],
               fill=(56, 122, 72) if i % 3 == 0 else (92, 168, 108),
               width=1)
    for (px, py, pr, col) in ((0.22, 0.30, 9, (84, 158, 100)),
                              (0.80, 0.62, 11, (70, 142, 88)),
                              (0.55, 0.85, 8, (82, 156, 98))):
        d.ellipse([x + w * px - pr, y + h * py - pr * 0.6,
                   x + w * px + pr, y + h * py + pr * 0.6], fill=col)
    d.line([x + 8, y + h - 14, x + w - 8, y + h - 14],
           fill=(238, 238, 232), width=2)
    d.line([x + 30, y + h - 14, x + 44, y + h - 14], fill=(66, 136, 84),
           width=2)
    # Contact shadow: soft nested ellipses, darkest at the contact
    # point, offset slightly away from the light.
    cx, cy, r = x + w / 2.0, y + h / 2.0 - 4, min(w, h) * 0.32
    shx = cx + r * 0.08
    for (sx, sy, col) in ((1.05, 1.16, (52, 108, 68)),
                          (0.88, 1.12, (44, 96, 60)),
                          (0.68, 1.08, (36, 84, 52))):
        d.ellipse([shx - r * sx, cy + r * 0.80, shx + r * sx, cy + r * sy],
                  fill=col)
    # Ball: smooth spherical shading, nested solid circles, bright
    # centre fading to a cool rim. Drawn before the pattern, so no
    # shading fan ever cuts across a panel.
    bright, dark = (253, 253, 250), (146, 154, 168)
    for i in range(31):
        t = i / 30.0
        rr = r * (1.0 - t)
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr],
                  fill=_mix(dark, bright, t))
    # Leather speckle on the white panels, deterministic, kept away
    # from the dark rim so it never reads as light dots in shadow.
    for i in range(90):
        a = (i * 97) % 360 * math.pi / 180.0
        rr = r * 0.8 * math.sqrt(((i * 61) % 100) / 100.0)
        d.point((cx + rr * math.cos(a), cy + rr * math.sin(a)),
                fill=(232, 234, 236))
    # Truncated-icosahedron pattern, projected onto the sphere.
    phi = (1.0 + math.sqrt(5.0)) / 2.0
    centres = []
    for (a, b, c) in ((0, 1, phi), (0, 1, -phi), (0, -1, phi),
                      (0, -1, -phi), (1, phi, 0), (1, -phi, 0),
                      (-1, phi, 0), (-1, -phi, 0), (phi, 0, 1),
                      (-phi, 0, 1), (phi, 0, -1), (-phi, 0, -1)):
        v = _vnorm((a, b, c))
        v = _rotx(v, -0.22)
        v = _roty(v, 0.30)
        centres.append(v)
    rho = math.radians(20.08)
    cr, sr = math.cos(rho), math.sin(rho)

    def proj(p):
        return (cx + p[0] * r, cy - p[1] * r)

    # For every pentagon centre: its five neighbours (by index) and
    # the vertex direction pointing at each neighbour, plus a tangent
    # basis for ordering the polygon's vertices.
    pents = []
    for i, u in enumerate(centres):
        order = sorted(range(12),
                       key=lambda j: -(u[0] * centres[j][0] +
                                       u[1] * centres[j][1] +
                                       u[2] * centres[j][2]))
        neigh = [j for j in order if j != i][:5]
        ref = (0.0, 0.0, 1.0) if abs(u[2]) < 0.9 else (1.0, 0.0, 0.0)
        e1 = _vnorm((u[1] * ref[2] - u[2] * ref[1],
                     u[2] * ref[0] - u[0] * ref[2],
                     u[0] * ref[1] - u[1] * ref[0]))
        e2 = (u[1] * e1[2] - u[2] * e1[1],
              u[2] * e1[0] - u[0] * e1[2],
              u[0] * e1[1] - u[1] * e1[0])
        verts = {}
        for j in neigh:
            n = centres[j]
            dot = n[0] * u[0] + n[1] * u[1] + n[2] * u[2]
            w = _vnorm((n[0] - dot * u[0], n[1] - dot * u[1],
                        n[2] - dot * u[2]))
            verts[j] = (cr * u[0] + sr * w[0],
                        cr * u[1] + sr * w[1],
                        cr * u[2] + sr * w[2])
        pents.append((u, neigh, verts, e1, e2))
    # Seams first (hexagon edges between pentagons), then the panels,
    # so panel fills cover the seam ends cleanly.
    for i, (u, neigh, verts, e1, e2) in enumerate(pents):
        for j in neigh:
            if j <= i:
                continue
            v1 = verts[j]
            v2 = pents[j][2].get(i)
            if v2 is None:
                continue
            if v1[2] > 0.02 and v2[2] > 0.02:
                p1, p2 = proj(v1), proj(v2)
                d.line([p1, p2], fill=(58, 60, 66), width=1)
                for f in (1.0 / 3.0, 2.0 / 3.0):
                    sx = p1[0] + (p2[0] - p1[0]) * f
                    sy = p1[1] + (p2[1] - p1[1]) * f
                    d.ellipse([sx - 1, sy - 1, sx + 1, sy + 1],
                              fill=(150, 150, 148))
    for (u, neigh, verts, e1, e2) in pents:
        if u[2] <= 0.12:
            continue
        angled = []
        for v in verts.values():
            if v[2] <= 0.02:
                continue
            dv = v[0] * u[0] + v[1] * u[1] + v[2] * u[2]
            w = (v[0] - dv * u[0], v[1] - dv * u[1], v[2] - dv * u[2])
            ang = math.atan2(w[0] * e2[0] + w[1] * e2[1] + w[2] * e2[2],
                             w[0] * e1[0] + w[1] * e1[1] + w[2] * e1[2])
            angled.append((ang, proj(v)))
        if len(angled) < 3:
            continue
        pts = [p for _, p in sorted(angled)]
        # Panel shading: darker toward the rim, lighter toward the light.
        s = -0.707 * u[0] + 0.707 * u[1]
        t = max(0.0, min(1.0, (s + 1.0) / 2.0))
        d.polygon(pts, fill=_mix((14, 15, 18), (58, 60, 68), t),
                  outline=(10, 11, 14))
    # Specular highlight, top-left, small and soft: a gentle ramp so it
    # reads as gloss on leather, not a white patch.
    for (a, b, col) in ((0.20, 0.13, (222, 224, 228)),
                        (0.14, 0.10, (238, 238, 236)),
                        (0.08, 0.06, (252, 252, 250))):
        d.ellipse([cx - r * 0.42 - r * a, cy - r * 0.46 - r * b,
                   cx - r * 0.42 + r * a, cy - r * 0.46 + r * b],
                  fill=col)
    # Rim light on the lit edge, and a thin ball outline.
    d.arc([cx - r, cy - r, cx + r, cy + r], 185, 265,
          fill=(238, 240, 244), width=2)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(52, 56, 66),
              width=1)


# ---------------------------------------------------------------- page

def draw():
    img = Image.new("RGBA", (W, H), PAPER + (255,))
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
    icon_flag(img, d, x + 386, y + 96, 200, 190)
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
    draw().convert("RGB").save(out, "PNG")
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
