"""Moon Collection sprites for the visual layer."""
from functools import lru_cache
from pathlib import Path
import math
import pygame
from last_echo.asset_visuals import load_image
from last_echo.assets_config import MAGE, TOWER, CASTLE, TOWER_IDLE
from last_echo.sprite_colors import palette_sprite

@lru_cache(maxsize=256)
def mage_frame(direction, walking, frame, size):
    sheet = load_image(MAGE)
    if sheet is None or sheet.get_size() != (192, 1152):
        return None
    row = direction * 3 + int(walking)
    cell = sheet.subsurface((frame * 32, row * 48, 32, 48))
    return pygame.transform.scale(cell, (max(1, round(32 * size)), max(1, round(48 * size))))

def draw_mage(surface, player, x, foot_y, zoom):
    dx, dy = getattr(player, "visual_motion", (0, 0))
    walking = math.hypot(dx, dy) > 0.00001
    if walking:
        angle = math.atan2((dx + dy) * 0.5, dx - dy)
        sector = round(angle / (math.pi / 4)) % 8
        player.moon_direction = (6, 5, 0, 1, 2, 3, 4, 7)[sector]
    direction = getattr(player, "moon_direction", 0)
    frame = int(pygame.time.get_ticks() / (110 if walking else 180)) % 6
    scale = max(1, round(zoom * 1.3 * 100)) / 100
    image = mage_frame(direction, walking, frame, scale)
    if image is None:
        return False
    surface.blit(image, (round(x - image.get_width() / 2), round(foot_y - 45 * scale)))
    return True

@lru_cache(maxsize=23)
def tower_source(frame):
    sheet = load_image(TOWER)
    if sheet is None or sheet.get_size() != (512, 384):
        return None
    cell = sheet.subsurface(((frame % 8) * 64, (frame // 8) * 96, 64, 96))
    return cell.copy()


@lru_cache(maxsize=192)
def tower_frame(size, frame, palette="cold"):
    cell = tower_source(frame)
    if cell is None:
        return None
    from last_echo.assets_config import INK,GUN,SLATE,STEEL,FROST,SERVICE,ALARM
    # Machine casing shares the same ramps as mobile constructs.
    tile=cell.copy()
    for x in range(tile.get_width()):
        for y in range(tile.get_height()):
            c=tile.get_at((x,y))
            if c.a:
                tone=(INK,GUN,SLATE,STEEL,FROST)[min(4,sum(c[:3])//115)]
                if y<27:
                    tone=ALARM if 16<=frame<=22 else SERVICE
                tile.set_at((x,y),tone)
    return pygame.transform.scale(tile,(size,round(size*1.5)))


def draw_tower(surface, x, foot_y, zoom, palette="cold",frame=None):
    if frame is None:
        frame = TOWER_IDLE[(pygame.time.get_ticks() // 160) % len(TOWER_IDLE)]
    image = tower_frame(max(2, round(38 * zoom)), frame, palette)
    if image is None:
        return False
    surface.blit(image, (round(x - image.get_width() / 2), round(foot_y - image.get_height() * 0.96)))
    return True

@lru_cache(maxsize=1)
def castle_crest():
    sheet = load_image(CASTLE)
    if sheet is None or sheet.get_size() != (2560, 416):
        return None
    cell = sheet.subsurface((2304, 0, 256, 416))
    bounds = cell.get_bounding_rect()
    if not bounds:
        return None
    cell = cell.subsurface(bounds)
    return pygame.transform.scale(cell, (64, max(1, round(64 * cell.get_height() / cell.get_width()))))

@lru_cache(maxsize=1)
def castle_source():
    sheet = load_image(CASTLE)
    if sheet is None or sheet.get_size() != (2560, 416):
        return None
    cell = sheet.subsurface((2304, 0, 256, 416))
    bounds = cell.get_bounding_rect()
    return cell.subsurface(bounds).copy() if bounds else None


@lru_cache(maxsize=32)
def castle_landmark(width):
    cell = castle_source()
    if cell is None:
        return None
    cell = palette_sprite(cell, "cold")
    return pygame.transform.scale(cell, (width, max(1, round(width * cell.get_height() / cell.get_width()))))
