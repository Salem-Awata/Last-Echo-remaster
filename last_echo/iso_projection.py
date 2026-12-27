"""
Isometric projection: grid/world coordinates <-> screen pixels.

Student explanation: our world is a grid of diamond tiles. This module
converts a tile position into screen pixels and back. It is pure math -
no Pygame - so it is easy to test and explain.

We keep the 2:1 diamond ratio: TILE_WIDTH=48, TILE_HEIGHT=24.
"""

import os

TILE_WIDTH = 48
TILE_HEIGHT = 24
HALF_WIDTH = TILE_WIDTH // 2   # 24
HALF_HEIGHT = TILE_HEIGHT // 2  # 12

# 640x360 is 16:9, so it fills 1280x720, 1920x1080 and 2560x1440 in whole steps.
# The legacy art keeps its old frame, because its look must stay identical.
SCREEN_WIDTH = 640
SCREEN_HEIGHT = 360 if os.environ.get("LAST_ECHO_ART") == "steel" else 400


def world_to_screen(column, row, cam):
    """World (grid) position -> screen pixel, using the camera.

    cam needs .x, .y (camera position in world units) and .zoom.
    """
    wx = (column - row) * HALF_WIDTH * cam.zoom
    wy = (column + row) * HALF_HEIGHT * cam.zoom
    return wx - cam.x + SCREEN_WIDTH * 0.5, wy - cam.y + SCREEN_HEIGHT * 0.5


def screen_to_map(sx, sy, cam):
    """Screen pixel -> world (grid) position. Inverse of world_to_screen.

    Used for mouse aiming: where is the mouse in the world?
    """
    a = (sx - SCREEN_WIDTH * 0.5 + cam.x) / (HALF_WIDTH * cam.zoom)
    b = (sy - SCREEN_HEIGHT * 0.5 + cam.y) / (HALF_HEIGHT * cam.zoom)
    return (a + b) / 2, (b - a) / 2


def render_projected_to_screen(wx, wy, cam):
    """Snap world pixels and camera offsets separately, like the floor cache."""
    ox = round(SCREEN_WIDTH * 0.5 - cam.x)
    oy = round(SCREEN_HEIGHT * 0.5 - cam.y)
    return round(wx * cam.zoom) + ox, round(wy * cam.zoom) + oy


def render_world_to_screen(column, row, cam):
    """Pixel-aligned projection for drawing. Keep physics projection continuous."""
    wx = (column - row) * HALF_WIDTH
    wy = (column + row) * HALF_HEIGHT
    return render_projected_to_screen(wx, wy, cam)
