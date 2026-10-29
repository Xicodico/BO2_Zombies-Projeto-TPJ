"""Draws the World. Placeholder art made of shapes, in a chunky Boxhead style."""
import math
import random

import pygame
from pygame.math import Vector2

from .settings import PLAYER_MAX_HP, TILE

# Palette
EDGE = (14, 12, 12)
ROAD = (48, 47, 52)
LANE = (175, 155, 70)
SIDEWALK = (92, 88, 84)
FLOOR = (105, 80, 56)
WALL_FRONT = (52, 44, 40)
WALL_TOP = (128, 112, 96)
WINDOW_BOARD = (120, 82, 44)
DOOR = (84, 54, 30)
ROCK = (70, 66, 62)
LAVA_DARK = (170, 45, 8)
LAVA_BRIGHT = (255, 150, 35)
SKIN = (232, 192, 150)
ZOMBIE_SKIN = (128, 150, 104)
ZOMBIE_CLOTHES = [(70, 70, 90), (90, 60, 50), (60, 80, 60), (110, 100, 80), (80, 50, 70)]
CAR_COLORS = [(120, 125, 130), (150, 140, 120), (70, 85, 95), (110, 60, 50)]
BLOOD = (110, 10, 10)

_BASES = {".": ROAD, "=": ROAD, ",": SIDEWALK, "_": FLOOR}


def _jitter(color, rng, amount=6):
    d = rng.randint(-amount, amount)
    return tuple(max(0, min(255, c + d)) for c in color)


def _lerp(a, b, t):
    return tuple(int(x + (y - x) * t) for x, y in zip(a, b))


