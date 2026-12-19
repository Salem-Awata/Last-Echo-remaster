"""
LAST ECHO - Benchmark (map generation + a wave with many enemies)

Run these two commands on YOUR machine and compare:

    python benchmark.py                     # pure Python (no NumPy)
    pip install numpy
    python benchmark.py                     # with NumPy acceleration

What it measures:
1. Map generation + validation: average milliseconds per map (20 seeds).
2. A wave with many enemies: average milliseconds per game update frame
   with 40 enemies chasing the player (this is the expensive part of a
   wave: A* pathfinding + movement + combat checks).

Why: the project default is pure Python. NumPy stays only if it gives a
clear, measured benefit. Student note: NumPy is optional here - without
it the script still runs and reports the pure-Python numbers.
"""

import random
import statistics
import sys
import time

try:
    import pygame  # noqa: F401
except ImportError:
    # Headless machines without pygame: logic tests do not draw anything,
    # so a mock module is enough to import the game file.
    import unittest.mock
    sys.modules["pygame"] = unittest.mock.MagicMock()

from last_echo import mapgen
from last_echo.mapgen import GeneratorConfig, MapGenerator, MapValidator


def bench_generation(seed_count=20):
    times = []
    for seed in range(seed_count):
        generator = MapGenerator(GeneratorConfig())
        start = time.perf_counter()
        generator.generate(seed)
        MapValidator(generator.grid, generator.rooms, generator.spawn).validate()
        times.append(time.perf_counter() - start)
    return statistics.mean(times) * 1000, max(times) * 1000


def bench_enemy_wave(enemy_count=40, frames=120):
    import last_echo_game as lg

    game = lg.Game(42)
    grid = game.grid
    walkable = [(x, y) for y in range(grid.height) for x in range(grid.width)
                if grid.is_walkable(x, y)]
    rng = random.Random(7)
    game.enemies = []
    for _ in range(enemy_count):
        x, y = rng.choice(walkable)
        game.enemies.append(lg.Enemy(x, y, 5))

    start = time.perf_counter()
    for _ in range(frames):
        game.update(1 / 60, (0.0, 0.0), False, (game.player.x, game.player.y))
    elapsed = time.perf_counter() - start
    return elapsed / frames * 1000


def main():
    print(f"NumPy active: {mapgen.np is not None}")
    avg_ms, max_ms = bench_generation()
    print(f"Map generation + validation (20 seeds): "
          f"avg {avg_ms:.1f} ms/map, slowest {max_ms:.1f} ms")
    frame_ms = bench_enemy_wave()
    print(f"Wave with 40 enemies: avg {frame_ms:.2f} ms per update frame "
          f"(~{1000 / frame_ms:.0f} logic updates/s)")
    print("Note: render FPS needs a display and is measured separately.")


if __name__ == "__main__":
    main()
