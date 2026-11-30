"""Generate pixel sprites for the 4 power-up drops and their HUD icons.

Pickups (32x32 = 1 tile, Boxhead-style top-down): the gold-chrome objects from
source/powerups_reference.png (skull, x2, ammo can, bomb), floating over a
green glow with a ground shadow, like in the reference.

HUD icons (48x48): the shield badges from source/hud_icons_reference.png. The
badge (grey rim, dark-red gradient) is redrawn as pixel art; the '2x' and the
bullets are cut straight out of the reference, the skull is redrawn from it. The reference has no Nuke badge,
so there is no nuke HUD icon.

Usage:  python tools/make_powerup_sprites.py      (needs Pillow: pip install pillow)
Output: assets/powerups/<name>.png, assets/powerups/hud/<name>.png,
        assets/powerups/preview_4x.png
"""
from pathlib import Path
from PIL import Image, ImageFilter

OUT = Path(__file__).resolve().parents[1] / "assets" / "powerups"
W = H = 32

# ---------------------------------------------------------------- palette
OUTLINE = (28, 24, 14)
GOLD = [(70, 56, 26), (112, 92, 42), (156, 132, 62), (204, 180, 96), (240, 226, 156)]
SOCKET = (16, 22, 14)
GREEN = (120, 255, 130)
GREEN_CORE = (215, 255, 210)
GLOW = (60, 230, 90)


def grid(rows):
    w = max(len(r) for r in rows)
    return [r.ljust(w, ".") for r in rows]


# ---------------------------------------------------------------- shapes
SKULL = grid([
    "......xxxxxxxx......",
    "....xxxxxxxxxxxx....",
    "...xxxxxxxxxxxxxx...",
    "..xxxxxxxxxxxxxxxx..",
    "..xxxxxxxxxxxxxxxx..",
    ".xxxxxxxxxxxxxxxxxx.",
    ".xxxxxxxxxxxxxxxxxx.",
    ".xxxxxxxxxxxxxxxxxx.",
    ".xxkkkkkxxxxkkkkkxx.",
    ".xkkkkkkkxxkkkkkkkx.",
    ".xkkkGkkkxxkkkGkkkx.",
    ".xxkkkkkxxxxkkkkkxx.",
    "..xxkkkxxkkxxkkkxx..",
    "..xxxxxxkkkkxxxxxx..",
    "...xxxxxkkkkxxxxx...",
    "...xxxxxxxxxxxxxx...",
    "....xkxkxkxkxkxkx...",
    "....kggggggggggggk..",
    "....kgggggGGgggggk..",
    "....xkxkxkxkxkxkx...",
    ".....xxxxxxxxxxxx...",
    "......xxxxxxxxxx....",
])

SMALL_X = grid([
    "xx....xx",
    "xxx..xxx",
    ".xxxxxx.",
    "..xxxx..",
    "..xxxx..",
    ".xxxxxx.",
    "xxx..xxx",
    "xx....xx",
])

BIG_2 = grid([
    "..xxxxxx..",
    ".xxxxxxxx.",
    "xxx....xxx",
    "xx......xx",
    "........xx",
    ".......xxx",
    ".....xxxx.",
    "...xxxx...",
    "..xxx.....",
    ".xxx......",
    "xxx.......",
    "xxxxxxxxxx",
    "xxxxxxxxxx",
])


