"""Headless movement and map QA. Run with python -m tools.qa_runner.

The game is endless, so every check stops at an explicit wave (--target).
Set LAST_ECHO_ART=steel to check the Steel rules instead of the legacy ones.
"""
import argparse
import logging
import math
import os
import random
import time

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

from last_echo.collision import can_stand
import last_echo_game as lg
from last_echo.constants import FINAL_WAVE, steel_miniboss_wave
from last_echo_game import Game, make_generator_config, next_wave_seed
from last_echo.mapgen import MapGenerator, MapValidator, rooms_for_wave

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


def check_progression(seed, frames, target=20, level="normal"):
    """Exercise real map adoption and shops with a forced clear for each wave.

    Returns after the shop of the target wave. Reaching it is the only success.
    """
    assert FINAL_WAVE is None, "The endless check expects no final wave"
    game = Game(seed, level=level)
    for wave in range(1, target + 1):
        assert game.wave == wave
        assert len(game.rooms) == rooms_for_wave(wave)
        assert any(e.kind == "architect" for e in game.enemies) == (wave % 5 == 0)
        if lg.steel:
            assert any(e.miniboss for e in game.enemies) == steel_miniboss_wave(wave)
        # Forced clears test transitions, so the bot must not die in between.
        game.player.health = game.player.max_health = 10**6
        for _ in range(frames):
            game.update(1 / 60, (0.25, -0.25), False,
                        (game.player.x + 1, game.player.y))
            assert game.state == "playing"
            assert can_stand(game.grid, game.player.x, game.player.y, game.player.radius)
        # The test clears the wave directly. It does not simulate combat.
        game.enemies.clear()
        game.boss_fall = 0
        game.check_wave(1 / 60)
        assert game.state == "playing" and game.wave_break > 0
        game.check_wave(4)
        assert game.state == "shop" and game.wave == wave
        assert bool(game.boss_reward) == bool(lg.steel and wave % 5 == 0)
        if wave == target:
            return game
        if game.boss_reward:
            assert game.take_boss_reward(len(game.boss_reward) - 1)
            assert not game.take_boss_reward(0)
        next_wave = wave + 1
        game.next_wave_generator = MapGenerator(make_generator_config(next_wave)).generate(
            next_wave_seed(seed, next_wave))
        game.leave_shop()
        game.check_wave(0.1)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seeds", type=int, default=25)
    parser.add_argument("--frames", type=int, default=12)
    parser.add_argument("--progression", action="store_true")
    parser.add_argument("--first-seed", type=int, default=0)
    parser.add_argument("--target", type=int, default=20,
                        help="last wave to check; the game itself never ends")
    args = parser.parse_args()
    if args.target < 1:
        parser.error("--target must be at least 1")
    if os.environ.get("LAST_ECHO_ART") == "steel":
        lg.init_display(0)
    mode = "steel" if lg.steel else "legacy"
    seeds = range(args.first_seed, args.first_seed + args.seeds)
    if args.progression:
        for seed in seeds:
            try:
                check_progression(seed, args.frames, args.target)
            except Exception:
                logging.exception("Progression seed=%s", seed)
                raise
        print(f"Progression passed for {args.seeds} seeds, waves 1-{args.target}, {mode}.")
        print("Wave clears were forced for transition testing.")
        return
    times = []
    failures = 0
    cases = 0
    for seed in seeds:
        for wave in range(1, args.target + 1):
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
    print(f"Cases {cases}, failures {failures}, waves 1-{args.target}, {mode}")
    if times:
        print(f"Logic update mean {sum(times)/len(times):.2f} ms, "
              f"worst {max(times):.2f} ms")
    print("Movement and shop checks only. No rendered FPS or full playthrough.")
    raise SystemExit(1 if failures else 0)


if __name__ == "__main__":
    main()
