import math
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import last_echo_game as lg
from last_echo import late_attacks, steel_tactics
from last_echo.assets_config import ACTORS
from last_echo.camera import Camera
from last_echo.collision import slide_move
from last_echo.constants import RANGER_LEAD_MAX, RANGER_LEAD_SECONDS
from last_echo.echo_mind import Blackboard
from last_echo.grid_flags import OBSTACLE_FLAGS, CellFlags
from last_echo.iso_projection import render_world_to_screen
from last_echo.mapgen import MapGrid, ROOM
from last_echo.npc_states import ATTACK_PROFILES, ranger_hit, ranger_lane_points


def open_game(wave=20, grid_size=24):
    game = lg.Game(42, wave)
    game.grid = MapGrid(grid_size, grid_size, ROOM)
    game.mind = Blackboard(game.grid, wave, game.seed)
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


def late_ranger_game():
    game = open_game()
    player = game.player
    player.x, player.y = 10.0, 10.0
    player.health = 1000
    player.vel = [0.0, 0.0]
    player.visual_motion = (0.0, 0.0)
    player.clock = 1.0
    enemy = lg.Enemy(13.0, 10.0, 20)
    enemy.kind = enemy.skin = "ranger"
    enemy.radius = ACTORS["ranger"][2]
    enemy.speed = enemy.base_speed = 0.0
    enemy.elite = False
    game.enemies = [enemy]
    return game, player, enemy


class LateRangerFixesTests(unittest.TestCase):
    def test_stopped_player_ignores_stale_velocity(self):
        enemy = SimpleNamespace(kind="ranger", x=5.0, y=5.0)
        stopped = SimpleNamespace(x=5.0, y=8.0, vel=[0.0, 4.0],
                                  visual_motion=(0.0, 0.0), clock=1.0)
        dirs = late_attacks.lead_directions(enemy, stopped, 1 / 60)
        self.assertEqual(len(dirs), 3)
        self.assertAlmostEqual(dirs[1][0], 0.0, places=6)
        self.assertAlmostEqual(dirs[1][1], 1.0, places=6)

    def test_frame_motion_drives_lead_when_velocity_is_stale(self):
        dt = 1 / 60
        enemy = SimpleNamespace(kind="ranger", x=5.0, y=5.0)
        moving = SimpleNamespace(x=5.0, y=8.0, vel=[0.0, 0.0],
                                 visual_motion=(4.0 * dt, 0.0), clock=1.0)
        dirs = late_attacks.lead_directions(enemy, moving, dt)
        lead = min(RANGER_LEAD_MAX, 4.0 * RANGER_LEAD_SECONDS)
        self.assertAlmostEqual(math.atan2(dirs[1][1], dirs[1][0]),
                               math.atan2(3.0, lead), places=6)

    def test_stopped_player_is_hit_by_late_volley(self):
        game, player, enemy = late_ranger_game()
        player.vel = [0.0, 4.0]
        player.visual_motion = (0.0, 0.0)
        hp = player.health
        with patch.object(lg, "steel", object()):
            for _ in range(180):
                game.update_enemies(1 / 60)
                if player.health < hp:
                    break
        self.assertLess(player.health, hp)
        self.assertEqual(len(enemy.late_shot_dirs), 3)

    def test_locked_lane_hits_player_who_stops_on_it(self):
        game, player, enemy = late_ranger_game()
        dt = 1 / 60
        player.vel = [0.0, 3.0]
        player.visual_motion = (0.0, 3.0 * dt)
        with patch.object(lg, "steel", object()):
            game.update_enemies(dt)
        self.assertEqual(enemy.attack_phase, "windup")
        self.assertEqual(enemy.attack_start, (13.0, 10.0))
        self.assertEqual(enemy.attack_facing, enemy.late_shot_dirs[1])
        target = (10.0, 10.0 + min(RANGER_LEAD_MAX, 3.0 * RANGER_LEAD_SECONDS))
        expected_facing = (target[0] - 13.0, target[1] - 10.0)
        length = math.hypot(*expected_facing)
        self.assertAlmostEqual(enemy.attack_facing[0], expected_facing[0] / length, places=6)
        self.assertAlmostEqual(enemy.attack_facing[1], expected_facing[1] / length, places=6)
        self.assertEqual(enemy.attack_end,
                         late_attacks.shot_end(enemy, enemy.attack_facing, enemy.attack_start))
        player.x, player.y = target
        player.vel = [0.0, 0.0]
        player.visual_motion = (0.0, 0.0)
        hp = player.health
        with patch.object(lg, "steel", object()):
            for _ in range(180):
                game.update_enemies(dt)
                if player.health < hp:
                    break
        self.assertLess(player.health, hp)

    def test_late_warning_lanes_match_each_shot_segment(self):
        game, player, enemy = late_ranger_game()
        player.vel = [0.0, 0.0]
        late_attacks.start_windup(enemy, player)
        camera = Camera()
        camera.center_on(enemy.x, enemy.y)
        segments = late_attacks.shot_segments(enemy)
        self.assertEqual(len(segments), 3)
        reach = ATTACK_PROFILES["ranger"][3]
        for facing, segment in zip(enemy.late_shot_dirs, segments):
            start, end = segment
            self.assertEqual(start, enemy.attack_start)
            self.assertAlmostEqual(end[0], start[0] + facing[0] * reach, places=6)
            self.assertAlmostEqual(end[1], start[1] + facing[1] * reach, places=6)
            expected = []
            for wx, wy in ranger_lane_points(start, end):
                sx, sy = render_world_to_screen(wx, wy, camera)
                expected.append((sx, sy + round(camera.zoomed_half_height)))
            self.assertEqual(lg.enemy_warning_points(enemy, camera, facing), expected)
            normal = (-facing[1], facing[0])
            center = (start[0] + facing[0] * 2.0, start[1] + facing[1] * 2.0)
            inside = SimpleNamespace(x=center[0] + normal[0] * 0.24,
                                     y=center[1] + normal[1] * 0.24)
            outside = SimpleNamespace(x=center[0] + normal[0] * 0.30,
                                      y=center[1] + normal[1] * 0.30)
            self.assertTrue(ranger_hit(inside, start, end))
            self.assertFalse(ranger_hit(outside, start, end))


