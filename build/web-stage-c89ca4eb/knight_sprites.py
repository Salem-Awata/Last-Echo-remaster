"""Knight animation rendering. Gameplay coordinates remain unchanged."""
import math
from functools import lru_cache
from pathlib import Path

import pygame

SHEET_DIR = Path(__file__).parent / "assets" / "knight" / "Spritesheets" / "With shadows"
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
    for name in ("Idle", "Walk", "Run"):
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
    return pygame.transform.smoothscale(image, (size, size)), round(foot_anchor(animation, direction) * scale)


def draw_knight(surface, player, x, foot_y, zoom):
    load_sheets()
    if "Idle" not in SHEETS:
        return False
    dx, dy = getattr(player, "visual_motion", (0.0, 0.0))
    moving = math.hypot(dx, dy) > 0.00001
    if moving:
        # Project grid motion into screen directions. Row 0 faces down-right.
        screen_dx, screen_dy = dx - dy, (dx + dy) * 0.5
        angle = math.atan2(screen_dy, screen_dx)
        player.sprite_direction = round((angle - math.pi / 4) / (math.pi / 4)) % 8
    direction = getattr(player, "sprite_direction", 1)
    animation = "Idle"
    if moving and "Walk" in SHEETS:
        animation = "Walk"
    if moving and getattr(player, "visual_running", False) and "Run" in SHEETS:
        animation = "Run"
    fps = 14 if animation == "Run" else (12 if moving else 8)
    frame = int(pygame.time.get_ticks() * fps / 1000) % FRAMES
    # The art's visible height is roughly 65 pixels in a 128-pixel cell.
    scale_percent = max(1, round(zoom * 0.62 * 100))
    image, anchor_y = scaled_frame(animation, direction, frame, scale_percent)
    surface.blit(image, (round(x - image.get_width() / 2), round(foot_y - anchor_y)))
    return True
