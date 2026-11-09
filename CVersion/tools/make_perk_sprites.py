"""Generate top-down (Boxhead-style 3/4) pixel sprites for the perk machines.

Each machine is 64x64 px = 2x2 tiles (TILE = 32). The top face (lid) carries a
big perk badge (cut from source/perks_reference.png) so it reads from above; the short front face shows the
machine's colour, light strip and dispenser slot.

Usage:  python tools/make_perk_sprites.py      (needs Pillow: pip install pillow)
Output: assets/perks/<name>.png  (+ preview_4x.png contact sheet)
"""
from pathlib import Path
from PIL import Image

OUT = Path(__file__).resolve().parents[1] / "assets" / "perks"
W = H = 64

# ---------------------------------------------------------------- perk icons
# The icons are cut straight out of the reference picture (the badges drawn
# below each machine). Boxes are (left, top, right, bottom) in that image.
REF = OUT / "source" / "perks_reference.png"
REF_BG = (174, 192, 192)          # flat background colour of the reference
ICON_BOXES = {
    "quick_revive": (20, 354, 220, 525),
    "double_tap":   (226, 354, 426, 525),
    "juggernog":    (432, 354, 632, 525),
    "speed_cola":   (638, 354, 838, 525),
    "stamin_up":    (1050, 354, 1250, 525),
}
ICON_H = 28                       # badge height on the 64x64 sprite


def load_icon(name):
    img = Image.open(REF).convert("RGBA").crop(ICON_BOXES[name])
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            if sum(abs(a - b) for a, b in zip(px[x, y][:3], REF_BG)) < 30:
                px[x, y] = (0, 0, 0, 0)
    img = img.crop(img.getbbox())
    w = round(img.width * ICON_H / img.height)
    img = img.resize((w, ICON_H), Image.LANCZOS)
    px = img.load()                # hard alpha edge so it stays pixel-art crisp
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            px[x, y] = (r, g, b, 255 if a >= 110 else 0)
    return img

# ---------------------------------------------------------------- palettes
PERKS = {
    #  name           body            dark            light            badge           glyph            accent          shape
    "quick_revive": ((70, 150, 160), (35, 80, 90), (150, 210, 215), (105, 170, 210), (245, 245, 240), (40, 90, 140), "box"),
    "double_tap":   ((225, 185, 70), (130, 95, 30), (250, 225, 140), (225, 95, 35), (255, 225, 120), (120, 40, 15), "cabinet"),
    "juggernog":    ((185, 45, 45), (95, 20, 25), (240, 120, 110), (160, 25, 25), (250, 200, 160), (70, 15, 15), "fridge"),
    "speed_cola":   ((45, 135, 65), (20, 70, 35), (130, 200, 130), (30, 110, 45), (245, 245, 240), (15, 55, 25), "fridge"),
    "stamin_up":    ((185, 85, 40), (100, 45, 20), (235, 150, 90), (250, 145, 25), (255, 245, 230), (150, 70, 10), "jukebox"),
}
OUTLINE = (25, 20, 22)


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


class Canvas:
    def __init__(self):
        self.img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        self.px = self.img.load()

    def put(self, x, y, c, a=255):
        if 0 <= x < W and 0 <= y < H:
            self.px[x, y] = (*c, a)

    def rect(self, x0, y0, x1, y1, c, a=255):  # inclusive
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.put(x, y, c, a)

    def rrect(self, x0, y0, x1, y1, c, r=2, outline=None):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = max(x0 + r - x, 0, x - (x1 - r))
                dy = max(y0 + r - y, 0, y - (y1 - r))
                if dx * dx + dy * dy > r * r:
                    continue
                edge = outline and (x in (x0, x1) or y in (y0, y1) or
                                    (dx and dy and (dx + 1) ** 2 + (dy + 1) ** 2 > r * r + 2 * r))
                self.put(x, y, outline if edge else c)


