import copy
import unittest

from last_echo.camera import Camera
from last_echo.iso_projection import (
    HALF_WIDTH, HALF_HEIGHT, SCREEN_WIDTH, SCREEN_HEIGHT,
    render_projected_to_screen, render_world_to_screen,
)


class RenderProjectionTests(unittest.TestCase):
    def test_actor_and_floor_use_same_pixel_origin(self):
        for zoom in (2.0, 2.5, 2.6, 3.0):
            cam = Camera(123.4, 201.7, zoom)
            for column in range(12):
                for row in range(12):
                    wx = (column - row) * HALF_WIDTH
                    wy = (column + row) * HALF_HEIGHT
                    floor = render_projected_to_screen(wx, wy, cam)
                    actor = render_world_to_screen(column, row, cam)
                    self.assertEqual(actor, floor)

    def test_camera_scroll_across_chunk_boundary(self):
        cam = Camera(100.2, 200.4, 2.5)
        view = copy.copy(cam)
        view.x, view.y = round(cam.x), round(cam.y)
        before = render_projected_to_screen(120, 96, view)
        view.x += 256
        after = render_projected_to_screen(120, 96, view)
        self.assertEqual(after, (before[0] - 256, before[1]))

    def test_centered_player_stays_within_one_pixel(self):
        cam = Camera()
        for i in range(100):
            column, row = 10 + i * 0.013, 8 + i * 0.009
            cam.center_on(column, row)
            view = copy.copy(cam)
            view.x, view.y = round(cam.x), round(cam.y)
            x, y = render_world_to_screen(column, row, view)
            self.assertLessEqual(abs(x - SCREEN_WIDTH / 2), 1)
            self.assertLessEqual(abs(y + round(view.zoomed_half_height) - SCREEN_HEIGHT / 2), 1)


if __name__ == "__main__":
    unittest.main()
