#!/usr/bin/env python3
"""Astral Age — procedural 80s New Age space magic fantasy pilot.

Renders a 45 s vertical video (540x960 @ 20 fps) frame by frame with Pillow
+ numpy: starfield, nebula clouds, aurora bands, a hooded traveller
silhouette walking a glowing ridge toward a portal, and a return in the
final shot. Everything is drawn from scratch — no borrowed assets.
Frames go to a scratch dir; ffmpeg upscales to 1080x1920 and encodes.
"""
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 540, 960
FPS = 20
DUR = 45
NFRAMES = FPS * DUR
OUT = os.path.expanduser("~/workspace/bountyhawk/.astral-frames-39")
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

random.seed(1987)
np.random.seed(1987)


def lerp(a, b, t):
    return a + (b - a) * t


def clamp(x, lo=0.0, hi=1.0):
    return max(lo, min(hi, x))


def smooth(t):
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- background
def make_sky():
    """Vertical gradient + nebula clouds + distant mountains glow."""
    top = np.array([10, 6, 34], dtype=np.float32)
    mid = np.array([38, 12, 74], dtype=np.float32)
    hor = np.array([96, 26, 96], dtype=np.float32)
    bot = np.array([16, 6, 30], dtype=np.float32)
    ys = np.linspace(0, 1, H)[:, None]
    img = np.zeros((H, W, 3), dtype=np.float32)
    for c in range(3):
        col = np.where(
            ys < 0.55,
            top[c] + (mid[c] - top[c]) * (ys / 0.55),
            np.where(
                ys < 0.78,
                mid[c] + (hor[c] - mid[c]) * ((ys - 0.55) / 0.23),
                hor[c] + (bot[c] - hor[c]) * ((ys - 0.78) / 0.22),
            ),
        )
        img[:, :, c] = np.broadcast_to(col, (H, W))
    base = Image.fromarray(img.astype(np.uint8), "RGB")
    neb = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    nd = ImageDraw.Draw(neb)
    blobs = [
        (120, 180, 260, 150, (255, 90, 180, 46)),
        (420, 120, 220, 130, (120, 80, 255, 42)),
        (300, 320, 300, 160, (40, 220, 200, 34)),
        (80, 430, 240, 140, (200, 60, 220, 36)),
        (470, 480, 260, 150, (255, 140, 90, 30)),
        (250, 60, 200, 110, (90, 160, 255, 38)),
    ]
    for x, y, rx, ry, col in blobs:
        nd.ellipse([x - rx, y - ry, x + rx, y + ry], fill=col)
    neb = neb.filter(ImageFilter.GaussianBlur(48))
    base.paste(Image.alpha_composite(base.convert("RGBA"), neb).convert("RGB"), (0, 0))
    return base


# Stars: (x, y, r, phase, tint)
STARS = []
for _ in range(300):
    STARS.append(
        (
            random.uniform(0, W),
            random.uniform(0, H * 0.72),
            random.choice([1, 1, 1, 2, 2, 3]),
            random.uniform(0, 6.28),
            random.choice(
                [(255, 255, 255), (255, 240, 200), (200, 220, 255), (255, 200, 230)]
            ),
        )
    )


def make_aurora(color, amp, base_y, thickness):
    """One pre-rendered wavy aurora band, blurred."""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    pts_top, pts_bot = [], []
    for x in range(-20, W + 21, 10):
        y = base_y + amp * math.sin(x * 0.012) + amp * 0.5 * math.sin(x * 0.031 + 1.7)
        pts_top.append((x, y))
        pts_bot.append((x, y + thickness))
    d.polygon(pts_top + pts_bot[::-1], fill=color)
    return layer.filter(ImageFilter.GaussianBlur(10))


AURORAS = [
    make_aurora((64, 255, 190, 70), 26, 210, 46),
    make_aurora((190, 90, 255, 56), 34, 300, 60),
    make_aurora((255, 120, 200, 44), 22, 150, 34),
]


def make_ridge(color, ybase, amp, seed):
    """Dark mountain ridge silhouette with a faint glowing crest."""
    rnd = random.Random(seed)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    pts = [(-10, H + 10), (-10, ybase)]
    x = 0
    while x <= W + 20:
        pts.append((x, ybase + rnd.uniform(-amp, amp)))
        x += 45
    pts.append((W + 10, ybase))
    pts.append((W + 10, H + 10))
    d.polygon(pts, fill=color)
    # glowing crest line along the ridge
    crest = [(px, py - 2) for px, py in pts[1:-2]]
    if len(crest) > 1:
        d.line(crest, fill=(150, 220, 255, 90), width=2)
    return layer