def machine(name):
    body, dark, light, bfill, gcol, acc, shape = PERKS[name]
    cv = Canvas()

    # drop shadow
    for y in range(56, 64):
        for x in range(6, 62):
            cv.put(x, y, (0, 0, 0), 70)

    # footprint: x 4..59. Top face y 6..41, front face y 42..58
    L, R = 4, 59
    TOP0, TOP1, FR1 = 6, 41, 58

    if shape == "jukebox":
        TOP0 = 2  # round arched top sticks out further

    # front face (darker, the "height" of the machine)
    cv.rrect(L, TOP1 - 2, R, FR1, dark, r=2, outline=OUTLINE)
    # top face / lid
    r = 10 if shape == "jukebox" else (5 if shape == "box" else 3)
    cv.rrect(L, TOP0, R, TOP1, body, r=r, outline=OUTLINE)
    # lid highlight + lip
    for x in range(L + r, R - r + 1):
        cv.put(x, TOP0 + 1, light)
    for x in range(L + 1, R):
        cv.put(x, TOP1, mix(body, dark, 0.5))

    # shape specific lid decoration
    if shape == "fridge":
        cv.rect(L + 2, TOP0 + 2, R - 2, TOP0 + 6, light)      # white top cap band
        cv.rect(L + 2, TOP0 + 7, R - 2, TOP0 + 7, mix(light, dark, 0.4))
    elif shape == "box":
        cv.rect(L + 3, TOP0 + 3, R - 3, TOP0 + 5, (235, 235, 225))  # cooler lid seal
        for x in (L + 4, R - 4):
            for y in range(TOP0 + 9, TOP1 - 3, 3):
                cv.put(x, y, light)
    elif shape == "cabinet":
        for y in range(TOP0 + 4, TOP1 - 1, 4):  # horizontal panel stripes
            for x in range(L + 2, L + 12):
                cv.put(x, y, dark)
            for x in range(R - 11, R - 1):
                cv.put(x, y, dark)
    elif shape == "jukebox":
        for i, c in enumerate([(240, 60, 60), (250, 210, 60), (90, 200, 90), (80, 150, 240)]):
            cv.rect(L + 3, TOP0 + 12 + i * 5, L + 5, TOP0 + 14 + i * 5, c)
            cv.rect(R - 5, TOP0 + 12 + i * 5, R - 3, TOP0 + 14 + i * 5, c)

    # badge centred on the lid
    icon = load_icon(name)
    cv.img.alpha_composite(icon, ((L + R + 1 - icon.width) // 2, TOP0 + (TOP1 - TOP0 + 1 - icon.height) // 2))

    # front face details: light strip + dispenser slot
    fy = TOP1 + 2
    cv.rect(L + 3, fy, R - 3, fy, mix(dark, light, 0.35))
    if shape == "jukebox":
        cols = [(240, 60, 60), (250, 210, 60), (90, 200, 90), (80, 150, 240), (240, 60, 200)]
        for i in range(10):
            cv.rect(L + 6 + i * 5, fy + 3, L + 8 + i * 5, fy + 5, cols[i % 5])
    else:
        for i in range(8):   # little lit buttons
            cv.rect(L + 22 + i * 3, fy + 3, L + 23 + i * 3, fy + 4, (255, 240, 170) if i % 2 == 0 else light)
        cv.rect(L + 5, fy + 3, L + 15, fy + 9, OUTLINE)                 # dispenser slot
        cv.rect(L + 6, fy + 4, L + 14, fy + 8, mix(dark, (0, 0, 0), 0.5))
        cv.rect(L + 9, fy + 6, L + 11, fy + 8, gcol)                     # a bottle in the slot
    # vent grille
    for x in range(L + 22, R - 4, 3):
        cv.rect(x, FR1 - 5, x + 1, FR1 - 2, mix(dark, (0, 0, 0), 0.4))
    return cv.img


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    imgs = []
    for name in PERKS:
        img = machine(name)
        img.save(OUT / f"{name}.png")
        imgs.append(img)
    scale, pad = 4, 16
    sheet = Image.new("RGBA", (len(imgs) * (W * scale + pad) + pad, H * scale + 2 * pad), (90, 84, 78, 255))
    for i, img in enumerate(imgs):
        big = img.resize((W * scale, H * scale), Image.NEAREST)
        sheet.alpha_composite(big, (pad + i * (W * scale + pad), pad))
    sheet.save(OUT / "preview_4x.png")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