class MapRenderer:
    """Pre-renders the static map once; only lava is drawn every frame."""

    def __init__(self, tilemap):
        self.map = tilemap
        self.surface = pygame.Surface((tilemap.pixel_width, tilemap.pixel_height))
        self.lava = []
        rng = random.Random(1234)
        for ty in range(tilemap.height):
            for tx in range(tilemap.width):
                self._draw_tile(tx, ty, rng)
        self._draw_cars(rng)
        self._draw_lava_glow()

    def _base_colour(self, tx, ty):
        """Ground colour for decorative tiles: the most common neighbouring ground."""
        counts = {}
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                c = self.map.char_at(tx + dx, ty + dy)
                if c in _BASES:
                    counts[_BASES[c]] = counts.get(_BASES[c], 0) + 1
        return max(counts, key=counts.get) if counts else ROAD

    def _draw_tile(self, tx, ty, rng):
        s = self.surface
        c = self.map.char_at(tx, ty)
        r = pygame.Rect(tx * TILE, ty * TILE, TILE, TILE)
        if c == "X":
            s.fill(EDGE, r)
        elif c in ".=":
            s.fill(_jitter(ROAD, rng, 3), r)
            if c == "=":
                horizontal = self.map.char_at(tx - 1, ty) == "=" or self.map.char_at(tx + 1, ty) == "="
                lane = r.inflate(0, -26) if horizontal else r.inflate(-26, 0)
                s.fill(LANE, lane)
        elif c in ",P":
            s.fill(_jitter(SIDEWALK, rng, 4), r)
            pygame.draw.rect(s, _jitter((74, 70, 66), rng, 3), r, 1)
        elif c == "_":
            s.fill(_jitter(FLOOR, rng, 5), r)
            for y in range(r.top + 7, r.bottom, 8):
                pygame.draw.line(s, (86, 64, 44), (r.left, y), (r.right - 1, y))
        elif c == "#":
            self._draw_wall(r, WALL_TOP)
        elif c == "W":
            self._draw_wall(r, WALL_TOP)
            inner = r.inflate(-6, -6)
            s.fill((20, 18, 18), inner)
            for i in range(3):
                y = inner.top + 3 + i * 8
                pygame.draw.line(s, WINDOW_BOARD, (inner.left - 2, y), (inner.right + 1, y + 2), 4)
        elif c == "D":
            s.fill(DOOR, r)
            pygame.draw.rect(s, (54, 34, 18), r, 3)
            pygame.draw.line(s, (54, 34, 18), r.midtop, r.midbottom, 2)
            pygame.draw.circle(s, (200, 170, 60), (r.centerx + 5, r.centery), 2)
        elif c == "B":
            s.fill(self._base_colour(tx, ty), r)
            for _ in range(3):
                p = (r.left + rng.randint(8, 24), r.top + rng.randint(8, 24))
                pygame.draw.circle(s, _jitter(ROCK, rng, 12), p, rng.randint(6, 10))
            pygame.draw.circle(s, (100, 95, 88), (r.centerx - 3, r.centery - 3), 4)
        elif c == "r":
            s.fill(_jitter(self._base_colour(tx, ty), rng, 3), r)
            for _ in range(rng.randint(2, 5)):
                p = (r.left + rng.randint(3, 28), r.top + rng.randint(3, 28))
                pygame.draw.circle(s, _jitter((70, 64, 58), rng, 15), p, rng.randint(1, 3))
        elif c == "S":
            s.fill(self._base_colour(tx, ty), r)
            pygame.draw.circle(s, (30, 26, 26), r.center, 13)
            pygame.draw.circle(s, (90, 30, 25), r.center, 13, 2)
            for i in (-6, 0, 6):
                pygame.draw.line(s, (60, 55, 50), (r.centerx - 9, r.centery + i), (r.centerx + 9, r.centery + i), 2)
        elif c == "L":
            s.fill(LAVA_DARK, r)
            self.lava.append((r, rng.uniform(0, math.tau)))
        elif c == "C":
            s.fill(self._base_colour(tx, ty), r)

    def _draw_wall(self, r, top):
        # Fake height: lighter top face, plus a dark front face where the wall
        # ends (the tile below is not wall), like Boxhead's blocky buildings.
        s = self.surface
        tx, ty = r.left // TILE, r.top // TILE
        front = self.map.char_at(tx, ty + 1) not in "#WD"
        face = pygame.Rect(r.left, r.top, r.width, r.height - (8 if front else 0))
        s.fill(WALL_FRONT, r)
        s.fill(top, face)
        pygame.draw.line(s, (150, 134, 116), face.topleft, face.topright)

    def _draw_cars(self, rng):
        seen = set()
        for ty in range(self.map.height):
            for tx in range(self.map.width):
                if self.map.char_at(tx, ty) != "C" or (tx, ty) in seen:
                    continue
                # flood fill the car's tiles
                stack, cells = [(tx, ty)], []
                seen.add((tx, ty))
                while stack:
                    x, y = stack.pop()
                    cells.append((x, y))
                    for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                        if (nx, ny) not in seen and self.map.char_at(nx, ny) == "C":
                            seen.add((nx, ny))
                            stack.append((nx, ny))
                xs = [x for x, _ in cells]
                ys = [y for _, y in cells]
                body = pygame.Rect(min(xs) * TILE, min(ys) * TILE,
                                   (max(xs) - min(xs) + 1) * TILE, (max(ys) - min(ys) + 1) * TILE)
                self._draw_car(body.inflate(-4, -4), rng)

    def _draw_car(self, body, rng):
        s = self.surface
        colour = rng.choice(CAR_COLORS)
        shadow = body.move(3, 4)
        pygame.draw.rect(s, (20, 18, 18), shadow, border_radius=8)
        pygame.draw.rect(s, colour, body, border_radius=8)
        pygame.draw.rect(s, _lerp(colour, (0, 0, 0), 0.4), body, 2, border_radius=8)
        vertical = body.height > body.width
        if vertical:
            roof = body.inflate(-10, -body.height * 0.45)
        else:
            roof = body.inflate(-body.width * 0.45, -10)
        pygame.draw.rect(s, _lerp(colour, (255, 255, 255), 0.2), roof, border_radius=5)
        glass = (40, 55, 65)
        if vertical:
            pygame.draw.rect(s, glass, (roof.left, roof.top - 8, roof.width, 7), border_radius=3)
        else:
            pygame.draw.rect(s, glass, (roof.left - 8, roof.top, 7, roof.height), border_radius=3)
        # rust/burn marks
        for _ in range(4):
            p = (rng.randint(body.left + 4, body.right - 4), rng.randint(body.top + 4, body.bottom - 4))
            pygame.draw.circle(s, (60, 40, 30), p, rng.randint(2, 4))

    def _draw_lava_glow(self):
        size = TILE * 4
        glow = pygame.Surface((size, size))
        for y in range(size):
            for x in range(size):
                d = math.hypot(x - size / 2, y - size / 2) / (size / 2)
                k = max(0.0, 1.0 - d) ** 2
                glow.set_at((x, y), (int(26 * k), int(9 * k), 0))
        for r, _ in self.lava:
            self.surface.blit(glow, glow.get_rect(center=r.center),
                              special_flags=pygame.BLEND_RGB_ADD)

    def draw(self, screen, camera, t):
        view = pygame.Rect(camera.offset.x, camera.offset.y, screen.get_width(), screen.get_height())
        screen.blit(self.surface, (0, 0), view)
        ox, oy = int(camera.offset.x), int(camera.offset.y)
        for r, phase in self.lava:
            if not view.colliderect(r):
                continue
            k = 0.5 + 0.5 * math.sin(t * 2.0 + phase)
            sr = r.move(-ox, -oy)
            screen.fill(_lerp(LAVA_DARK, LAVA_BRIGHT, 0.25 + 0.55 * k), sr)
            # bubbling crust
            cx = sr.left + 8 + int(8 * (1 + math.sin(phase * 3)))
            cy = sr.top + 8 + int(8 * (1 + math.cos(phase * 5)))
            pygame.draw.circle(screen, _lerp(LAVA_DARK, (60, 20, 10), 0.6), (cx, cy), 5)
            if k > 0.85:
                pygame.draw.circle(screen, (255, 220, 120), (sr.centerx, sr.centery), 2)


