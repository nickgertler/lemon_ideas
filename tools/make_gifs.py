"""Generate pixel-art lemon GIFs for the lemon_ideas site.

Usage: python3 make_gifs.py <output_images_dir>
"""
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)

KEY = (255, 0, 255)  # transparency key colour
YELLOW = (255, 225, 40)
YELLOW_DARK = (214, 160, 0)
HIGHLIGHT = (255, 250, 190)
GREEN = (60, 170, 40)
GREEN_DARK = (30, 110, 20)
BLACK = (20, 20, 20)
WHITE = (255, 255, 255)
PINK = (255, 130, 150)
RED = (220, 30, 40)


def lemon_body(w=64, h=50):
    """Lemon (with face + leaf) on a transparent layer, no anti-aliasing."""
    pad = 20
    img = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx, cy = img.width // 2, img.height // 2 + 3
    # nubs at both ends
    d.ellipse([cx - w // 2 - 7, cy - 6, cx - w // 2 + 8, cy + 6], fill=YELLOW, outline=YELLOW_DARK, width=2)
    d.ellipse([cx + w // 2 - 8, cy - 6, cx + w // 2 + 7, cy + 6], fill=YELLOW, outline=YELLOW_DARK, width=2)
    # body
    d.ellipse([cx - w // 2, cy - h // 2, cx + w // 2, cy + h // 2], fill=YELLOW, outline=YELLOW_DARK, width=2)
    # highlight
    d.ellipse([cx - 20, cy - 18, cx - 6, cy - 11], fill=HIGHLIGHT)
    # stem + leaf at the left tip, where a lemon actually attaches to the branch
    sx, sy = cx - w // 2 - 7, cy - 1
    d.line([sx, sy, sx - 5, sy - 3], fill=GREEN_DARK, width=2)
    d.polygon([(sx - 5, sy - 3), (sx - 16, sy - 8), (sx - 14, sy - 19), (sx - 4, sy - 13)],
              fill=GREEN, outline=GREEN_DARK)
    d.line([sx - 5, sy - 4, sx - 13, sy - 15], fill=GREEN_DARK)
    # face
    d.rectangle([cx - 12, cy - 6, cx - 8, cy - 1], fill=BLACK)
    d.rectangle([cx + 8, cy - 6, cx + 12, cy - 1], fill=BLACK)
    d.point([(cx - 11, cy - 5), (cx + 9, cy - 5)], fill=WHITE)
    d.ellipse([cx - 20, cy + 1, cx - 13, cy + 6], fill=PINK)
    d.ellipse([cx + 13, cy + 1, cx + 20, cy + 6], fill=PINK)
    d.arc([cx - 8, cy - 2, cx + 8, cy + 10], start=20, end=160, fill=BLACK, width=2)
    return img


def dancing_lemon(path, frames=12, size=(150, 150)):
    body = lemon_body()
    out = []
    for i in range(frames):
        t = 2 * math.pi * i / frames
        angle = -10 + 12 * math.sin(t)  # slight standing tilt, leaf end up
        bounce = int(abs(math.sin(t)) * 10)
        frame = Image.new("RGB", size, KEY)
        d = ImageDraw.Draw(frame)
        cx = size[0] // 2
        hip_y = 100 - bounce
        # legs (kick alternately)
        kick_l = 10 * max(0, math.sin(t))
        kick_r = 10 * max(0, -math.sin(t))
        lfoot = (cx - 14 - kick_l, 132 - bounce // 2 - kick_l)
        rfoot = (cx + 14 + kick_r, 132 - bounce // 2 - kick_r)
        d.line([cx - 8, hip_y, *lfoot], fill=BLACK, width=3)
        d.line([cx + 8, hip_y, *rfoot], fill=BLACK, width=3)
        d.ellipse([lfoot[0] - 9, lfoot[1] - 3, lfoot[0] + 3, lfoot[1] + 4], fill=RED, outline=BLACK)
        d.ellipse([rfoot[0] - 3, rfoot[1] - 3, rfoot[0] + 9, rfoot[1] + 4], fill=RED, outline=BLACK)
        # arms (wave alternately)
        sh_y = 86 - bounce  # arms come from the lower body, clear of the tips
        la = math.radians(172 + 22 * math.sin(t))  # leaf side: smaller, low wave
        ra = math.radians(-20 - 50 * math.sin(t + math.pi))
        lh = (cx - 24 + 34 * math.cos(la), sh_y + 34 * math.sin(la))
        rh = (cx + 24 + 34 * math.cos(ra), sh_y + 34 * math.sin(ra))
        d.line([cx - 24, sh_y, *lh], fill=BLACK, width=3)
        d.line([cx + 24, sh_y, *rh], fill=BLACK, width=3)
        for hx, hy in (lh, rh):
            d.ellipse([hx - 5, hy - 5, hx + 5, hy + 5], fill=WHITE, outline=BLACK)
        # body on top
        rot = body.rotate(angle, resample=Image.NEAREST, expand=True)
        bx = cx - rot.width // 2
        by = 76 - bounce - rot.height // 2
        frame.paste(rot, (bx, by), rot)
        out.append(frame)
    save_gif(out, path, duration=90)


def spinning_lemon(path, frames=10, size=(40, 40)):
    """Small lemon that 'spins' by squashing horizontally (old-school 3D)."""
    small = lemon_body(w=26, h=20).resize((40, 40), Image.NEAREST)
    out = []
    for i in range(frames):
        sx = abs(math.cos(math.pi * i / frames))
        w = max(2, int(small.width * sx))
        squashed = small.resize((w, small.height), Image.NEAREST)
        frame = Image.new("RGB", size, KEY)
        frame.paste(squashed, ((size[0] - w) // 2, 0), squashed)
        out.append(frame)
    save_gif(out, path, duration=80)


def sparkle(path, size=(24, 24)):
    out = []
    for r in (2, 5, 9, 11, 9, 5, 2, 0):
        frame = Image.new("RGB", size, KEY)
        d = ImageDraw.Draw(frame)
        c = size[0] // 2
        if r:
            d.line([c - r, c, c + r, c], fill=(255, 215, 0), width=1)
            d.line([c, c - r, c, c + r], fill=(255, 215, 0), width=1)
            d.line([c - r // 2, c - r // 2, c + r // 2, c + r // 2], fill=WHITE)
            d.line([c - r // 2, c + r // 2, c + r // 2, c - r // 2], fill=WHITE)
            d.rectangle([c - 1, c - 1, c + 1, c + 1], fill=WHITE)
        out.append(frame)
    save_gif(out, path, duration=110)


def lemon_shape(length, angle, fill, edge, shine=None, ss=8):
    """Anti-aliased lemon silhouette: an oval with a pointed nub at each end.

    `length` is tip-to-tip in final pixels; `angle` is degrees (PIL, counter-clockwise).
    Returns an RGBA image just big enough for the rotated lemon.
    """
    L = length * ss
    a, b = L * 0.40, L * 0.29          # body half-length / half-height (~1.4:1)
    pts = []
    for i in range(360):
        t = math.radians(i)
        # pull the two ends out into soft points
        tip = math.exp(-((math.cos(t) ** 2 - 1) / 0.035) ** 2)
        r_x = a * (1 + 0.24 * tip)
        y_pinch = 1 - 0.10 * abs(math.cos(t)) ** 6
        pts.append((r_x * math.cos(t), b * math.sin(t) * y_pinch))
    w = int(L * 1.2)
    img = Image.new("RGBA", (w, w), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    c = w / 2
    poly = [(c + x, c + y) for x, y in pts]
    d.polygon(poly, fill=edge)
    inset = max(1.2 * ss, L * 0.045)
    inner = [(c + x * (1 - inset / a), c + y * (1 - inset / b)) for x, y in pts]
    d.polygon(inner, fill=fill)
    if shine:
        d.ellipse([c - a * 0.45, c - b * 0.62, c - a * 0.05, c - b * 0.36], fill=shine)
    img = img.rotate(angle, resample=Image.BICUBIC, expand=False)
    img = img.resize((w // ss, w // ss), Image.LANCZOS)
    return img.crop(img.getbbox())


def background_tile(path, size=96):
    bg = (255, 252, 214)
    tile = Image.new("RGBA", (size, size), bg + (255,))
    lem = lemon_shape(30, 35, fill=(255, 233, 120), edge=(238, 200, 70), shine=(255, 248, 205))
    # two lemons on a half-drop grid; paste wrapped so the tile repeats seamlessly
    for cx, cy in ((size * 0.25, size * 0.25), (size * 0.75, size * 0.75)):
        x0, y0 = int(cx - lem.width / 2), int(cy - lem.height / 2)
        for dx in (-size, 0, size):
            for dy in (-size, 0, size):
                tile.alpha_composite(lem, (x0 + dx, y0 + dy)) if 0 <= x0 + dx and 0 <= y0 + dy and x0 + dx + lem.width <= size and y0 + dy + lem.height <= size else _paste_clip(tile, lem, x0 + dx, y0 + dy)
    tile.convert("RGB").save(path)


def _paste_clip(dst, src, x, y):
    if x >= dst.width or y >= dst.height or x + src.width <= 0 or y + src.height <= 0:
        return
    dst.paste(src, (x, y), src)


def favicon(path):
    lem = lemon_shape(60, 35, fill=(255, 221, 40), edge=(196, 140, 0), shine=(255, 247, 190))
    s = max(lem.size)
    ic = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    ic.alpha_composite(lem, ((s - lem.width) // 2, (s - lem.height) // 2))
    ic.resize((64, 64), Image.LANCZOS).save(path)


def save_gif(frames, path, duration):
    # One shared palette with the key colour pinned to index 0, so every frame
    # uses the same transparent index.
    sheet = Image.new("RGB", (frames[0].width * len(frames), frames[0].height))
    for i, f in enumerate(frames):
        sheet.paste(f, (i * f.width, 0))
    colours = [c for _, c in sorted(sheet.getcolors(1 << 16), reverse=True) if c != KEY][:255]
    flat = list(KEY) + [v for c in colours for v in c]
    flat += [0] * (768 - len(flat))
    pal_img = Image.new("P", (1, 1))
    pal_img.putpalette(flat)
    out = [f.quantize(palette=pal_img, dither=Image.Dither.NONE) for f in frames]
    out[0].save(path, save_all=True, append_images=out[1:], duration=duration,
                loop=0, transparency=0, disposal=2, optimize=False)


dancing_lemon(OUT / "dancing-lemon.gif")
background_tile(OUT / "lemon-tile.png")
favicon(OUT / "favicon.png")
print("ok", sorted(p.name for p in OUT.iterdir()))
