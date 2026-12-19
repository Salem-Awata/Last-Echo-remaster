import unittest
from last_echo.enemy_visuals import enemy_kind


class EnemyVisualTests(unittest.TestCase):
    def test_unlocks_and_boss(self):
        self.assertEqual(enemy_kind(1, 8), "stalker")
        self.assertEqual(enemy_kind(5, 0), "architect")
        self.assertEqual(enemy_kind(10, 0), "architect")
        self.assertEqual(enemy_kind(15, 0), "architect")
        self.assertEqual({enemy_kind(15, i) for i in range(1, 6)},
                         {"stalker", "brute", "ranger", "phantom", "ravager"})
