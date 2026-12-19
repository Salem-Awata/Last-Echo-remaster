"""Knight animation rendering. Gameplay coordinates remain unchanged."""
import math
from functools import lru_cache
from pathlib import Path

import pygame

SHEET_DIR = Path(__file__).parent.parent / "assets" / "knight" / "Spritesheets" / "With shadows"
FRAME_SIZE = 128
FRAMES = 15
DIRECTIONS = 8
SHEETS = {}
_loaded = False


def load_sheets():
    global _loaded
    if _loaded:
        return
    _loaded = True
    for name in ("Idle", "Walk", "Run", "TakeDamage", "Rolling"):
        path = SHEET_DIR / (name + ".png")
        if not path.is_file():
            continue
        try:
            sheet = pygame.image.load(str(path))
        except pygame.error:
            continue
        if sheet.get_size() == (FRAME_SIZE * FRAMES, FRAME_SIZE * DIRECTIONS):
            SHEETS[name] = sheet


@lru_cache(maxsize=24)
def foot_anchor(animation, direction):
    """Find the feet without treating the dark painted shadow as the floor."""
    sheet = SHEETS[animation]
    bottoms = []
    for frame in range(FRAMES):
        cell = sheet.subsurface((frame * FRAME_SIZE, direction * FRAME_SIZE,
                                 FRAME_SIZE, FRAME_SIZE))
        bounds = cell.get_bounding_rect()
        bottom = bounds.bottom
        for y in range(bounds.bottom - 1, max(bounds.top, bounds.bottom - 36) - 1, -1):
            if any((lambda c: c.a > 100 and max(c.r, c.g, c.b) > 75)(cell.get_at((x, y)))
                   for x in range(bounds.left, bounds.right)):
                bottom = y + 1
                break
        bottoms.append(bottom)
    return sorted(bottoms)[len(bottoms) // 2]


@lru_cache(maxsize=256)
def scaled_frame(animation, direction, frame, scale_percent):
    sheet = SHEETS[animation]
    cell = pygame.Rect(frame * FRAME_SIZE, direction * FRAME_SIZE, FRAME_SIZE, FRAME_SIZE)
    image = sheet.subsurface(cell)
    scale = scale_percent / 100
    size = max(1, round(FRAME_SIZE * scale))
    return pygame.transform.scale(image, (size, size)), round(foot_anchor(animation, direction) * scale)


def sprite_direction(dx, dy, default=1):
    if math.hypot(dx, dy) < 0.00001:
        return default
    screen_dx, screen_dy = dx - dy, (dx + dy) * 0.5
    return round((math.atan2(screen_dy, screen_dx) - math.pi / 4) / (math.pi / 4)) % 8


def knight_pose(player):
    dx, dy = getattr(player, "visual_motion", (0.0, 0.0))
    direction = getattr(player, "sprite_direction", 1)
    if getattr(player, "visual_hurt", 0) > 0:
        return "TakeDamage", direction, max(0, min(1, 1 - player.visual_hurt / 0.15))
    if player.dash_time > 0:
        direction = sprite_direction(*player.dash_direction, direction)
        return "Rolling", direction, max(0, min(1, 1 - player.dash_time / 0.15))
    direction = sprite_direction(dx, dy, direction)
    moving = math.hypot(dx, dy) > 0.00001
    animation = "Run" if moving and getattr(player, "visual_running", False) else "Walk" if moving else "Idle"
    return animation, direction, None


def draw_knight(surface, player, x, foot_y, zoom):
    load_sheets()
    if "Idle" not in SHEETS:
        return False
    animation, direction, progress = knight_pose(player)
    player.sprite_direction = direction
    if animation not in SHEETS:
        animation = "Idle"
    if progress is None:
        fps = {"Run": 14, "Walk": 12, "Idle": 8}.get(animation, 8)
        frame = int(pygame.time.get_ticks() * fps / 1000) % FRAMES
    else:
        frame = min(FRAMES - 1, int(progress * FRAMES))
    scale_percent = max(1, round(zoom * 0.62 * 100))
    image, anchor_y = scaled_frame(animation, direction, frame, scale_percent)
    surface.blit(image, (round(x - image.get_width() / 2), round(foot_y - anchor_y)))
    return True


@lru_cache(maxsize=128)
def ghost_frame(direction, scale_percent, opacity):
    image, anchor = scaled_frame("Walk", direction, 0, scale_percent)
    ghost = image.copy()
    ghost.set_alpha(opacity)
    return ghost, anchor


def draw_knight_ghost(surface, x, foot_y, zoom, direction, life):
    load_sheets()
    if "Walk" not in SHEETS:
        return
    row = sprite_direction(*direction)
    opacity = max(0, min(160, round(life / 0.15 * 160 / 20) * 20))
    image, anchor = ghost_frame(row, max(1, round(zoom * 0.62 * 100)), opacity)
    surface.blit(image, (round(x - image.get_width() / 2), round(foot_y - anchor)))
