"""Headless movement and map QA. Run with python -m tools.qa_runner."""
import argparse
import logging
import math
import os
import random
import time

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

from collision import can_stand
from last_echo_game import Game, make_generator_config
from mapgen import MapGenerator, MapValidator, rooms_for_wave

logging.basicConfig(filename="qa_log.txt", level=logging.WARNING,
                    format="%(asctime)s %(levelname)s %(message)s")


def direction(dx, dy):
    # Normalize in screen space, then return a grid direction.
    sx, sy = dx - dy, (dx + dy) * 0.5
    length = math.hypot(sx, sy)
    if not length:
        return 0, 0
    sx, sy = sx / length, sy / length
    return (sx + 2 * sy) / 2, (2 * sy - sx) / 2


def run_case(generator, seed, wave, mode, frames):
    game = Game(seed, wave, generator=generator)
    rng = random.Random(seed + wave)
    if not can_stand(game.grid, game.player.x, game.player.y, game.player.radius):
        raise AssertionError("player spawn overlaps an obstacle")
    for enemy in game.enemies:
        if not can_stand(game.grid, enemy.x, enemy.y, enemy.radius):
            raise AssertionError("enemy spawn overlaps an obstacle")
    timings = []
    for frame in range(frames):
        move = (0, 0)
        if mode == "normal" and game.enemies:
            enemy = min(game.enemies, key=lambda e: math.hypot(
                e.x - game.player.x, e.y - game.player.y))
            move = direction(enemy.x - game.player.x, enemy.y - game.player.y)
        elif mode == "chaos":
            move = direction(rng.choice((-1, 0, 1)), rng.choice((-1, 0, 1)))
        start = time.perf_counter()
        game.update(1 / 60, move, False, (game.player.x + 1, game.player.y),
                    dash=mode == "chaos" and frame % 17 == 0)
        timings.append((time.perf_counter() - start) * 1000)
        for actor in [game.player] + game.enemies:
            if not can_stand(game.grid, actor.x, actor.y, actor.radius):
                raise AssertionError(f"actor overlaps obstacle at frame {frame}")
    # Exercise the shop transition independently of enemy defeat.
    game.enemies.clear()
    game.check_wave(1 / 60)
    game.check_wave(4)
    if game.state != "shop":
        raise AssertionError("shop did not open")
    game.leave_shop()
    return timings


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seeds", type=int, default=25)
    parser.add_argument("--frames", type=int, default=12)
    args = parser.parse_args()
    times = []
    failures = 0
    cases = 0
    for seed in range(args.seeds):
        for wave in range(1, 16):
            try:
                gen = MapGenerator(make_generator_config(wave)).generate(seed)
                assert len(gen.rooms) == rooms_for_wave(wave)
                assert not MapValidator(gen.grid, gen.rooms, gen.spawn).validate()
                for mode in ("normal", "idle", "chaos"):
                    cases += 1
                    times.extend(run_case(gen, seed, wave, mode, args.frames))
            except Exception:
                failures += 1
                logging.exception("seed=%s wave=%s", seed, wave)
    print(f"Cases {cases}, failures {failures}")
    if times:
        print(f"Logic update mean {sum(times)/len(times):.2f} ms, "
              f"worst {max(times):.2f} ms")
    print("Movement and shop checks only. No rendered FPS or full playthrough.")
    raise SystemExit(1 if failures else 0)


if __name__ == "__main__":
    main()