class Sprite:
    def __init__(self, w=W, h=H):
        self.w, self.h = w, h
        self.col = {}          # (x, y) -> rgb

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.col[(x, y)] = c

    def stamp(self, rows, ox, oy, lo=0):
        """Draw a grid. 'x' = gold body (shaded top-left light), k/g/G = details."""
        hh, ww = len(rows), len(rows[0])
        for j, r in enumerate(rows):
            for i, ch in enumerate(r):
                x, y = ox + i, oy + j
                if ch == "x":
                    self.set(x, y, GOLD[max(lo, GOLD.index(gold_shade(i, j, ww, hh)))])
                elif ch == "k":
                    self.set(x, y, SOCKET)
                elif ch == "g":
                    self.set(x, y, GREEN)
                elif ch == "G":
                    self.set(x, y, GREEN_CORE)

    def outline(self):
        pts = set(self.col)
        for (x, y) in list(pts):
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (x + dx, y + dy)
                if n not in pts and 0 <= n[0] < self.w and 0 <= n[1] < self.h:
                    self.col[n] = OUTLINE

    def image(self, shadow=None):
        img = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        mask = Image.new("L", (self.w, self.h), 0)
        for (x, y) in self.col:
            mask.putpixel((x, y), 255)
        # green glow (like the green smoke behind every drop in the reference)
        glow = mask.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1.6))
        gl = Image.new("RGBA", (self.w, self.h), (*GLOW, 0))
        gl.putalpha(glow.point(lambda a: 120 if a > 150 else 70 if a > 80 else 30 if a > 20 else 0))
        if shadow:
            cx, cy, rx, ry = shadow
            for y in range(self.h):
                for x in range(self.w):
                    if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                        img.putpixel((x, y), (0, 0, 0, 80))
        img.alpha_composite(gl)
        px = img.load()
        for (x, y), c in self.col.items():
            px[x, y] = (*c, 255)
        return img


def gold_shade(i, j, w, h):
    """Chrome-ish gold: light from the top-left, with a bright specular band."""
    t = 1.0 - (0.65 * j / max(h - 1, 1) + 0.35 * i / max(w - 1, 1))
    lvl = min(4, max(0, int(t * 4.4)))
    return GOLD[lvl]


# ---------------------------------------------------------------- pickups
def insta_kill():
    s = Sprite()
    s.stamp(SKULL, 6, 2)
    for x in (9, 10, 11):        # specular on the cranium
        s.set(x, 4, GOLD[4])
    s.set(8, 5, GOLD[4])
    s.outline()
    return s.image(shadow=(16, 28.5, 8, 2.2))


def double_points():
    s = Sprite()
    # extrusion (the letters are thick 3D shapes in the reference)
    for rows, ox, oy in ((SMALL_X, 5, 13), (BIG_2, 16, 4)):
        for j, r in enumerate(rows):
            for i, ch in enumerate(r):
                if ch == "x":
                    s.set(ox + i + 1, oy + j + 1, GOLD[0])
    s.stamp(SMALL_X, 5, 13, lo=2)
    s.stamp(BIG_2, 16, 4, lo=2)
    s.set(17, 5, GOLD[4])
    s.set(18, 4, GOLD[4])
    s.outline()
    return s.image(shadow=(16, 28.5, 10, 2.2))


def max_ammo():
    s = Sprite()
    L, R = 7, 27
    top0, top1, fr1 = 5, 11, 22
    # lid (top face)
    for y in range(top0, top1 + 1):
        for x in range(L, R + 1):
            s.set(x, y, GOLD[3] if y < top0 + 2 else GOLD[2])
    for x in range(L + 6, R - 5):               # carry handle on the lid
        s.set(x, top0 + 3, GOLD[1])
    for x in range(L + 6, R - 5):
        s.set(x, top0 + 2, GOLD[4])
    # front face
    for y in range(top1 + 1, fr1 + 1):
        for x in range(L, R + 1):
            s.set(x, y, GOLD[1] if y > fr1 - 2 else GOLD[2] if y < top1 + 3 else GOLD[1 + (x < L + 3)])
    for x in range(L, R + 1):                   # lid seam
        s.set(x, top1 + 1, GOLD[0])
    for row in range(3):                        # stencilled text, 3 lines
        y = top1 + 4 + row * 2
        x = L + 3 + row
        while x < R - 2 - row:
            n = 2 + (x * 7 + row * 3) % 3
            for k in range(min(n, R - 2 - row - x)):
                s.set(x + k, y, GOLD[0])
            x += n + 1
    # chain hanging off the left side
    for k, (x, y) in enumerate([(6, 8), (5, 9), (4, 10), (4, 12), (3, 13), (3, 15), (4, 16), (4, 18), (5, 19)]):
        s.set(x, y, GOLD[3] if k % 2 == 0 else GOLD[1])
    s.outline()
    return s.image(shadow=(17, 28.5, 10, 2.2))


