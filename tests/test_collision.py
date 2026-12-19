import unittest
from last_echo.collision import can_stand, slide_move
from last_echo.grid_flags import CellFlags, OBSTACLE_FLAGS
from last_echo_game import Game
from last_echo.mapgen import MapGrid, ROOM


class CollisionTests(unittest.TestCase):
    def test_slide_and_prop_size(self):
        grid = MapGrid(5, 5, ROOM)
        grid.set_flag(2, 2, CellFlags("pillar", **OBSTACLE_FLAGS["pillar"]))
        self.assertFalse(can_stand(grid, 2, 2, 0.18))
        self.assertTrue(can_stand(grid, 2.49, 2, 0.18))
        grid.set_flag(2, 2, CellFlags("wall", **OBSTACLE_FLAGS["wall"]))
        x, y = slide_move(grid, 1.3, 2, 0.2, 0.2, 0.18)
        self.assertEqual(x, 1.3)
        self.assertAlmostEqual(y, 2.2)
        grid.set_flag(2, 2, None)
        self.assertTrue(can_stand(grid, 2, 2, 0.18))

    def test_generated_spawn_and_obstacles(self):
        for seed in range(20):
            game = Game(seed, wave=5)
            self.assertTrue(can_stand(game.grid, game.player.x, game.player.y,
                                      game.player.radius))
            for enemy in game.enemies:
                self.assertTrue(can_stand(game.grid, enemy.x, enemy.y, enemy.radius))
            for y in range(game.grid.height):
                for x in range(game.grid.width):
                    flag = game.grid.flag_at(x, y)
                    if flag and flag.blocks_move:
                        self.assertFalse(can_stand(game.grid, x, y, 0.18))


if __name__ == "__main__":
    unittest.main()
