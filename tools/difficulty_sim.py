"""Seeded comparison of the Steel levels. Run with python -m tools.difficulty_sim.

A scripted bot, not a human playtest. It reacts after a fixed delay and never
tires. --attention is the share of enemy windups it notices, drawn from the run
seed. At 1 it backs away from every ranged shot, so some corridor fights never end
and count as "timeout". Read the numbers as differences between
levels under this one bot, never as win rates of real players.

Policy, identical for every level:
- walk to the nearest deployed enemy by A*, hold attack within reach and keep
  0.75 cells of distance;
- 0.15 s after a noticed windup that covers the bot, dash sideways if the dash is
  ready, otherwise walk away; step off traps that are about to fire;
- collect coins once the wave is clear;
- after a boss: Echo Core when allowed, otherwise the upgrade, otherwise coins;
- in the shop: Repair while below 70 health and affordable, then the first card
  it can afford. No reroll, no Overclock.
"""
import argparse
from concurrent.futures import ProcessPoolExecutor
import json
import math
import os
import random
import statistics

os.environ["LAST_ECHO_ART"] = "steel"
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

import last_echo_game as lg
from last_echo.difficulty import DIFFICULTIES
from last_echo.mapgen import MapGenerator, MapValidator
from last_echo.npc_states import ATTACK_PROFILES
from tools.qa_runner import direction

DT = 1/60
REACTION = .15
WAVE_SECONDS = 180      # A stuck wave ends the run as "timeout", never as a clear.


def threatened(p, e):
    if getattr(e, "attack_phase", "ready") != "windup" or e.phase_time < REACTION:
        return False
    if getattr(e, "miniboss_special", None):
        return math.dist((p.x, p.y), e.special_center) < 3 or math.dist((p.x, p.y), (e.x, e.y)) < 3
    reach = ATTACK_PROFILES.get(e.kind, ATTACK_PROFILES["stalker"])[3]
    return e.kind != "courier" and math.dist((p.x, p.y), (e.x, e.y)) < reach+.35


def new_memory(seed, attention):
    return dict(seen={}, rng=random.Random(seed), attention=attention)


def notices(memory, e):
    """One draw per windup: the bot either reads this attack or misses it."""
    seen = memory["seen"]
    if e.phase_time < REACTION+DT or id(e) not in seen:
        seen[id(e)] = memory["rng"].random() < memory["attention"]
    return seen[id(e)]


def path_step(game, target):
    p = game.player
    path = lg.astar_path(game.grid, (round(p.x), round(p.y)),
                         (round(target[0]), round(target[1]))) or []
    x, y = path[1] if len(path) > 1 else target
    return direction(x-p.x, y-p.y)


def decide(game, memory, frame):
    p = game.player
    active = game.active_enemies
    here = p.x, p.y
    danger = [e for e in active if threatened(p, e) and notices(memory, e)]
    aim = p.x+1, p.y
    near = min(active, key=lambda e: math.dist(here, (e.x, e.y)), default=None)
    if near:
        aim = near.x, near.y
    attack = bool(near) and math.dist(here, aim) < p.reach+near.radius
    trap = .5 < game.trap_time() % 1 < .97 and any(math.dist(here, c) < .75 for c in game.traps)
    if danger:
        e = min(danger, key=lambda e: math.dist(here, (e.x, e.y)))
        dx, dy = p.x-e.x, p.y-e.y
        length = math.hypot(dx, dy) or 1
        ax, ay = dx/length, dy/length
        options = [(-ay, ax), (ay, -ax), (ax, ay)]
        best = max(options, key=lambda o: (game.walkable_at(p.x+o[0]*.9, p.y+o[1]*.9),
                                           min((math.dist((p.x+o[0], p.y+o[1]), (n.x, n.y))
                                                for n in active), default=9)))
        return direction(*best), attack, aim, p.dash_cooldown <= 0
    if trap:
        c = min(game.traps, key=lambda c: math.dist(here, c))
        return direction(p.x-c[0] or .1, p.y-c[1]), attack, aim, False
    if near is None:
        drops = game.rewards.drops if not game.enemies else []
        if not drops:
            return (0, 0), False, aim, False
        target = min(drops, key=lambda c: math.dist(here, c))
    else:
        target = aim
        gap = math.dist(here, aim)
        if gap < .95 and lg.clear_view(game.grid, *here, *aim):
            return (direction(p.x-near.x, p.y-near.y) if gap < .75 else (0, 0)), attack, aim, False
    if frame >= memory.get("next", 0):
        memory["move"], memory["next"] = path_step(game, target), frame+6
    return memory["move"], attack, aim, False


