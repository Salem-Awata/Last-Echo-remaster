"""Measure what each lab weapon really does, and compare it with the contract.

    python -m tools.weapon_measure --out docs/review/C03/data

Every number is observed from outside: damage dealt, the swing clock and the
target's position. Nothing here is used by the game. Writes timing.json and timing.md.
"""
import argparse
import json
import math
from pathlib import Path
from unittest.mock import patch

from last_echo import weapons
from tools.weapon_lab import LAB_WEAPONS, LabGame

RADIUS = .26            # Fork scout, the lab's target.
STEP = .12              # Forward step when contact starts.
FINE = .001             # One simulated millisecond.
# Extra lane half width per Sweep card, in cells per side: the two proposals to compare.
SWEEP_WIDTHS = {"unchanged width": 0, "C02 draft": .048}


class Bench(LabGame):
    """An open room that records when contact is applied."""

    def __init__(self, key, targets=(), *upgrades):
        super().__init__("open", key)
        for name in upgrades:
            self.apply_perk(name)
        self.now, self.contacts, self.repeats, self.damage = 0.0, [], [], []
        for x, y in targets:
            enemy = self.make_enemy(self.player.x+x, self.player.y+y)
            enemy.health = enemy.max_health = 10**6
            enemy.home, enemy.hits = (enemy.x, enemy.y), 0
            self.enemies.append(enemy)

    def apply_player_slash(self, ghost=None, contact=None):
        (self.repeats if ghost else self.contacts).append(self.now)
        before = sum(e.health for e in self.enemies)
        super().apply_player_slash(ghost, contact)
        lost = before-sum(e.health for e in self.enemies)
        if lost:
            self.damage.append((self.now, lost))

    def tick(self, dt, press=False, dash=False, angle=0.0):
        aim = self.player.x+4*math.cos(angle), self.player.y+4*math.sin(angle)
        move = (math.cos(angle), math.sin(angle)) if dash else (0, 0)
        self.update_player(dt, move, press, aim, dash)
        self.now += dt


def swing(key, targets=(), *upgrades, dt=FINE, dash=False, seconds=None):
    """One press at time zero, then wait."""
    game = Bench(key, targets, *upgrades)
    for i in range(math.ceil((seconds or game.player.weapon.duration+.05)/dt)):
        game.tick(dt, i == 0, dash and i == 0)
    return game


def starts_while_holding(key, *upgrades, count=3):
    game, starts = Bench(key, (), *upgrades), []
    while len(starts) < count:
        before = game.player.attack_cooldown
        now = game.now
        game.tick(FINE, True)
        if game.player.attack_cooldown > before:
            starts.append((now, game.player.swing))
    return starts


def second_press(key, at, *upgrades):
    """Tap at zero and again at this time. Returns when and how the second swing starts."""
    game = Bench(key, (), *upgrades)
    for i in range(1100):
        before, now = game.player.attack_cooldown, game.now
        game.tick(FINE, i in (0, round(at/FINE)))
        if i and game.player.attack_cooldown > before:
            return now, game.player.swing
    return None


def edge(test, low, high):
    """The last value for which test is true, to about a millionth."""
    if not test(low) or test(high):
        raise ValueError("The edge is not inside the search range")
    for _ in range(18):
        middle = (low+high)/2
        low, high = (middle, high) if test(middle) else (low, middle)
    return low


def wall_time(key):
    """Time to the next swing in the full update, with and without the hit pause."""
    result = {}
    for name, targets in (("miss", ()), ("hit", ((.6, 0),))):
        game = Bench(key, targets)
        for i in range(2000):
            before, now = game.player.attack_cooldown, i*FINE
            game.update(FINE, (0, 0), True, (game.player.x+4, game.player.y))
            if i and game.player.attack_cooldown > before:
                result[name] = round(now*1000)
                break
    return result


def cancels(key):
    """Dash in the middle of each phase, with a target in reach."""
    spec, rows = weapons.WEAPONS[key], {}
    a, b, c = spec.anticipation_ms, spec.active_ms, spec.recovery_ms
    for phase, ms in (("anticipation", a/2), ("active", a+b/2), ("recovery", a+b+c/2)):
        game = Bench(key, ((.6, 0),))
        for i in range(round(spec.total_ms)+100):
            game.tick(FINE, i == 0, i == round(ms))
            if i == round(ms):
                rows[phase] = {"at_ms": round(ms), "swing_left_ms": game.player.attack_time*1000,
                               "cooldown_left_ms": round(game.player.attack_cooldown*1000)}
        rows[phase]["hits"] = len(game.damage)
    return rows


