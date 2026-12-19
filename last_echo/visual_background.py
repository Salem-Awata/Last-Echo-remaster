"""Seeded, cached space scenery for the visual layer."""
import math
import random

import pygame

from last_echo.iso_projection import SCREEN_WIDTH, SCREEN_HEIGHT


def nebula_glow(color, width, height, strength):
    """Make a soft oval at low resolution, then enlarge it once."""
    small = pygame.Surface((max(2, width // 4), max(2, height // 4)), pygame.SRCALPHA)
    w, h = small.get_size()
    for step in range(24, 0, -1):
        rw, rh = max(1, w * step // 24), max(1, h * step // 24)
        alpha = round(strength * (1 - step / 25) ** 2)
        pygame.draw.ellipse(small, (*color, alpha),
                            ((w - rw) // 2, (h - rh) // 2, rw, rh))
    return pygame.transform.smoothscale(small, (width, height))


def distant_objects(rng):
    """Small, quiet silhouettes on their own parallax layer."""
    layer = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
    positions = [(0.19, 0.24), (0.73, 0.18), (0.87, 0.68)]
    # Jitter the positions so each seed has its own composition.
    points = [(round(SCREEN_WIDTH * x) + rng.randint(-35, 35),
               round(SCREEN_HEIGHT * y) + rng.randint(-25, 25)) for x, y in positions]
    x, y = points[0]
    pygame.draw.circle(layer, (66, 82, 107, 145), (x, y), 13)
    pygame.draw.circle(layer, (21, 33, 54, 220), (x + 5, y - 3), 12)
    pygame.draw.circle(layer, (83, 98, 119, 105), (x - 6, y + 3), 2)
    x, y = points[1]
    ring = pygame.Surface((44, 24), pygame.SRCALPHA)
    pygame.draw.arc(ring, (79, 97, 121, 145), (2, 5, 40, 14), 0.2, 2.5, 2)
    pygame.draw.arc(ring, (79, 97, 121, 145), (2, 5, 40, 14), 3.2, 5.5, 2)
    ring = pygame.transform.rotate(ring, -17)
    layer.blit(ring, ring.get_rect(center=(x, y)))
    x, y = points[2]
    pygame.draw.polygon(layer, (76, 83, 105, 155),
                        [(x - 7, y), (x - 3, y - 5), (x + 5, y - 4),
                         (x + 8, y + 1), (x + 2, y + 5), (x - 5, y + 4)])
    pygame.draw.line(layer, (105, 112, 132, 140), (x - 4, y - 2), (x + 3, y - 3))
    # Keep only the small patches containing each object.
    patches = []
    for x, y in points:
        rect = pygame.Rect(x - 30, y - 25, 60, 50).clip(layer.get_rect())
        patches.append((layer.subsurface(rect).copy(), rect.topleft))
    return patches


class SpaceBackground:
    def __init__(self, seed):
        rng = random.Random(seed + 1001)
        self.base = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        for y in range(SCREEN_HEIGHT):
            shade = y * 12 // SCREEN_HEIGHT
            pygame.draw.line(self.base, (8 + shade // 2, 15 + shade, 29 + shade),
                             (0, y), (SCREEN_WIDTH, y))
        # Overlapping, off-center clouds make the glow uneven.
        for color, center, size, strength in [
            ((105, 70, 160), (245, 270), (540, 300), 75),
            ((93, 65, 144), (355, 310), (290, 200), 45),
            ((32, 132, 155), (1030, 360), (480, 340), 65),
            ((32, 119, 145), (935, 410), (260, 180), 38),
        ]:
            glow = nebula_glow(color, *size, strength)
            self.base.blit(glow, glow.get_rect(center=center))

        self.stars = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        clusters = [(rng.randrange(SCREEN_WIDTH), rng.randrange(SCREEN_HEIGHT))
                    for _ in range(4)]
        gaps = [(rng.randrange(SCREEN_WIDTH), rng.randrange(SCREEN_HEIGHT))
                for _ in range(3)]
        for i in range(210):
            if i < 85:
                cx, cy = rng.choice(clusters)
                x, y = round(rng.gauss(cx, 65)), round(rng.gauss(cy, 36))
            else:
                x, y = rng.randrange(SCREEN_WIDTH), rng.randrange(SCREEN_HEIGHT)
            if not (0 <= x < SCREEN_WIDTH and 0 <= y < SCREEN_HEIGHT):
                continue
            if any(((x - gx) / 105) ** 2 + ((y - gy) / 70) ** 2 < 1
                   for gx, gy in gaps):
                continue
            brightness = rng.randint(55, 140)
            radius = rng.choices((1, 2), weights=(9, 1))[0]
            pygame.draw.circle(self.stars, (brightness // 2, brightness, min(255, brightness + 20), 210),
                               (x, y), radius)
        self.objects = distant_objects(rng)

    @staticmethod
    def draw_layer(surface, layer, x, y):
        # Wrap cached layers at the screen edges.
        x %= SCREEN_WIDTH
        y %= SCREEN_HEIGHT
        for dx in (x - SCREEN_WIDTH, x):
            for dy in (y - SCREEN_HEIGHT, y):
                surface.blit(layer, (dx, dy))

    def draw(self, surface, cam=None, seconds=0):
        surface.blit(self.base, (0, 0))
        x, y = (cam.x, cam.y) if cam is not None else (0, 0)
        self.draw_layer(surface, self.stars, round(-x * 0.025), round(-y * 0.025))
        ox = round(-x * 0.012 + seconds * 0.35)
        oy = round(-y * 0.012)
        for image, (px, py) in self.objects:
            sx, sy = (px + ox) % SCREEN_WIDTH, (py + oy) % SCREEN_HEIGHT
            for dx in (sx, sx - SCREEN_WIDTH):
                for dy in (sy, sy - SCREEN_HEIGHT):
                    surface.blit(image, (dx, dy))
