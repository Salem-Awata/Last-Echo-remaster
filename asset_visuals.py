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


@lru_cache(maxsize=1)
def new_sheet():
    return load_image(ASSETS / "tileset.png")


@lru_cache(maxsize=512)
def terrain_tile(tile_id, width, shade=0):
    sheet = new_sheet()
    if sheet is None:
        return None
    # The first seven cells are complete stone blocks. Keep their top faces
    # for the floor so neighbouring tiles meet without overlapping sides.
    index = tile_id % 7
    cell = sheet.subsurface((index * 32, 0, 32, 32)).copy()
    mask = pygame.Surface((32, 32), pygame.SRCALPHA)
    pygame.draw.polygon(mask, (255, 255, 255, 255), [(16, 0), (31, 8), (16, 16), (0, 8)])
    cell.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    tile = pygame.transform.scale(cell.subsurface((0, 0, 32, 16)), (width, max(1, width // 2)))
    # Small brightness changes keep the same artwork from looking stamped.
    if shade:
        amount = abs(shade) * 2
        mode = pygame.BLEND_RGB_ADD if shade > 0 else pygame.BLEND_RGB_SUB
        tile.fill((amount, amount, amount), special_flags=mode)
    return tile


def draw_terrain(surface, x, y, cam, variant, shade=0):
    width = max(1, round(48 * cam.zoom))
    tile = terrain_tile(variant, width, shade)
    if tile is None:
        return False
    surface.blit(tile, (round(x - width / 2), round(y)))
    return True


@lru_cache(maxsize=80)
def wall_tile(variant, width):
    sheet = new_sheet()
    if sheet is None:
        return None
    index = variant % 5
    cell = sheet.subsurface((5 * 32, 3 * 32, 32, 32))
    return pygame.transform.scale(cell, (width, width))


def draw_wall_tile(surface, x, y, cam):
    width = max(1, round(48 * cam.zoom))
    tile = wall_tile(0, width)
    if tile is None:
        return False
    surface.blit(tile, (round(x - width / 2), round(y - width / 2)))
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

@lru_cache(maxsize=128)
def nature_sprite(index, width):
    sheet = new_sheet()
    if sheet is None:
        return None
    if index < 5:
        cell = sheet.subsurface((index * 32, 128, 32, 96))
    else:
        cell = sheet.subsurface(((index % 10) * 32, (index // 10) * 32, 32, 32))
    bounds = cell.get_bounding_rect()
    if not bounds:
        return None
    cell = cell.subsurface(bounds)
    return pygame.transform.scale(cell, (width, max(1, round(width * cell.get_height() / cell.get_width()))))

def draw_nature(surface, index, x, foot_y, zoom):
    width = max(1, round((22 if index < 5 else 34) * zoom))
    image = nature_sprite(index, width)
    if image is None:
        return
    surface.blit(image, (round(x - width / 2), round(foot_y - image.get_height())))

@lru_cache(maxsize=96)
def prop_sprite(index, width):
    sheet = new_sheet()
    if sheet is None:
        return None
    cell = sheet.subsurface(((index % 10) * 32, (index // 10) * 32, 32, 32))
    bounds = cell.get_bounding_rect()
    if not bounds:
        return None
    cell = cell.subsurface(bounds)
    return pygame.transform.scale(cell, (width, max(1, round(width * cell.get_height() / cell.get_width()))))

def draw_moon_prop(surface, kind, x, foot_y, zoom):
    index = {"wall": 26, "cover": 34, "destructible_crate": 35,
             "destructible_barrel": 33}.get(kind, 35)
    width = max(1, round((20 if index == 33 else 40) * zoom))
    image = prop_sprite(index, width)
    if image is None:
        return False
    surface.blit(image, (round(x - width / 2), round(foot_y - image.get_height() * 0.9)))
    return True
