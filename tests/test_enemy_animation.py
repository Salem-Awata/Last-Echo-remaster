import unittest
from types import SimpleNamespace
from last_echo.enemy_visuals import EnemyAnimations


class AnimationTests(unittest.TestCase):
    def test_states_and_departure(self):
        enemy = SimpleNamespace(x=2, y=3, kind="stalker", hit_flash=0,
                                attack_timer=0, visual_direction=(0, 0))
        animations = EnemyAnimations()
        animations.update([enemy], 0.1)
        self.assertEqual(animations.pose_for(enemy).state, "idle")
        enemy.visual_direction = (1, 0)
        animations.update([enemy], 0.1)
        self.assertEqual(animations.pose_for(enemy).state, "walk")
        enemy.attack_timer = 0.95
        animations.update([enemy], 0.1)
        self.assertEqual(animations.pose_for(enemy).state, "attack")
        enemy.hit_flash = 0.1
        animations.update([enemy], 0.1)
        self.assertEqual(animations.pose_for(enemy).state, "hurt")
        animations.update([], 0.1)
        self.assertEqual(animations.departed[0].state, "die")
        animations.update([], 0.5)
        self.assertFalse(animations.departed)


    def test_cached_pose_frames(self):
        from last_echo.enemy_visuals import ENEMY_COLORS, enemy_frame
        for kind in ENEMY_COLORS:
            for direction in range(4):
                for pose in ("idle", "walk", "attack", "hurt", "die"):
                    frame = enemy_frame(kind, direction, 0, pose == "hurt", 64, pose)
                    self.assertIs(frame, enemy_frame(kind, direction, 0, pose == "hurt", 64, pose))
                start = enemy_frame(kind, direction, 0, False, 64, "die")
                end = enemy_frame(kind, direction, 3, False, 64, "die")
                self.assertLess(end.get_height(), start.get_height())