def nuke():
    s = Sprite()
    # body: rounded bomb, nose to the right
    cx, cy, rx, ry = 20.5, 13.5, 9.5, 7.0
    for y in range(32):
        for x in range(32):
            u, v = (x - cx) / rx, (y - cy) / ry
            if x < cx:
                u *= 0.85         # fuller at the back, like the reference
            if u * u + v * v <= 1:
                t = 1 - (v + 1) / 2
                lvl = 1 + int(t * 3.2)
                if -0.75 < v < -0.45 and u > -0.6:
                    lvl = 4       # specular band along the top
                s.set(x, y, GOLD[min(4, lvl)])
    for sx in (16, 23):           # panel seams with rivets
        for y in range(7, 21):
            if (sx, y) in s.col:
                s.set(sx, y, GOLD[0] if y % 3 else GOLD[3])
    # tail: square box fin on the left
    for y in range(7, 21):
        for x in range(2, 12):
            edge = x in (2, 3, 10, 11) or y in (7, 8, 19, 20)
            if edge:
                s.set(x, y, GOLD[3] if y < 9 or x < 4 else GOLD[0])
            elif (x, y) not in s.col:   # inside face of the fin, with the reflection from the reference
                s.set(x, y, GOLD[3] if 0 <= (x - 4) - (y - 9) * 0.5 < 1.5 else GOLD[1])
    for x in range(11, 13):       # strut joining fin and body
        for y in range(12, 16):
            s.set(x, y, GOLD[1])
    s.outline()
    return s.image(shadow=(16, 28.5, 11, 2.2))


PICKUPS = {
    "insta_kill": insta_kill,
    "double_points": double_points,
    "max_ammo": max_ammo,
    "nuke": nuke,
}

# ---------------------------------------------------------------- HUD badges
HUD_REF = OUT / "source" / "hud_icons_reference.png"
HUD_BOXES = {                     # (left, top, right, bottom) of each badge
    "insta_kill": (109, 39, 186, 117),
    "double_points": (282, 39, 359, 117),
    "max_ammo": (368, 39, 446, 117),
}
HS = 48                           # HUD badge size (the reference badges are ~77 px)
SIDE_END = 31                     # shield: straight sides down to here, then a point
RIM = (168, 160, 150)
RIM_DARK = (60, 52, 50)
SYMBOL = (238, 226, 204)
SYMBOL_SHADE = (196, 180, 160)
SYMBOL_DROP = (10, 6, 8)
BADGE_TOP = (24, 18, 20)
BADGE_RED = (118, 16, 24)
BADGE_BOT = (34, 12, 16)


def in_shield(x, y, inset=0):
    if y < 1 + inset or x < 1 + inset or x > HS - 2 - inset:
        return False
    if y <= SIDE_END:
        return True
    tip = HS - 2 - inset * 1.4
    half = (HS - 2) / 2 - inset
    return abs(x - (HS - 1) / 2) <= half * (tip - y) / (tip - SIDE_END) + 0.01


def drop_specks(m, min_size=12):
    """Remove small blobs (noise from the blurry screenshot)."""
    px = m.load()
    seen = set()
    for y0 in range(m.height):
        for x0 in range(m.width):
            if not px[x0, y0] or (x0, y0) in seen:
                continue
            blob, todo = [], [(x0, y0)]
            seen.add((x0, y0))
            while todo:
                x, y = todo.pop()
                blob.append((x, y))
                for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if 0 <= n[0] < m.width and 0 <= n[1] < m.height and px[n] and n not in seen:
                        seen.add(n)
                        todo.append(n)
            if len(blob) < min_size:
                for p in blob:
                    px[p] = 0
    return m


# The skull's thin cheek lines turn to mush when the reference (77 px) is
# shrunk, so it is redrawn pixel by pixel from the reference instead
# (left half, mirrored). '2x' and the bullets are cut from the reference.
HUD_SKULL_HALF = [
    "........xxxxx", "......xxxxxxx", "....xxxxxxxxx", "...xxxxxxxxxx",
    "..xxxxxxxxxxx", "..xxxxxxxxxxx", *[".xxxxxxxxxxxx"] * 10,
    "x.xxxxxxxxxxx", "x..xxx....xxx", ".x.........xx", "...........xx",
    "...........xx", "..........xxx", ".xx.......xxx", "xxxxx....xxxx",
    ".xxxxxxxxxx..", "...xxxxxxx...", ".....xxxxxx..", "......xxxxxxx",
    "......xx.xx.x", "......xx.xx.x",
]