RIDGE_FAR = make_ridge((24, 10, 48, 255), 700, 26, 11)
RIDGE_NEAR = make_ridge((10, 4, 22, 255), 800, 34, 23)


def make_glow_sprite(size, color):
    """Soft radial glow disc."""
    s = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(s)
    cx = size / 2
    for r in range(size // 2, 0, -2):
        a = int(120 * (1 - r / (size / 2)) ** 2)
        d.ellipse([cx - r, cx - r, cx + r, cx + r], fill=color + (a,))
    return s


GLOW_CYAN = make_glow_sprite(160, (120, 230, 255))
GLOW_GOLD = make_glow_sprite(160, (255, 210, 130))
GLOW_MAG = make_glow_sprite(160, (255, 110, 220))


def make_portal():
    """Tall glowing portal: concentric rings, bright core."""
    pw, ph = 220, 420
    layer = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    cx, cy = pw / 2, ph / 2
    for i, (rx, ry, col) in enumerate(
        [
            (104, 204, (90, 200, 255, 26)),
            (88, 178, (140, 120, 255, 40)),
            (70, 148, (255, 110, 220, 60)),
            (52, 116, (255, 190, 140, 90)),
            (36, 84, (255, 240, 200, 150)),
            (22, 54, (255, 255, 255, 220)),
        ]
    ):
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=col)
    # ring
    d.ellipse([cx - 76, cy - 158, cx + 76, cy + 158], outline=(180, 240, 255, 200), width=5)
    d.ellipse([cx - 60, cy - 130, cx + 60, cy + 130], outline=(255, 150, 230, 160), width=3)
    return layer


PORTAL = make_portal()
VIGNETTE = Image.new("RGBA", (W, H), (0, 0, 0, 0))
_vd = ImageDraw.Draw(VIGNETTE)
for i in range(60):
    a = int(90 * (i / 60) ** 2)
    _vd.rectangle([i, i, W - i, H - i], outline=(0, 0, 0, a))
VIGNETTE = VIGNETTE.filter(ImageFilter.GaussianBlur(12))


def draw_traveller(d, x, ground_y, scale, walk, glow_img=None):
    """Hooded traveller silhouette with cloak, hood and glowing staff orb."""
    h = 150 * scale
    w = 58 * scale
    sway = math.sin(walk * 2.4) * 3 * scale
    # cloak
    cloak = [
        (x - w * 0.42 + sway, ground_y),
        (x - w * 0.34, ground_y - h * 0.62),
        (x - w * 0.16, ground_y - h * 0.86),
        (x + w * 0.10, ground_y - h * 0.88),
        (x + w * 0.34, ground_y - h * 0.62),
        (x + w * 0.46 - sway, ground_y),
        (x + w * 0.18, ground_y - h * 0.06),
        (x - w * 0.14, ground_y - h * 0.06),
    ]
    d.polygon(cloak, fill=(8, 4, 20, 255))
    # hood: peaked cowl
    hx, hy = x, ground_y - h * 0.88
    d.ellipse([hx - w * 0.22, hy - h * 0.13, hx + w * 0.22, hy + h * 0.10], fill=(8, 4, 20, 255))
    d.polygon(
        [(hx - w * 0.20, hy - h * 0.02), (hx + w * 0.02, hy - h * 0.24), (hx + w * 0.24, hy - h * 0.02)],
        fill=(8, 4, 20, 255),
    )
    # face glow inside the hood — a hint of starlight, no features
    d.ellipse(
        [hx - w * 0.10, hy - h * 0.06, hx + w * 0.10, hy + h * 0.06],
        fill=(190, 220, 255, 255),
    )
    # staff with glowing orb
    sx = x + w * 0.52
    d.line([(sx, ground_y - h * 0.04), (sx, ground_y - h * 1.02)], fill=(20, 10, 40, 255), width=max(2, int(3 * scale)))
    return (sx, ground_y - h * 1.04)


def spaced_text(d, xy, text, font, fill, spacing=6):
    x, y = xy
    for ch in text:
        d.text((x, y), ch, font=font, fill=fill)
        x += d.textlength(ch, font=font) + spacing
    return x