def frame_rates(key):
    rows = {}
    for name, dt in (("30 Hz", 1/30), ("60 Hz", 1/60), ("120 Hz", 1/120), ("50 ms frames", .05),
                     ("one 300 ms frame", .3)):
        game = swing(key, ((.6, 0), (.5, .1)), dt=dt)
        rows[name] = {"first_contact_ms": round(game.contacts[0]*1000, 1), "contact_frames": len(game.contacts),
                      "hits_per_target": [e.hits for e in game.enemies]}
    return rows


def measure(key):
    spec = weapons.WEAPONS[key]
    plain, dashed = swing(key), swing(key, dash=True, seconds=spec.duration+.2)
    held = starts_while_holding(key)

    def reaches(dash, *upgrades):
        return lambda d: bool(swing(key, ((d, 0),), *upgrades, dt=1/240, dash=dash).damage)

    def width(d):
        # Close to the end of the reach a cone is widest, so test at a fixed depth.
        return bool(swing(key, ((.9, d),), dt=1/240).damage)
    start = Bench(key).player.x
    dash_player = dashed.player
    travel = dash_player.x-start-STEP
    result = {
        "contract": {"contact_start_ms": spec.anticipation_ms, "contact_end_ms": spec.anticipation_ms+spec.active_ms,
                     "total_ms": spec.total_ms, "next_press_ms": spec.cooldown_ms, "combo_ms": spec.combo_ms,
                     "repeat_ms": spec.echo_ms, "reach": spec.reach, "dash_reach": round(spec.reach*spec.dash_reach, 3)},
        "attack_start_ms": 0,
        "contact_start_ms": round(plain.contacts[0]*1000), "contact_end_ms": round(plain.contacts[-1]*1000),
        "next_press_ms": round(held[1][0]*1000), "chain": [s for _, s in held],
        "earliest_buffered_press_ms": next(t for t in range(spec.cooldown_ms-230, spec.cooldown_ms)
                                           if (second_press(key, t/1000) or (9, 0))[0] <= spec.cooldown_ms/1000+.002),
        "last_chained_press_ms": max(t for t in range(spec.combo_ms-5, spec.combo_ms+5)
                                     if second_press(key, t/1000)[1] == "Attack3"),
        "full_update_next_swing_ms": wall_time(key),
        "reach_from_press_point": round(edge(reaches(False), .5, 3)-RADIUS, 3),
        "dash_hit_distance_from_press_point": round(edge(reaches(True), travel, 9)-RADIUS, 3),
        "dash_travel": round(travel, 3),
        "side_reach_at_0.9": round(edge(width, 0, 3)-RADIUS, 3),
        "dash": {"contact_start_ms": round(dashed.contacts[0]*1000), "contact_end_ms": round(dashed.contacts[-1]*1000),
                 "contact_after_dash_ms": round(dashed.contacts[0]*1000)-150,
                 "swing_reach": round(dash_player.swing_reach, 3)},
        "cancel": cancels(key), "frame_rates": frame_rates(key),
    }
    fast = starts_while_holding(key, "Tempo")
    quick = swing(key, (), "Tempo")
    finisher = Bench(key, ((.6, 0),), "Refrain")
    while len(finisher.repeats) < 1:
        finisher.tick(FINE, True)
    hold = starts_while_holding(key)
    after = swing(key, ((1.4, 0),), "Afterimage", dash=True, seconds=.8)
    result["upgrades"] = {
        "Tempo": {"contact_start_ms": round(quick.contacts[0]*1000), "next_press_ms": round(fast[1][0]*1000)},
        "Rhythm": {"last_chained_press_ms": max(t for t in range(spec.combo_ms+195, spec.combo_ms+205)
                                                if second_press(key, t/1000, "Rhythm")[1] == "Attack3")},
        "Reach": {"reach_from_press_point": round(edge(reaches(False, "Reach"), .5, 3)-RADIUS, 3)},
        "Refrain": {"repeat_after_press_ms": round((finisher.repeats[0]-hold[1][0])*1000),
                    "main_hit_end_ms": spec.anticipation_ms+spec.active_ms},
        "Afterimage": {"repeat_after_press_ms": round(after.repeats[0]*1000), "damage_events": len(after.damage)},
    }
    return result


def sweep_widths():
    """The lance's lane with each candidate gain, measured with real hits."""
    rows = {}
    for name, extra in SWEEP_WIDTHS.items():
        with patch.object(weapons, "LANE_SWEEP_CELLS_PER_DEGREE", extra/8):
            cards = {}
            for count in (0, 1, 3):
                half = edge(lambda d: bool(swing("rail_lance", ((.9, d),), *["Sweep"]*count, dt=1/240).damage),
                            0, 2)-RADIUS
                cards[f"{count} cards"] = {"half_width": round(half, 3), "total_width": round(2*half, 3)}
        rows[name] = cards
    return rows


