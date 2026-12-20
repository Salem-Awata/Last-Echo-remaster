import unittest
from types import SimpleNamespace
from last_echo.character_sprites import hunter_pose, action_image, SHEETS


class HunterAnimationTests(unittest.TestCase):
    def test_pose_priority(self):
        player = SimpleNamespace(health=100, dash_time=0, dash_duration=0.2,
                                 visual_hurt=0, visual_motion=(0, 0))
        self.assertEqual(hunter_pose(player, 1)[0], "idle")
        player.visual_motion = (1, 0)
        self.assertEqual(hunter_pose(player, 1)[0], "walk")
        player.dash_time = 0.1
        self.assertEqual(hunter_pose(player, 1)[0], "dash")
        player.visual_hurt = 0.1
        self.assertEqual(hunter_pose(player, 1)[0], "hurt")
        player.health = 0
        self.assertEqual(hunter_pose(player, 1), ("die", 0))
        self.assertEqual(hunter_pose(player, 2), ("die", 1))

    def test_action_sheets(self):
        for state in ("dash", "dash_attack", "special_dash", "attack", "alternate",
                      "jump_up_attack", "jump_down_attack", "idle_up_attack", "hurt", "die"):
            self.assertIn(state, SHEETS["hunter"])
            for left in (True, False):
                self.assertIsNotNone(action_image("hunter", state, 0.5, left, 100))


if __name__ == "__main__":
    unittest.main()
