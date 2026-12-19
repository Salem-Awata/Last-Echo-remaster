import unittest
from types import SimpleNamespace
from last_echo.knight_sprites import knight_pose, load_sheets, SHEETS


class KnightPoseTests(unittest.TestCase):
    def test_pose_selection(self):
        p = SimpleNamespace(visual_motion=(0, 0), dash_time=0, visual_hurt=0)
        self.assertEqual(knight_pose(p)[0], "Idle")
        p.visual_motion = (1, 0)
        self.assertEqual(knight_pose(p)[0], "Walk")
        p.visual_running = True
        self.assertEqual(knight_pose(p)[0], "Run")
        p.dash_time = 0.1
        p.dash_direction = (1, 0)
        self.assertEqual(knight_pose(p)[0], "Rolling")
        p.visual_hurt = 0.1
        self.assertEqual(knight_pose(p)[0], "TakeDamage")

    def test_sheets(self):
        load_sheets()
        for name in ("Idle", "Run", "Walk", "TakeDamage", "Rolling"):
            self.assertIn(name, SHEETS)
            self.assertEqual(SHEETS[name].get_size(), (1920, 1024))
