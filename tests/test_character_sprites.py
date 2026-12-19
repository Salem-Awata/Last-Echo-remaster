import unittest
from types import SimpleNamespace
from last_echo.character_sprites import SHEETS, load_sheet, sprite_image
from last_echo.npc_states import npc_goal, DETECTION_DISTANCE, MEMORY_SECONDS
from last_echo.mapgen import MapGrid, ROOM


class CharacterTests(unittest.TestCase):
    def test_sheets_and_cache(self):
        for kind, poses in SHEETS.items():
            for state, entry in poses.items():
                with self.subTest(kind=kind, state=state):
                    self.assertTrue(load_sheet(*entry))
                    first = sprite_image(kind, state, 0, False, 64)
                    self.assertIsNotNone(first)
                    self.assertIs(first, sprite_image(kind, state, 0, False, 64))
                    self.assertEqual(first.get_height(), 64)

    def test_navigation_states(self):
        grid = MapGrid(50, 50, ROOM)
        enemy = SimpleNamespace(x=10, y=10, start_x=10, start_y=10, kind="stalker")
        player = SimpleNamespace(x=40, y=40)
        self.assertIsNotNone(npc_goal(grid, enemy, player, 0.1))
        self.assertEqual(enemy.nav_state, "patrol")
        player.x, player.y = 12, 10
        self.assertEqual(npc_goal(grid, enemy, player, 0.1), (12, 10))
        self.assertEqual(enemy.nav_state, "follow")
        player.x, player.y = 40, 40
        self.assertEqual(npc_goal(grid, enemy, player, 0.1), (12, 10))
        self.assertEqual(enemy.nav_state, "search")
        npc_goal(grid, enemy, player, MEMORY_SECONDS + 1)
        self.assertEqual(enemy.nav_state, "patrol")


if __name__ == "__main__":
    unittest.main()