def table(data):
    def row(name, get):
        return f"| {name} | "+" | ".join(str(get(data["weapons"][k])) for k in LAB_WEAPONS)+" |"

    def pair(field, group=None):
        def get(w):
            seen, wanted = (w if group is None else w[group])[field], w["contract"][field]
            return f"{seen} ({seen-wanted:+g})"
        return get
    lines = ["# Measured weapon timing and reach", "",
             "Simulated at 1000 Hz unless a row says otherwise. Brackets show the difference from C02's contract.",
             "Times count from the press, in milliseconds. Distances are cells to the target's edge.", "",
             "| | "+" | ".join(LAB_WEAPONS)+" |", "|---|"+"---:|"*len(LAB_WEAPONS),
             row("Attack start", lambda w: w["attack_start_ms"]),
             row("Contact start", pair("contact_start_ms")), row("Contact end", pair("contact_end_ms")),
             row("First press that starts a new swing at once", pair("next_press_ms")),
             row("Earliest press that is remembered", lambda w: w["earliest_buffered_press_ms"]),
             row("Last press that still chains", lambda w: f"{w['last_chained_press_ms']} (window {w['contract']['combo_ms']})"),
             row("Next swing in the full game loop, miss / hit", lambda w: "{miss} / {hit}".format(**w["full_update_next_swing_ms"])),
             row("Reach from the press point", lambda w: f"{w['reach_from_press_point']} (contract {w['contract']['reach']} + 0.12 step)"),
             row("Half width at 0.9 cells", lambda w: w["side_reach_at_0.9"]),
             row("Dash attack: contact start / end", lambda w: "{contact_start_ms} / {contact_end_ms}".format(**w["dash"])),
             row("Dash attack: contact starts after the 150 ms dash", lambda w: f"{w['dash']['contact_after_dash_ms']:+d}"),
             row("Dash attack: reach", lambda w: f"{w['dash']['swing_reach']} (contract {w['contract']['dash_reach']})"),
             row("Dash attack: hit distance from the press point", lambda w: w["dash_hit_distance_from_press_point"]), "",
             "## Upgrades, one card each", "",
             "| | "+" | ".join(LAB_WEAPONS)+" |", "|---|"+"---:|"*len(LAB_WEAPONS),
             row("Tempo: contact start / next press", lambda w: "{contact_start_ms} / {next_press_ms}".format(**w["upgrades"]["Tempo"])),
             row("Rhythm: last press that still chains", lambda w: w["upgrades"]["Rhythm"]["last_chained_press_ms"]),
             row("Reach: reach from the press point", lambda w: w["upgrades"]["Reach"]["reach_from_press_point"]),
             row("Refrain: repeat after the second press", lambda w: w["upgrades"]["Refrain"]["repeat_after_press_ms"]),
             row("Afterimage: repeat after the dash press", lambda w: w["upgrades"]["Afterimage"]["repeat_after_press_ms"]), "",
             "## Dash during each phase", "",
             "The target is in reach. The swing always ends at once and the cooldown keeps running.", "",
             "| Weapon | Phase | Dash at | Cooldown left | Hits |", "|---|---|---:|---:|---:|"]
    lines += [f"| {k} | {p} | {c['at_ms']} | {c['cooldown_left_ms']} | {c['hits']} |"
              for k in LAB_WEAPONS for p, c in data["weapons"][k]["cancel"].items()]
    lines += ["", "## Frame rates, two targets in reach", "",
              "| Weapon | Frames | First contact | Contact frames | Hits per target |", "|---|---|---:|---:|---|"]
    lines += [f"| {k} | {n} | {c['first_contact_ms']} | {c['contact_frames']} | {c['hits_per_target']} |"
              for k in LAB_WEAPONS for n, c in data["weapons"][k]["frame_rates"].items()]
    lines += ["", "## Lance width with Sweep (lab data only)", "",
              "| Proposal | Cards | Half width | Total width |", "|---|---|---:|---:|"]
    lines += [f"| {n} | {c} | {v['half_width']} | {v['total_width']} |"
              for n, cards in data["lance_sweep"].items() for c, v in cards.items()]
    return "\n".join(lines)+"\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", required=True)
    out = Path(parser.parse_args().out)
    data = {"weapons": {key: measure(key) for key in LAB_WEAPONS}, "lance_sweep": sweep_widths()}
    out.mkdir(parents=True, exist_ok=True)
    (out/"timing.json").write_text(json.dumps(data, indent=1)+"\n", encoding="utf8")
    text = table(data)
    (out/"timing.md").write_text(text, encoding="utf8")
    print(text)


if __name__ == "__main__":
    main()
