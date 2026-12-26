"""Seeded smoke run and offscreen frame times. python -m tools.smoke_waves [--json FILE]

Each wave runs the difficulty_sim bot (attention 1) through real updates and full drawing, with
the player kept alive so that every wave lasts equally long. p95 covers update,
draw and present on SDL's dummy display. It is not the FPS of a real window.
Set LAST_ECHO_ART=off for the legacy renderer.
"""
import argparse
import json
import math
import os
import random
import time

ART = os.environ.get("LAST_ECHO_ART", "steel")
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
from tools import difficulty_sim as sim     # Sets LAST_ECHO_ART to steel on import.
os.environ["LAST_ECHO_ART"] = ART
import last_echo_game as lg
from last_echo.collision import can_stand
from last_echo.mapgen import MapValidator

WAVES = 3, 8, 15, 16, 20, 30, 50


def smoke(seed, wave, level, frames, warmup=30):
    random.seed(seed)
    game = lg.Game(seed, wave, level=level)
    problems = [str(e) for e in MapValidator(game.grid, game.rooms, game.generator.spawn).validate()]
    render, cam = lg.RenderMap(game.generator, seed), lg.play_camera()
    p, memory, times, kills = game.player, sim.new_memory(seed, 1), [], len(game.enemies)
    for frame in range(frames+warmup):
        start = time.perf_counter_ns()
        if game.state == "playing":
            p.health = p.max_health
            game.update(1/60, *sim.decide(game, memory, frame))
        cam.center_on(p.x, p.y)
        lg.draw_playfield(game, render, cam, 1/60, None, False, True, False, frame/60)
        lg.present()
        if frame >= warmup:
            times.append((time.perf_counter_ns()-start)/1e6)
        if game.state == "gameover":
            problems.append("died")
        for actor in [p, *game.active_enemies]:
            if not (math.isfinite(actor.x) and can_stand(game.grid, actor.x, actor.y, actor.radius)):
                problems.append(f"{getattr(actor, 'kind', 'player')} inside an obstacle at frame {frame}")
    times.sort()
    return dict(seed=seed, wave=wave, level=level, enemies=kills, left=len(game.enemies),
                p50=round(times[len(times)//2], 2), p95=round(times[math.ceil(.95*len(times))-1], 2),
                worst=round(times[-1], 2), problems=sorted(set(problems))[:5], problem_count=len(problems))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--waves", type=int, nargs="+", default=WAVES)
    parser.add_argument("--seeds", type=int, nargs="+", default=(42, 7))
    parser.add_argument("--level", default="normal")
    parser.add_argument("--frames", type=int, default=600)
    parser.add_argument("--json")
    args = parser.parse_args()
    lg.init_display(0)
    rows = [smoke(s, w, args.level, args.frames) for w in args.waves for s in args.seeds]
    print(f"{'steel' if lg.steel else 'legacy'} {args.level}, {args.frames} frames after 30 warmup")
    for r in rows:
        print("wave {wave:>2} seed {seed:>3} enemies {enemies:>2}>{left:<2} p50 {p50:>5} p95 {p95:>5} "
              "worst {worst:>6} ms problems {problem_count} {problems}".format(**r))
    if args.json:
        with open(args.json, "w", encoding="utf8") as file:
            json.dump(rows, file, indent=1)
    raise SystemExit(any(r["problem_count"] for r in rows))


if __name__ == "__main__":
    main()