def shop(game):
    if game.boss_reward:
        for wanted in ("core", "upgrade", "coins"):
            index = next((i for i, (k, _) in enumerate(game.boss_reward) if k == wanted), None)
            if index is not None and game.take_boss_reward(index):
                break
    while game.player.health < 70 and game.repair():
        pass
    any(game.buy_shop_option(i) for i in range(3))


def play(args):
    """One run. Returns the outcome and the last wave cleared."""
    level, seed, start, target, attention = args
    if lg.steel is None:
        lg.init_display(0)
    game = lg.Game(seed, start, level=level)
    p = game.player
    memory, frame, wave_start = new_memory(seed, attention), 0, 0
    cores = damage = 0
    outcome = "cleared"
    while True:
        if game.state == "gameover":
            outcome = "died"
            break
        if game.state == "shop":
            if game.wave >= target:
                break
            shop(game)
            wave = game.wave+1
            game.next_wave_generator = MapGenerator(lg.make_generator_config(wave)).generate(
                lg.next_wave_seed(seed, wave))
            game.leave_shop()
            wave_start = frame
        if (frame-wave_start)*DT > WAVE_SECONDS:
            outcome = "timeout"
            break
        before, revive = p.health, p.revive
        move, attack, aim, dash = decide(game, memory, frame)
        game.update(DT, move, attack, aim, dash)
        cores += p.revive < revive
        damage += max(0, before-p.health)
        frame += 1
    cleared = game.wave if outcome == "cleared" else game.wave-1
    return dict(level=level, seed=seed, attention=attention, start=start, outcome=outcome, wave=game.wave,
                cleared=cleared, cores_used=cores, damage_taken=damage,
                minutes=round(frame*DT/60, 2),
                cause=game.last_hit if outcome == "died" else None)


def check_maps(args):
    """Generate and validate the same maps the live game would use."""
    first, count = args
    bad = []
    for seed in range(first, first+count):
        for wave in (1+seed % 20,):
            try:
                gen = MapGenerator(lg.make_generator_config(wave)).generate(seed)
                errors = MapValidator(gen.grid, gen.rooms, gen.spawn).validate()
            except Exception as exc:
                errors = [repr(exc)]
            if errors:
                bad.append((seed, wave, [str(e) for e in errors][:3]))
    return bad


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--seeds", type=int, default=30)
    parser.add_argument("--first-seed", type=int, default=1)
    parser.add_argument("--start", type=int, default=1)
    parser.add_argument("--target", type=int, default=15)
    parser.add_argument("--attention", type=float, default=.5, help="share of windups noticed, 0-1")
    parser.add_argument("--maps", type=int, default=0, help="validate this many seeds instead")
    parser.add_argument("--json", help="write every run here")
    args = parser.parse_args()
    workers = os.cpu_count() or 1
    with ProcessPoolExecutor(workers) as pool:
        if args.maps:
            jobs = [(i, min(25, args.maps-i)) for i in range(0, args.maps, 25)]
            bad = [b for part in pool.map(check_maps, jobs) for b in part]
            print(f"Maps {args.maps}, seeds 0-{args.maps-1}, wave 1 + seed % 20, failures {len(bad)}")
            for row in bad:
                print(row)
            raise SystemExit(bool(bad))
        jobs = [(k, s, args.start, args.target, args.attention) for s in range(args.first_seed, args.first_seed+args.seeds)
                for k in DIFFICULTIES]
        rows = list(pool.map(play, jobs))
    if args.json:
        with open(args.json, "w", encoding="utf8") as file:
            json.dump(rows, file, indent=1)
    marks = [w for w in range(args.start+4-(args.start-1) % 5, args.target+1, 5)] or [args.target]
    print(f"seeds {args.first_seed}-{args.first_seed+args.seeds-1}, waves {args.start}-{args.target}, "
          f"fixed 60 Hz, scripted bot, attention {args.attention:g}")
    print("level     runs " + " ".join(f"clear{w:<3}" for w in marks) + " median  died timeout cores")
    for key in DIFFICULTIES:
        part = [r for r in rows if r["level"] == key]
        print(f"{key:<9} {len(part):>4} " + " ".join(f"{sum(r['cleared'] >= w for r in part):>8}" for w in marks)
              + f" {statistics.median(r['cleared'] for r in part):>6}"
              f" {sum(r['outcome'] == 'died' for r in part):>5} {sum(r['outcome'] == 'timeout' for r in part):>7}"
              f" {sum(r['cores_used'] for r in part):>5}")


if __name__ == "__main__":
    main()
