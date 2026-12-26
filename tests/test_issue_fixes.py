import math
import unittest
from types import SimpleNamespace

import last_echo_game as lg
from last_echo.assets_config import ACTORS
from last_echo.camera import Camera
from last_echo.echo_mind import Blackboard
from last_echo.enemy_navigation import navigation_goal, next_step
from last_echo.grid_flags import OBSTACLE_FLAGS, CellFlags
from last_echo.iso_projection import render_world_to_screen
from last_echo.mapgen import MapGrid, ROOM
from last_echo.npc_states import ranger_hit, ranger_lane_points


def open_game(grid_size=24):
    game = lg.Game(42, 1)
    game.grid = MapGrid(grid_size, grid_size, ROOM)
    game.mind = Blackboard(game.grid, 1, game.seed)
    game.towers = {}
    game.traps = []
    game.enemies = []
    return game


def u_wall_grid():
    grid = MapGrid(20, 20, ROOM)
    wall = CellFlags(kind="wall", **OBSTACLE_FLAGS["wall"])
    for x, y in ([(7, y) for y in range(8, 14)] +
                 [(11, y) for y in range(8, 14)] +
                 [(x, 13) for x in range(7, 12)]):
        grid.set_flag(x, y, wall)
    return grid


class RangerWarningTests(unittest.TestCase):
    def ranger_setup(self):
        game = open_game()
        player = game.player
        player.x, player.y = 10.0, 10.0
        player.health = 1000
        player.vel = [0.0, 0.0]
        player.visual_motion = (0.0, 0.0)
        enemy = lg.Enemy(13.0, 10.0, 1)
        enemy.kind = enemy.skin = "ranger"
        enemy.radius = ACTORS["ranger"][2]
        enemy.speed = enemy.base_speed = 0.0
        game.enemies = [enemy]
        return game, player, enemy

    def test_stationary_player_is_hit(self):
        game, player, enemy = self.ranger_setup()
        hp = player.health
        for _ in range(120):
            game.update_enemies(1 / 60)
            if player.health < hp:
                break
        self.assertLess(player.health, hp)
        self.assertTrue(hasattr(enemy, "attack_start"))
        self.assertTrue(hasattr(enemy, "attack_end"))

    def test_locked_lead_lane_hits_player_who_stops_on_it(self):
        game, player, enemy = self.ranger_setup()
        player.vel = [0.0, 3.0]
        player.visual_motion = (0.0, 0.05)
        game.update_enemies(1 / 60)
        self.assertEqual(enemy.attack_phase, "windup")
        self.assertAlmostEqual(enemy.attack_end[1], 10.0 + 3.0 * 0.35, places=3)
        player.y = enemy.attack_end[1]
        player.vel = [0.0, 0.0]
        player.visual_motion = (0.0, 0.0)
        hp = player.health
        for _ in range(120):
            game.update_enemies(1 / 60)
            if player.health < hp:
                break
        self.assertLess(player.health, hp)

    def test_warning_lane_matches_damage_segment(self):
        enemy = SimpleNamespace(kind="ranger", x=13.0, y=10.0,
                                attack_start=(3.0, 4.0),
                                attack_end=(7.0, 6.0),
                                attack_facing=(1.0, 0.0),
                                pattern=1)
        cam = Camera()
        cam.center_on(5, 5)
        expected = []
        for wx, wy in ranger_lane_points(enemy.attack_start, enemy.attack_end):
            sx, sy = render_world_to_screen(wx, wy, cam)
            expected.append((sx, sy + round(cam.zoomed_half_height)))
        self.assertEqual(lg.enemy_warning_points(enemy, cam), expected)
        self.assertTrue(ranger_hit(SimpleNamespace(x=5.0, y=5.24),
                                   enemy.attack_start, enemy.attack_end))
        self.assertFalse(ranger_hit(SimpleNamespace(x=5.0, y=5.30),
                                    enemy.attack_start, enemy.attack_end))

    def test_moving_outside_locked_lane_still_evades(self):
        game, player, enemy = self.ranger_setup()
        game.update_enemies(1 / 60)
        player.y = 10.35
        hp = player.health
        for _ in range(120):
            game.update_enemies(1 / 60)
        self.assertEqual(player.health, hp)


class WallPathfindingTests(unittest.TestCase):
    def test_next_step_walks_around_u_wall(self):
        grid = u_wall_grid()
        start, goal = (9, 11), (9, 17)
        path = [start]
        current = start
        while current != goal and len(path) < 100:
            current = next_step(current, goal, grid.is_traversable)
            self.assertIsNotNone(current)
            self.assertTrue(grid.is_traversable(*current))
            path.append(current)
        self.assertEqual(current, goal)
        self.assertGreater(len(path) - 1, 6)

    def test_unreachable_surround_goal_targets_player(self):
        grid = MapGrid(20, 20, ROOM)
        wall = CellFlags(kind="wall", **OBSTACLE_FLAGS["wall"])
        for x, y in ((11, 9), (12, 9), (13, 9), (11, 10), (13, 10),
                     (11, 11), (12, 11), (13, 11)):
            grid.set_flag(x, y, wall)
        player = SimpleNamespace(x=8.0, y=10.0)
        enemy = SimpleNamespace(x=16.0, y=10.0, start_x=16.0, start_y=10.0,
                                kind="ranger")
        self.assertTrue(grid.is_traversable(12, 10))
        self.assertEqual(navigation_goal(grid, enemy, player), (8, 10))

    def test_enemy_walks_around_u_wall_to_player(self):
        game = open_game(20)
        game.grid = u_wall_grid()
        player = game.player
        player.x, player.y = 9.4, 17.4
        enemy = lg.Enemy(9.0, 11.0, 1)
        enemy.kind = enemy.skin = "stalker"
        enemy.radius = ACTORS["stalker"][2]
        enemy.speed = enemy.base_speed = 5.0
        game.enemies = [enemy]
        for _ in range(600):
            game.update_enemies(1 / 60)
            if math.dist((enemy.x, enemy.y), (player.x, player.y)) < 0.8:
                break
        self.assertLess(math.dist((enemy.x, enemy.y), (player.x, player.y)), 0.8)
        self.assertNotIn((round(enemy.x), round(enemy.y)), game.grid.blocked)


if __name__ == "__main__":
    unittest.main()
