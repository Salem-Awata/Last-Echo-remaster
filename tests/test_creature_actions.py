import unittest
from types import SimpleNamespace
from last_echo.npc_states import (ATTACK_PROFILES, update_attack_state, clear_view,
                        attack_contains, attack_outline)
from last_echo.character_sprites import SHEETS, load_sheet, action_image, enemy_image
from last_echo.enemy_visuals import EnemyPose


class CreatureActionTests(unittest.TestCase):
    def test_each_cycle_hits_once_after_warning(self):
        for kind, (windup, active, recovery, reach) in ATTACK_PROFILES.items():
            with self.subTest(kind=kind):
                enemy = SimpleNamespace(kind=kind)
                self.assertFalse(update_attack_state(enemy, reach, 0.01))
                self.assertEqual(enemy.attack_phase, "windup")
                self.assertFalse(update_attack_state(enemy, reach, windup / 2))
                self.assertTrue(update_attack_state(enemy, reach, windup))
                self.assertFalse(update_attack_state(enemy, reach, active))
                self.assertEqual(enemy.attack_phase, "recover")
                self.assertFalse(update_attack_state(enemy, reach, recovery))
                self.assertEqual(enemy.attack_phase, "ready")
                self.assertEqual(enemy.attack_count, 1)

    def test_escape_and_obstacles_prevent_impact(self):
        for kind, (windup, _, _, reach) in ATTACK_PROFILES.items():
            enemy = SimpleNamespace(kind=kind)
            update_attack_state(enemy, reach, 0.01)
            self.assertFalse(update_attack_state(enemy, reach + 1, windup))
            enemy = SimpleNamespace(kind=kind)
            update_attack_state(enemy, reach, 0.01)
            self.assertFalse(update_attack_state(enemy, reach, windup, visible=False))

    def test_action_sheets_and_fallback_poses(self):
        for kind in ATTACK_PROFILES:
            for pose, entry in SHEETS[kind].items():
                with self.subTest(kind=kind, pose=pose):
                    self.assertTrue(load_sheet(*entry))
            for state in ("idle", "walk", "windup", "attack", "recover", "hurt", "die"):
                for phase in (1, 2, 3):
                    pose = EnemyPose(0, 0, kind, 1, state, 0.08, phase, 1)
                    self.assertIsNotNone(enemy_image(pose, 64))

    def test_shapes_respect_facing_and_reach(self):
        for kind, (_, _, _, reach) in ATTACK_PROFILES.items():
            self.assertTrue(attack_contains(kind, reach * 0.5, 0, (1, 0)))
            self.assertFalse(attack_contains(kind, reach + 1, 0, (1, 0)))
            self.assertGreater(len(attack_outline(kind, (1, 0))), 2)
        for kind in ("stalker", "brute", "ravager"):
            self.assertFalse(attack_contains(kind, -0.3, 0, (1, 0)))
        self.assertTrue(attack_contains("phantom", -0.3, 0, (1, 0)))

    def test_visibility_uses_grid(self):
        grid = SimpleNamespace(is_traversable=lambda x, y: (x, y) != (2, 0))
        self.assertFalse(clear_view(grid, 0, 0, 4, 0))
        self.assertTrue(clear_view(grid, 0, 1, 4, 1))


if __name__ == "__main__":
    unittest.main()
