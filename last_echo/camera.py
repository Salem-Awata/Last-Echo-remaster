"""
Camera: position, zoom and smooth follow for the isometric view.

Student explanation: the camera is like a video camera. It has a position
(x, y in world units) and a zoom level. Everything is drawn relative to
it. It also knows the zoom-dependent tile sizes the renderer needs, so
the renderer no longer uses global variables.

Pure math + no Pygame, so it is easy to test.
"""

from last_echo.iso_projection import (
    HALF_HEIGHT, HALF_WIDTH, SCREEN_HEIGHT, SCREEN_WIDTH, TILE_HEIGHT,
    screen_to_map, world_to_screen,
)

DEFAULT_ZOOM = 1.25
MIN_ZOOM = 0.15
MAX_ZOOM = 5.0
CAMERA_FOLLOW_SPEED = 8.0
WALL_HEIGHT_TILES = 18


class Camera:
    def __init__(self, x=0.0, y=0.0, zoom=DEFAULT_ZOOM):
        self.x = x
        self.y = y
        self.zoom = zoom
        self.saved_zoom = zoom  # restored when leaving overview mode

    # --- zoom-dependent tile sizes (single source for the renderer) ---

    @property
    def zoomed_half_width(self):
        return HALF_WIDTH * self.zoom

    @property
    def zoomed_half_height(self):
        return HALF_HEIGHT * self.zoom

    @property
    def zoomed_tile_height(self):
        return TILE_HEIGHT * self.zoom

    @property
    def wall_height(self):
        return round(WALL_HEIGHT_TILES * self.zoom)

    def set_zoom(self, value):
        self.zoom = max(MIN_ZOOM, min(MAX_ZOOM, value))

    # --- coordinate conversion (delegates to iso_projection) ---

    def world_to_screen(self, column, row):
        return world_to_screen(column, row, self)

    def screen_to_map(self, sx, sy):
        return screen_to_map(sx, sy, self)

    # --- movement ---

    def center_on(self, column, row):
        """Put the camera exactly on a world position (no smoothing)."""
        self.x = (column - row) * self.zoomed_half_width
        self.y = (column + row) * self.zoomed_half_height + self.zoomed_half_height

    def follow(self, column, row, dt):
        """Smoothly move the camera toward the player (lerp / interpolation).

        Lerp means: move a fraction of the remaining distance each frame,
        so the camera glides instead of jumping.
        """
        target_x = (column - row) * self.zoomed_half_width
        target_y = (column + row) * self.zoomed_half_height + self.zoomed_half_height
        factor = min(1.0, CAMERA_FOLLOW_SPEED * dt)
        self.x += (target_x - self.x) * factor
        self.y += (target_y - self.y) * factor

    # --- overview mode (M key): fit the whole map on screen ---

    def enter_overview(self, grid_width, grid_height, cells=None):
        """Fit the whole map, or only the supplied content cells, on screen.

        cells is an optional iterable of (column, row) cells. Supplying the
        generated rooms/corridors avoids fitting empty grid space and keeps
        the visible map centered. The two-argument form retains the original
        full-grid behaviour for callers and tests.
        """
        self.saved_zoom = self.zoom
        hw, hh, th = HALF_WIDTH, HALF_HEIGHT, TILE_HEIGHT
        if cells is None:
            min_wx, max_wx = -grid_height * hw, grid_width * hw
            min_wy = -WALL_HEIGHT_TILES
            max_wy = (grid_width + grid_height - 2) * hh + th + 16
        else:
            min_wx = min_wy = float("inf")
            max_wx = max_wy = float("-inf")
            for column, row in cells:
                wx = (column - row) * hw
                wy = (column + row) * hh
                min_wx = min(min_wx, wx - hw)
                max_wx = max(max_wx, wx + hw)
                min_wy = min(min_wy, wy - WALL_HEIGHT_TILES)
                max_wy = max(max_wy, wy + th)
            if min_wx == float("inf"):
                # Empty content: fall back to the full grid rather than
                # producing an invalid zoom or camera position.
                min_wx, max_wx = -grid_height * hw, grid_width * hw
                min_wy = -WALL_HEIGHT_TILES
                max_wy = (grid_width + grid_height - 2) * hh + th + 16
        z = min(SCREEN_WIDTH * 0.95 / (max_wx - min_wx),
                SCREEN_HEIGHT * 0.82 / (max_wy - min_wy))
        self.set_zoom(z)
        self.x = (min_wx + max_wx) / 2 * self.zoom
        self.y = (min_wy + max_wy) / 2 * self.zoom

    def exit_overview(self, column, row):
        self.set_zoom(self.saved_zoom)
        self.center_on(column, row)