class Renderer:
    def __init__(self, screen_size, tilemap):
        self.size = screen_size
        self.map_renderer = MapRenderer(tilemap)
        self.font = pygame.font.Font(None, 28)
        self.big_font = pygame.font.Font(None, 44)
        self.vignette = self._make_vignette((0, 0, 0), 170)
        self.blood_vignette = self._make_vignette((150, 0, 0), 255)

    def _make_vignette(self, colour, max_alpha):
        w, h = self.size
        surf = pygame.Surface((w, h), pygame.SRCALPHA)
        small = pygame.Surface((64, 36), pygame.SRCALPHA)
        for y in range(36):
            for x in range(64):
                dx, dy = (x - 31.5) / 32, (y - 17.5) / 18
                d = min(1.0, math.hypot(dx, dy))
                a = int(max_alpha * max(0.0, d - 0.55) / 0.45)
                small.set_at((x, y), (*colour, a))
        pygame.transform.smoothscale(small, (w, h), surf)
        return surf

    # --- entities --------------------------------------------------------
    def _shadow(self, screen, p):
        pygame.draw.ellipse(screen, (12, 10, 10), (p.x - 12, p.y + 4, 24, 10))

    def _draw_player(self, screen, player, p):
        if not player.alive:
            pygame.draw.ellipse(screen, BLOOD, (p.x - 16, p.y - 8, 32, 18))
            pygame.draw.rect(screen, _lerp(player.color, (0, 0, 0), 0.5), (p.x - 12, p.y - 6, 24, 12))
            return
        self._shadow(screen, p)
        f = player.facing
        gun_tip = p + f * 18
        behind = f.y < 0
        if behind:
            pygame.draw.line(screen, (35, 35, 38), p, gun_tip, 5)
        body = pygame.Rect(0, 0, 20, 16)
        body.center = (p.x, p.y)
        pygame.draw.rect(screen, player.color, body)
        pygame.draw.rect(screen, _lerp(player.color, (0, 0, 0), 0.45), body, 2)
        head = pygame.Rect(0, 0, 13, 13)
        head.center = (p.x + f.x * 2, p.y - 11 + f.y * 2)
        pygame.draw.rect(screen, (255, 255, 255) if player.hurt_flash > 0.15 else SKIN, head)
        pygame.draw.rect(screen, (120, 90, 70), head, 1)
        if not behind:
            pygame.draw.line(screen, (35, 35, 38), p, gun_tip, 5)
        if player.muzzle_flash > 0:
            pygame.draw.circle(screen, (255, 230, 120), gun_tip + f * 4, 6)
            pygame.draw.circle(screen, (255, 255, 220), gun_tip + f * 4, 3)

    def _draw_zombie(self, screen, z, p):
        clothes = ZOMBIE_CLOTHES[z.id % len(ZOMBIE_CLOTHES)]
        if z.state == "dead":
            fade = min(1.0, z.timer)
            splat = pygame.Surface((40, 26), pygame.SRCALPHA)
            pygame.draw.ellipse(splat, (*BLOOD, int(200 * fade)), (0, 0, 40, 26))
            pygame.draw.rect(splat, (*_lerp(clothes, (0, 0, 0), 0.3), int(255 * fade)), (8, 8, 24, 11))
            screen.blit(splat, (p.x - 20, p.y - 13))
            return
        rise = 1.0
        if z.state == "spawning":
            rise = 1.0 - max(0.0, z.timer) / 0.9
            pygame.draw.ellipse(screen, (40, 30, 25), (p.x - 15, p.y - 2, 30, 14))
            if rise < 0.3:
                return
        self._shadow(screen, p)
        f = z.facing
        skin = (255, 255, 255) if z.hit_flash > 0 else ZOMBIE_SKIN
        sway = math.sin(z.anim) * 2
        reach = 14 if z.state != "attack" else 20 if z.timer > 0 and not z.has_hit else 10
        side = Vector2(-f.y, f.x)
        for sgn in (-1, 1):
            a0 = p + side * 7 * sgn
            pygame.draw.line(screen, skin, a0, a0 + f * (reach + sgn * sway), 4)
        h = int(16 * rise)
        body = pygame.Rect(0, 0, 20, h)
        body.midbottom = (p.x, p.y + 8)
        pygame.draw.rect(screen, clothes, body)
        pygame.draw.rect(screen, _lerp(clothes, (0, 0, 0), 0.5), body, 2)
        head = pygame.Rect(0, 0, 13, 13)
        head.center = (p.x + f.x * 3, body.top - 3 + f.y * 2)
        pygame.draw.rect(screen, skin, head)
        pygame.draw.rect(screen, (70, 90, 60), head, 1)
        eye = head.center + f * 3
        pygame.draw.circle(screen, (220, 40, 20), eye, 2)

    def draw_world(self, screen, world, camera, local_pid):
        t = world.time
        self.map_renderer.draw(screen, camera, t)
        view = screen.get_rect().inflate(64, 64)

        # Corpses first, then everything else sorted by y (Boxhead-style depth).
        drawables = []
        for z in world.zombies:
            p = camera.to_screen(z.pos)
            if view.collidepoint(p):
                drawables.append((0 if z.state == "dead" else 1, p.y, "z", z, p))
        for pl in world.players.values():
            p = camera.to_screen(pl.pos)
            drawables.append((1 if pl.alive else 0, p.y, "p", pl, p))
        drawables.sort(key=lambda d: (d[0], d[1]))
        for _, _, kind, obj, p in drawables:
            if kind == "z":
                self._draw_zombie(screen, obj, p)
            else:
                self._draw_player(screen, obj, p)

        for b in world.bullets:
            a = camera.to_screen(b.pos)
            tail = a - b.velocity.normalize() * 12
            pygame.draw.line(screen, (255, 235, 140), tail, a, 2)

        screen.blit(self.vignette, (0, 0))
        me = world.players.get(local_pid)
        if me is not None:
            hurt = 1.0 - me.hp / PLAYER_MAX_HP
            if hurt > 0.05:
                self.blood_vignette.set_alpha(int(220 * hurt))
                screen.blit(self.blood_vignette, (0, 0))

    # --- HUD ---------------------------------------------------------------
    def text(self, screen, msg, pos, colour=(235, 230, 220), font=None, anchor="topleft"):
        font = font or self.font
        img = font.render(msg, True, colour)
        shadow = font.render(msg, True, (0, 0, 0))
        r = img.get_rect(**{anchor: pos})
        screen.blit(shadow, r.move(2, 2))
        screen.blit(img, r)

    def draw_hud(self, screen, world, local_pid, fps, kills_total):
        w, h = self.size
        me = world.players.get(local_pid)
        if me is not None:
            bar = pygame.Rect(20, h - 40, 220, 18)
            pygame.draw.rect(screen, (30, 10, 10), bar)
            fill = bar.copy()
            fill.width = int(bar.width * me.hp / PLAYER_MAX_HP)
            pygame.draw.rect(screen, (190, 40, 30), fill)
            pygame.draw.rect(screen, (230, 220, 210), bar, 2)
            self.text(screen, "HEALTH", (20, h - 64))
            wpn = me.weapon
            reserve = "inf" if wpn.reserve is None else str(wpn.reserve)
            ammo = "RELOADING" if wpn.reloading else f"{wpn.ammo} / {reserve}"
            self.text(screen, wpn.spec.name, (w - 20, h - 64), anchor="topright")
            self.text(screen, ammo, (w - 20, h - 40), font=self.font, anchor="topright",
                      colour=(255, 200, 80) if wpn.ammo == 0 or wpn.reloading else (235, 230, 220))
            if wpn.ammo == 0 and not wpn.reloading:
                self.text(screen, "Press R to reload", (w // 2, h - 120), anchor="center",
                          colour=(255, 200, 80))
        zombies = sum(1 for z in world.zombies if z.alive)
        self.text(screen, f"Kills: {kills_total}", (20, 16), font=self.big_font, colour=(200, 40, 30))
        self.text(screen, f"Zombies: {zombies}", (20, 56))
        mins, secs = divmod(int(world.time), 60)
        self.text(screen, f"{mins:02d}:{secs:02d}", (w // 2, 16), anchor="midtop")
        self.text(screen, f"{fps:.0f} fps", (w - 20, 16), anchor="topright", colour=(150, 150, 150))
        # crosshair
        mx, my = pygame.mouse.get_pos()
        pygame.draw.circle(screen, (240, 240, 240), (mx, my), 9, 2)
        pygame.draw.line(screen, (240, 240, 240), (mx - 14, my), (mx - 5, my), 2)
        pygame.draw.line(screen, (240, 240, 240), (mx + 5, my), (mx + 14, my), 2)
        pygame.draw.line(screen, (240, 240, 240), (mx, my - 14), (mx, my - 5), 2)
        pygame.draw.line(screen, (240, 240, 240), (mx, my + 5), (mx, my + 14), 2)