class SteelRoutingFixesTests(unittest.TestCase):
    def test_route_goal_keeps_an_unobstructed_goal(self):
        grid = MapGrid(20, 20, ROOM)
        enemy = SimpleNamespace(x=8.0, y=10.0)
        goal = (10.0, 12.0)
        self.assertEqual(steel_tactics.route_goal(grid, enemy, goal), goal)

    def test_route_goal_walks_around_u_wall(self):
        grid = u_wall_grid()
        goal = (9, 17)
        enemy = SimpleNamespace(x=9.0, y=11.0)
        first = steel_tactics.route_goal(grid, enemy, goal)
        self.assertNotEqual(first, goal)
        self.assertTrue(grid.is_traversable(round(first[0]), round(first[1])))
        path = [(9, 11)]
        current = first
        for _ in range(80):
            self.assertTrue(grid.is_traversable(round(current[0]), round(current[1])))
            cell = (round(current[0]), round(current[1]))
            path.append(cell)
            if cell == goal:
                break
            enemy.x, enemy.y = current
            current = steel_tactics.route_goal(grid, enemy, goal)
        else:
            self.fail("route_goal did not reach the goal")
        self.assertEqual(path[-1], goal)
        self.assertGreater(len(path), 10)

    def test_route_goal_body_clears_wall_corner_without_jitter(self):
        grid = MapGrid(20, 20, ROOM)
        wall = CellFlags(kind="wall", **OBSTACLE_FLAGS["wall"])
        grid.set_flag(10, 9, wall)
        grid.set_flag(9, 10, wall)
        enemy = SimpleNamespace(x=9.2, y=9.2, radius=0.26)
        goal = (11.0, 11.0)
        path = [(round(enemy.x), round(enemy.y))]
        reversals = 0
        previous = None
        for _ in range(600):
            waypoint = steel_tactics.route_goal(grid, enemy, goal)
            dx, dy = waypoint[0] - enemy.x, waypoint[1] - enemy.y
            distance = math.hypot(dx, dy)
            if distance < 0.01:
                break
            step = min(distance, 5 / 60)
            old = (enemy.x, enemy.y)
            enemy.x, enemy.y = slide_move(
                grid, enemy.x, enemy.y, dx / distance * step,
                dy / distance * step, enemy.radius)
            direction = (round((enemy.x - old[0]) * 1000),
                         round((enemy.y - old[1]) * 1000))
            if direction != (0, 0):
                if previous is not None and (
                        direction[0] * previous[0] + direction[1] * previous[1] < 0):
                    reversals += 1
                previous = direction
            cell = (round(enemy.x), round(enemy.y))
            if cell != path[-1]:
                path.append(cell)
        self.assertLess(math.dist((enemy.x, enemy.y), goal), 0.05)
        self.assertEqual(reversals, 0)
        self.assertNotIn((10, 9), path)
        self.assertNotIn((9, 10), path)

    def test_route_goal_keeps_approaching_an_unreachable_target(self):
        grid = MapGrid(20, 20, ROOM)
        wall = CellFlags(kind="wall", **OBSTACLE_FLAGS["wall"])
        for x, y in ((9, 10), (11, 10), (10, 9), (10, 11)):
            grid.set_flag(x, y, wall)
        enemy = SimpleNamespace(x=4.0, y=10.0, radius=0.26)
        goal = (10.0, 10.0)
        first = steel_tactics.route_goal(grid, enemy, goal)
        self.assertEqual(first, (5, 10))
        waypoints = []
        for _ in range(600):
            waypoint = steel_tactics.route_goal(grid, enemy, goal)
            self.assertIsNotNone(waypoint)
            self.assertTrue(grid.is_traversable(round(waypoint[0]), round(waypoint[1])))
            waypoints.append(waypoint)
            dx, dy = waypoint[0] - enemy.x, waypoint[1] - enemy.y
            distance = math.hypot(dx, dy)
            if distance < 0.01:
                continue
            step = min(distance, 5 / 60)
            enemy.x, enemy.y = slide_move(
                grid, enemy.x, enemy.y, dx / distance * step,
                dy / distance * step, enemy.radius)
        self.assertGreater(len(set(waypoints)), 3)
        self.assertLess(math.dist((enemy.x, enemy.y), goal), 2.0)
        self.assertNotIn((10, 10), {(round(x), round(y)) for x, y in waypoints})

    def test_coordinate_routes_surround_goal_behind_wall(self):
        grid = u_wall_grid()
        enemy = type("EnemyStub", (), {
            "kind": "stalker", "x": 9.0, "y": 11.0, "attack_phase": "ready"})()
        player = SimpleNamespace(x=9.4, y=17.4)
        goal = (9, 17)
        action, step = steel_tactics.coordinate(
            enemy, player, grid, set(), {enemy: goal},
            ATTACK_PROFILES["stalker"][3])
        self.assertEqual(action, "cutoff")
        self.assertNotEqual(step, goal)
        self.assertTrue(grid.is_traversable(*step))
        self.assertLessEqual(abs(step[0] - 9) + abs(step[1] - 11), 1)

    def test_steel_enemy_walks_around_u_wall_to_player(self):
        game = open_game(wave=10, grid_size=20)
        game.grid = u_wall_grid()
        game.mind = Blackboard(game.grid, game.wave, game.seed)
        player = game.player
        player.x, player.y = 9.4, 17.4
        player.health = 1000
        enemy = lg.Enemy(9.0, 11.0, 10)
        enemy.kind = enemy.skin = "stalker"
        enemy.radius = ACTORS["stalker"][2]
        enemy.speed = enemy.base_speed = 5.0
        enemy.attack_phase = "ready"
        enemy.phase_time = 0.0
        enemy.attack_count = 0
        game.enemies = [enemy]
        with patch.object(lg, "steel", object()):
            for _ in range(600):
                game.update_enemies(1 / 60)
                if math.dist((enemy.x, enemy.y), (player.x, player.y)) < 0.8:
                    break
        self.assertLess(math.dist((enemy.x, enemy.y), (player.x, player.y)), 0.8)
        self.assertNotIn((round(enemy.x), round(enemy.y)), game.grid.blocked)


if __name__ == "__main__":
    unittest.main()