def render_frame(i):
    t = i / (NFRAMES - 1)  # 0..1 over the video
    img = SKY.copy().convert("RGBA")
    d = ImageDraw.Draw(img, "RGBA")

    # --- twinkling stars
    for sx, sy, r, ph, col in STARS:
        b = 0.55 + 0.45 * math.sin(ph + i * 0.09)
        a = int(235 * b)
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=col + (a,))
        if r >= 3 and b > 0.85:
            d.line([(sx - 6, sy), (sx + 6, sy)], fill=col + (120,), width=1)
            d.line([(sx, sy - 6), (sx, sy + 6)], fill=col + (120,), width=1)

    # --- shooting star, twice
    for start, dur in ((0.12, 0.03), (0.72, 0.03)):
        if start <= t < start + dur:
            p = (t - start) / dur
            hx = 60 + p * 420
            hy = 90 + p * 150
            for k in range(12):
                a = int(200 * (1 - k / 12))
                d.ellipse([hx - k * 6 - 2, hy + k * 2 - 2, hx - k * 6 + 2, hy + k * 2 + 2], fill=(255, 255, 255, a))

    # --- aurora bands drift and breathe
    for k, layer in enumerate(AURORAS):
        strength = 0.55 + 0.45 * math.sin(i * 0.02 + k * 2.1)
        alpha = int(150 + 105 * strength)
        band = layer.copy()
        band.putalpha(band.split()[3].point(lambda v: v * alpha // 255))
        img.paste(band, (int(18 * math.sin(i * 0.008 + k)), 0), band)

    # --- far ridge
    img.paste(RIDGE_FAR, (0, 0), RIDGE_FAR)

    # --- portal: ignites ~t=0.42, grows, swirls
    portal_p = smooth(clamp((t - 0.42) / 0.18))
    px, py = 400, 560
    if portal_p > 0:
        glow = GLOW_MAG.resize((int(420 * portal_p) + 40, int(420 * portal_p) + 40))
        img.paste(glow, (px - glow.width // 2, py - glow.height // 2), glow)
        pw = int(PORTAL.width * (0.55 + 0.45 * portal_p))
        ph = int(PORTAL.height * (0.55 + 0.45 * portal_p))
        portal = PORTAL.resize((pw, ph))
        img.paste(portal, (px - pw // 2, py - ph // 2), portal)
        # orbiting sparkles
        for k in range(14):
            ang = i * 0.05 + k * (6.283 / 14)
            ox = px + int(math.cos(ang) * (90 + 26 * math.sin(ang * 2 + i * 0.03)))
            oy = py + int(math.sin(ang) * (170 + 30 * math.cos(ang * 2)))
            r = 2 + (k % 3)
            d.ellipse([ox - r, oy - r, ox + r, oy + r], fill=(255, 220, 160, 220))

    # --- traveller walks the ridge left -> portal, then stands inside it
    walk_p = smooth(clamp(t / 0.78))
    tx = lerp(90, 398, walk_p)
    ground_y = 742 + 26 * math.sin(tx * 0.02)
    scale = lerp(0.62, 1.05, walk_p)
    orb = draw_traveller(d, tx, ground_y, scale, i * 0.35)
    orb_glow = GLOW_GOLD.resize((int(46 * scale) + 8, int(46 * scale) + 8))
    img.paste(orb_glow, (int(orb[0]) - orb_glow.width // 2, int(orb[1]) - orb_glow.height // 2), orb_glow)
    d.ellipse([orb[0] - 5, orb[1] - 5, orb[0] + 5, orb[1] + 5], fill=(255, 240, 200, 255))

    # --- near ridge (foreground, overlaps the traveller's feet)
    img.paste(RIDGE_NEAR, (0, 0), RIDGE_NEAR)

    # --- light wash as the traveller reaches the portal
    wash = smooth(clamp((t - 0.78) / 0.16)) * 36
    if wash > 0:
        wash_img = Image.new("RGBA", (W, H), (255, 200, 240, int(wash)))
        img.paste(wash_img, (0, 0), wash_img)

    # --- titles
    title_a = int(255 * clamp(1 - abs(t - 0.07) / 0.07))
    if title_a > 0:
        f1 = ImageFont.truetype(FONT_B, 46)
        f2 = ImageFont.truetype(FONT_R, 19)
        spaced_text(d, (108, 330), "ASTRAL AGE", f1, (255, 240, 255, title_a), 8)
        spaced_text(d, (150, 392), "A PILOT IN STAR MAGIC", f2, (200, 230, 255, title_a), 3)
    end_a = int(255 * clamp((t - 0.90) / 0.06))
    if end_a > 0:
        f1 = ImageFont.truetype(FONT_B, 40)
        f2 = ImageFont.truetype(FONT_R, 19)
        spaced_text(d, (128, 300), "ASTRAL AGE", f1, (255, 240, 255, end_a), 8)
        spaced_text(d, (158, 356), "THE JOURNEY CONTINUES", f2, (200, 230, 255, end_a), 3)

    img.paste(VIGNETTE, (0, 0), VIGNETTE)
    return img.convert("RGB")


SKY = make_sky()

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for i in range(NFRAMES):
        render_frame(i).save(os.path.join(OUT, "frame-%04d.png" % i))
        if i % 100 == 0:
            print(f"frame {i}/{NFRAMES}", flush=True)
    print("done", NFRAMES, "frames ->", OUT)
