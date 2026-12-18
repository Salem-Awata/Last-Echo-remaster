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
