import unittest
from types import SimpleNamespace
from last_echo.enemy_navigation import navigation_goal
from last_echo.mapgen import MapGrid, ROOM


class NavigationTests(unittest.TestCase):
    def test_spacing_and_flanking(self):
        grid = MapGrid(20, 20, ROOM)
        player = SimpleNamespace(x=10, y=10)
        enemy = SimpleNamespace(x=16, y=10, start_x=16, start_y=10, kind="ranger")
        self.assertEqual(navigation_goal(grid, enemy, player), (14, 10))
        enemy.kind = "stalker"
        self.assertEqual(navigation_goal(grid, enemy, player), (10, 10))
        enemy.kind = "phantom"
        goal = navigation_goal(grid, enemy, player)
        self.assertEqual(goal[0], 10)
        self.assertEqual(abs(goal[1] - 10), 3)
