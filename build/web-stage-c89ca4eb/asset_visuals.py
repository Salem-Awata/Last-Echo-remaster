"""Cached terrain and critter artwork for the isometric renderer."""
from functools import lru_cache
from pathlib import Path
import math
import pygame

ASSETS = Path(__file__).parent / "assets"


@lru_cache(maxsize=40)
def load_image(path):
    try:
        return pygame.image.load(str(path))
    except (pygame.error, FileNotFoundError):
        return None


@lru_cache(maxsize=160)
def terrain_tile(tile_id, width):
    image = load_image(ASSETS / "tileset" / "separated images" / f"tile_{tile_id:03d}.png")
    if image is None:
        return None
    return pygame.transform.scale(image, (width, width))


def draw_terrain(surface, x, y, cam, variant):
    width = max(1, round(48 * cam.zoom))
    tile = terrain_tile(variant, width)
    if tile is None:
        return False
    surface.blit(tile, (round(x - width / 2), round(y - width / 4)))
    return True


def critter_frame(kind, direction, frame):
    root = ASSETS / "critters" / kind
    if kind == "badger":
        sheet = load_image(root / f"critter_badger_{direction}_walk.png")
        w, h, count = 42, 32, 9
    elif kind == "stag":
        sheet = load_image(root / f"critter_stag_{direction}_walk.png")
        w, h, count = 32, 41, 11
    elif kind == "boar":
        return load_image(root / f"boar_{direction}_run_{frame % 4}.png")
    else:
        sheet = load_image(root / "wolf-run.png")
        w, h, count = 64, 64, 8
    if sheet is None:
        return None
    row = {"SE": 0, "SW": 1, "NW": 2, "NE": 3}[direction] if kind == "wolf" else 0
    return sheet.subsurface(((frame % count) * w, row * h, w, h))


@lru_cache(maxsize=256)
def scaled_critter(kind, direction, frame, size):
    image = critter_frame(kind, direction, frame)
    if image is None:
        return None
    w, h = image.get_size()
    return pygame.transform.scale(image, (max(1, round(w * size / h)), size))


def draw_critter(surface, enemy, x, y, zoom):
    kind = ("badger", "boar", "stag", "wolf")[int(abs(enemy.start_x * 13 + enemy.start_y * 7)) % 4]
    dx, dy = getattr(enemy, "visual_direction", (1, 0))
    screen_x, screen_y = dx - dy, (dx + dy) * 0.5
    direction = ("S" if screen_y >= 0 else "N") + ("E" if screen_x >= 0 else "W")
    # Cache only the small repeating frame index.
    count = {"badger": 9, "boar": 4, "stag": 11, "wolf": 8}[kind]
    frame = int(pygame.time.get_ticks() / 100) % count
    size = max(1, round({"badger": 28, "boar": 30, "stag": 37, "wolf": 34}[kind] * zoom))
    image = scaled_critter(kind, direction, frame, size)
    if image is None:
        return False
    surface.blit(image, (round(x - image.get_width() / 2), round(y - image.get_height() * 0.82)))
    return True