def symbol_mask(name, box_w, box_h):
    """Cut the light symbol out of the reference badge, scaled to fit the box."""
    if name == "insta_kill":
        rows = [r + r[::-1] for r in HUD_SKULL_HALF]
        m = Image.new("L", (len(rows[0]), len(rows)), 0)
        for y, r in enumerate(rows):
            for x, ch in enumerate(r):
                if ch == "x":
                    m.putpixel((x, y), 255)
        return m
    img = Image.open(HUD_REF).convert("RGB").crop(HUD_BOXES[name])
    ow, oh = img.size
    m = Image.new("L", img.size, 0)        # where the symbol is
    v = Image.new("L", img.size, 0)        # how light it is (the cream has a high green channel)
    px = img.load()
    for y in range(5, oh):
        for x in range(5, ow - 5):
            if y > 49 + 0.6 * min(x, ow - 1 - x):   # the rim's pointed bottom
                continue
            g = px[x, y][1]
            if g > 72:
                m.putpixel((x, y), 255)
            v.putpixel((x, y), max(0, min(255, (g - 45) * 3)))
    m = drop_specks(m)
    box = m.getbbox()
    v = Image.composite(v, Image.new("L", v.size, 0), m).crop(box)
    sc = min(box_w / v.width, box_h / v.height)
    v = v.resize((max(1, round(v.width * sc)), max(1, round(v.height * sc))), Image.BOX)
    return v.point(lambda a: 255 if a >= 100 else 0)


def hud_icon(name):
    img = Image.new("RGBA", (HS, HS), (0, 0, 0, 0))
    px = img.load()
    for y in range(HS):
        for x in range(HS):
            if not in_shield(x, y):
                continue
            if not in_shield(x, y, 2):
                px[x, y] = (*RIM, 255)
            elif not in_shield(x, y, 3):
                px[x, y] = (*RIM_DARK, 255)
            else:  # dark at the top, red band lower down, dark at the tip
                t = y / (HS - 1)
                if t < 0.55:
                    c = [BADGE_TOP[i] + (BADGE_RED[i] - BADGE_TOP[i]) * (t / 0.55) for i in range(3)]
                else:
                    c = [BADGE_RED[i] + (BADGE_BOT[i] - BADGE_RED[i]) * ((t - 0.55) / 0.45) for i in range(3)]
                c = [int(v) // 8 * 8 for v in c]   # banded, so it stays pixel-art
                px[x, y] = (*c, 255)
    bw, bh = 36, 33
    m = symbol_mask(name, bw, bh)
    ox = (HS - m.width) // 2
    oy = 5 + (bh - m.height) // 3
    mp = m.load()
    for y in range(m.height):
        for x in range(m.width):
            if not mp[x, y]:
                continue
            bottom = y + 1 >= m.height or not mp[x, y + 1]
            px[ox + x, oy + y] = (*(SYMBOL_SHADE if bottom else SYMBOL), 255)
            if bottom and in_shield(ox + x, oy + y + 1, 3):
                px[ox + x, oy + y + 1] = (*SYMBOL_DROP, 255)
    return img


def main():
    (OUT / "hud").mkdir(parents=True, exist_ok=True)
    picks, huds = [], []
    for name, fn in PICKUPS.items():
        img = fn()
        img.save(OUT / f"{name}.png")
        picks.append(img)
    for name in HUD_BOXES:
        img = hud_icon(name)
        img.save(OUT / "hud" / f"{name}.png")
        huds.append(img)

    scale, pad = 4, 16
    cell = HS * scale + pad
    sheet = Image.new("RGBA", (4 * cell + pad, 2 * cell + pad), (90, 84, 78, 255))
    off = (HS - W) * scale // 2
    for i, img in enumerate(picks):
        sheet.alpha_composite(img.resize((W * scale, H * scale), Image.NEAREST), (pad + i * cell + off, pad + off))
    for i, img in enumerate(huds):
        sheet.alpha_composite(img.resize((HS * scale, HS * scale), Image.NEAREST), (pad + i * cell, pad + cell))
    sheet.save(OUT / "preview_4x.png")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
