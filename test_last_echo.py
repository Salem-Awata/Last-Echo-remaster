"""
LAST ECHO - Test suite (standard library unittest, no extra dependencies).

Run:  python -m unittest test_last_echo -v

Categories:
- MapGenerationTests : unit tests for the generator (determinism,
  connectivity, wave formula). Fast: only a few seeds.
- CombatTests        : integration tests for gameplay logic (shooting,
  enemy attacks, waves, game over, A* pathfinding).
- StabilityTest      : short randomized simulation checking invariants
  (no projectile or enemy inside a wall).
- ProjectionTests    : regression tests for the isometric projection and
  camera (added in Phase 1A).

Headless note: if pygame is not installed (CI/server), a mock module is
injected so the game LOGIC can be imported. No drawing happens in tests.
"""

import random
import sys
import unittest

try:
    import pygame  # noqa: F401
except ImportError:
    import unittest.mock
    sys.modules["pygame"] = unittest.mock.MagicMock()

import last_echo_game as lg
from camera import Camera, DEFAULT_ZOOM
from iso_projection import (
    SCREEN_HEIGHT, SCREEN_WIDTH, screen_to_map, world_to_screen,
)
from mapgen import (
    GeneratorConfig, MapGenerator, MapValidator, astar_path, bfs_path,
    rooms_for_wave,
)


class MapGenerationTests(unittest.TestCase):
    def test_same_seed_same_layout(self):
        first = MapGenerator(GeneratorConfig())
        first.generate(42)
        second = MapGenerator(GeneratorConfig())
        second.generate(42)
        self.assertEqual(first.grid.cells, second.grid.cells)

    def test_maps_are_connected_and_valid(self):
        for seed in range(5):
            generator = MapGenerator(GeneratorConfig())
            generator.generate(seed)
            errors = MapValidator(
                generator.grid, generator.rooms, generator.spawn).validate()
            self.assertEqual(errors, [], f"seed {seed}: {errors}")

    def test_wave_room_formula(self):
        expected = {1: 1, 2: 2, 5: 3, 10: 5, 15: 7, 20: 10, 25: 12, 40: 15}
        for wave, want in expected.items():
            self.assertEqual(rooms_for_wave(wave), want)

    def test_wave_generates_expected_rooms(self):
        generator = MapGenerator(GeneratorConfig(room_count=rooms_for_wave(10)))
        generator.generate(3)
        self.assertEqual(len(generator.rooms), 5)


class CombatTests(unittest.TestCase):
    def test_shooting_damages_enemy(self):
        game = lg.Game(42)
        px, py = round(game.player.x), round(game.player.y)
        target = None
        for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            cells = [(px + dx * i, py + dy * i) for i in range(1, 4)]
            if all(game.grid.is_walkable(*c) for c in cells):
                target = cells[-1]
                break
        self.assertIsNotNone(target, "no firing line in start room")
        game.enemies = [lg.Enemy(target[0], target[1], 1)]
        enemy = game.enemies[0]
        for _ in range(120):
            game.update(1 / 60, (0, 0), True, target)
        self.assertTrue(enemy.health < enemy.max_health
                        or enemy not in game.enemies)

    def test_enemy_attacks_player(self):
        game = lg.Game(42)
        px, py = round(game.player.x), round(game.player.y)
        for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            if game.grid.is_walkable(px + dx, py + dy):
                game.enemies = [lg.Enemy(px + dx, py + dy, 1)]
                break
        for _ in range(180):
            game.update(1 / 60, (0, 0), False, (px, py))
        self.assertLess(game.player.health, 100)

    def test_wave_progression(self):
        game = lg.Game(42)
        game.enemies = []
        for _ in range(240):
            game.update(1 / 60, (0, 0), False, (0, 0))
        self.assertEqual(game.wave, 2)
        self.assertTrue(game.enemies)

    def test_player_death_game_over(self):
        game = lg.Game(42)
        game.player.health = 5
        px, py = round(game.player.x), round(game.player.y)
        for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            if game.grid.is_walkable(px + dx, py + dy):
                game.enemies = [lg.Enemy(px + dx, py + dy, 1)]
                break
        for _ in range(180):
            game.update(1 / 60, (0, 0), False, (px, py))
        self.assertEqual(game.state, "gameover")

    def test_astar_matches_bfs_shortest_path(self):
        generator = MapGenerator(GeneratorConfig(room_count=8))
        generator.generate(7)
        start = generator.spawn
        boss = next(r for r in generator.rooms if r.room_type == "boss")
        astar = astar_path(generator.grid, start, boss.center)
        bfs = bfs_path(generator.grid, start, boss.center)
        self.assertIsNotNone(astar)
        self.assertEqual(len(astar), len(bfs))


class ProjectionTests(unittest.TestCase):
    """Regression tests for Phase 1A: projection must stay identical."""

    def test_world_to_screen_known_values(self):
        cam = Camera(0, 0, zoom=1.0)
        # World (0,0) with camera at origin -> center of the screen.
        self.assertEqual(world_to_screen(0, 0, cam),
                         (SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2))
        # One tile east: +24 px x, +12 px y at zoom 1 (2:1 diamond).
        self.assertEqual(world_to_screen(1, 0, cam),
                         (SCREEN_WIDTH / 2 + 24, SCREEN_HEIGHT / 2 + 12))

    def test_screen_to_map_roundtrip(self):
        # world -> screen -> world must give the original position back,
        # at every zoom level and camera position (mouse aiming depends on it).
        for zoom in [0.5, 1.0, 2.6, 4.0]:
            cam = Camera(123.0, -45.0, zoom=zoom)
            for column, row in [(0, 0), (3, 7), (10.5, 2.25)]:
                sx, sy = world_to_screen(column, row, cam)
                c2, r2 = screen_to_map(sx, sy, cam)
                self.assertAlmostEqual(column, c2, places=6)
                self.assertAlmostEqual(row, r2, places=6)

    def test_camera_zoom_clamped(self):
        cam = Camera()
        cam.set_zoom(100)
        self.assertEqual(cam.zoom, 5.0)
        cam.set_zoom(0.001)
        self.assertEqual(cam.zoom, 0.15)

    def test_camera_follow_snaps_with_large_dt(self):
        cam = Camera(0, 0)
        cam.follow(10, 10, 1.0)  # dt=1s -> factor 1 -> exact target
        self.assertAlmostEqual(cam.x, 0.0)  # (10-10) * half_width = 0
        self.assertGreater(cam.y, 0.0)

    def test_overview_zooms_out_and_restores(self):
        cam = Camera()
        cam.enter_overview(96, 72)
        self.assertLess(cam.zoom, DEFAULT_ZOOM)
        cam.exit_overview(3, 4)
        self.assertEqual(cam.zoom, DEFAULT_ZOOM)


class StabilityTest(unittest.TestCase):
    def test_no_entity_inside_walls(self):
        rng = random.Random(7)
        game = lg.Game(1)
        for _ in range(600):
            if game.state == "gameover":
                break
            move = (rng.choice([-1.0, 0.0, 1.0]), rng.choice([-1.0, 0.0, 1.0]))
            aim = (game.player.x + rng.uniform(-5, 5),
                   game.player.y + rng.uniform(-5, 5))
            game.update(1 / 60, move, rng.random() < 0.7, aim)
            for proj in game.projectiles:
                self.assertTrue(game.grid.is_walkable(round(proj.x), round(proj.y)))
            for enemy in game.enemies:
                self.assertTrue(
                    game.grid.is_walkable(round(enemy.x), round(enemy.y)))


if __name__ == "__main__":
    unittest.main()
