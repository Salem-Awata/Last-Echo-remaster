"""Four small fights that ask when a weapon is the right choice. Lab only, SIMULATED.

    python -m tools.combat_bench --out DIR

    ring       eight enemies around the player
    column     six enemies in one line
    corridor   a shield carrier in front of four enemies, between two walls
    priority   one sturdy enemy, nothing else

The enemies have their real health and the shield carrier its real guard, but nobody
moves or attacks. A simple script plays: walk to the next enemy, aim at it, hold attack.
So this measures clearing, never danger, and it cannot replace a person playing.
Damage, reach and timing are the current ones. Nothing here changes them.
"""
import argparse
import json
import math
import os
from pathlib import Path
import random
import statistics

import last_echo_game as lg
from last_echo.grid_flags import CellFlags
from tools import weapon_lab as lab

WAVE = 3
SEEDS = range(20)           # Each seed moves every enemy a little.
WIGGLE = .08                # Cells.
CHAIN_SECONDS = 1.0         # Kills closer together than this belong to one chain.
GUARD_SECONDS = 2.0, 1.0    # Shield up, then open. The real enemy opens after an attack.
# Where the script stops walking. Standing close costs nothing here, in the game it is risky.
STAND = {"reach": lambda p: .85*p.reach, "close": lambda p: .5}
LIMIT = 60                  # Seconds before a fight counts as not cleared.

# Enemy kind and place, relative to the player. The attack lane runs along +x.
FIGHTS = {
    "ring": [("stalker", math.cos(a*math.tau/8), math.sin(a*math.tau/8)) for a in range(8)],
    "column": [("stalker", 1+.45*i, 0) for i in range(6)],
    "corridor": [("sentinel", 1.2, 0)]+[("stalker", 1.8+.45*i, 0) for i in range(4)],
    "priority": [("brute", 1.2, 0)],
}


class BenchGame(lab.LabGame):
    def __init__(self, fight, weapon, seed):
        super().__init__("open", weapon)
        p, luck = self.player, random.Random(seed)
        self.clock = 0
        if fight == "corridor":
            for x in range(-1, 5):
                for y in (-1, 1):
                    self.grid.set_flag(round(p.x)+x, round(p.y)+y, CellFlags("wall", True, True, True))
        for kind, x, y in FIGHTS[fight]:
            enemy = self.make_enemy(p.x+x+luck.uniform(-WIGGLE, WIGGLE), p.y+y+luck.uniform(-WIGGLE, WIGGLE),
                                    kind, wave=WAVE)
            enemy.home, enemy.hits, enemy.spawn_timer = (enemy.x, enemy.y), 0, 0
            self.enemies.append(enemy)

    def apply_player_slash(self, ghost=None, contact=None):
        # Killed enemies leave the list during the hit, so count on a copy.
        before = [(enemy, enemy.health) for enemy in self.enemies]
        lab.WeaponGame.apply_player_slash(self, ghost, contact)
        for enemy, health in before:
            enemy.hits += enemy.health < health

    def update_enemies(self, dt):
        super().update_enemies(dt)
        self.clock += dt
        closed = self.clock % sum(GUARD_SECONDS) < GUARD_SECONDS[0]
        for enemy in self.enemies:
            if enemy.kind == "sentinel":
                dx, dy = self.player.x-enemy.x, self.player.y-enemy.y
                length = math.hypot(dx, dy) or 1
                enemy.guard, enemy.attack_phase = (dx/length, dy/length), "ready" if closed else "recovery"


def play(fight, weapon, seed, stand="reach"):
    """One scripted fight. Times are seconds of simulated play."""
    game = BenchGame(fight, weapon, seed)
    p, kills, swings, touched = game.player, [], 0, 0
    everyone = list(game.enemies)
    for tick in range(LIMIT*60):
        if not game.enemies:
            break
        target = min(game.enemies, key=lambda e: math.dist((e.x, e.y), (p.x, p.y)))
        dx, dy = target.x-p.x, target.y-p.y
        far = math.hypot(dx, dy)
        walk = (dx/far, dy/far) if far > STAND[stand](p) else (0, 0)
        alive, hits, before = len(game.enemies), sum(e.hits for e in everyone), p.attack_time
        game.update_player(1/60, walk, far < p.reach+target.radius, (target.x, target.y))
        game.update_enemies(1/60)
        swings += p.attack_time > before
        touched += sum(e.hits for e in everyone)-hits
        kills += [tick/60]*(alive-len(game.enemies))
    chain = best = 0
    for i, at in enumerate(kills):
        chain = chain+1 if i and at-kills[i-1] <= CHAIN_SECONDS else 1
        best = max(best, chain)
    return {"cleared": not game.enemies, "seconds": kills[-1] if kills else LIMIT, "swings": swings,
            "hits_per_swing": touched/max(1, swings), "best_chain": best}


def measure():
    result = {}
    for fight, stand in ((f, s) for f in FIGHTS for s in STAND):
        for weapon in lab.LAB_WEAPONS:
            runs = [play(fight, weapon, seed, stand) for seed in SEEDS]
            seconds = [r["seconds"] for r in runs]
            result.setdefault(f"{fight}, {stand}", {})[weapon] = {
                "cleared": sum(r["cleared"] for r in runs), "runs": len(runs),
                "seconds": round(statistics.median(seconds), 2),
                "range": [round(min(seconds), 2), round(max(seconds), 2)],
                **{k: round(statistics.median(r[k] for r in runs), 2) for k in ("swings", "hits_per_swing", "best_chain")}}
    return result


def table(data):
    lines = ["# Combat bench", "", f"SIMULATED: standing enemies with wave {WAVE} health and one simple script, "
             f"{len(SEEDS)} small variations. No damage taken, no movement by enemies, no human.", "",
             "| Fight, standing | Weapon | Cleared | Seconds, median (range) | Against the sword | Swings | Hits per swing | Best kill chain |",
             "|---|---|---:|---|---:|---:|---:|---:|"]
    for fight, weapons in data.items():
        for weapon, r in weapons.items():
            change = 100*(r["seconds"]/weapons["capacitor"]["seconds"]-1)
            lines.append(f"| {fight} | {weapon} | {r['cleared']}/{r['runs']} | {r['seconds']} ({r['range'][0]} to {r['range'][1]}) | "
                         f"{'' if weapon == 'capacitor' else f'{change:+.0f}%'} | {r['swings']:g} | {r['hits_per_swing']} | {r['best_chain']:g} |")
    return "\n".join(lines)+"\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    os.environ["LAST_ECHO_ART"] = "steel"
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    lg.init_display(42)
    data, out = measure(), Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    (out/"bench.json").write_text(json.dumps(data, indent=1)+"\n", encoding="utf8")
    (out/"bench.md").write_text(table(data), encoding="utf8")
    print(table(data))


if __name__ == "__main__":
    main()
