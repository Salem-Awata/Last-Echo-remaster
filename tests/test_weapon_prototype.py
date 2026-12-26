"""The isolated weapon interface: sword parity first, then the two drafts."""
import copy
import json
import math
from pathlib import Path
import random
import subprocess
import sys
import unittest
from unittest.mock import patch

import last_echo_game as lg
from last_echo import weapons
from last_echo.constants import SLASH_DAMAGE_END, SLASH_DAMAGE_START
from last_echo.grid_flags import CellFlags
from last_echo.weapons import WEAPONS
from tests.test_difficulty import SteelCase
from tools import check_proposal
from tools.weapon_lab import SCREEN_DIRECTIONS, WeaponGame, world_direction

ROOT = Path(__file__).resolve().parents[1]
DRAFTS = ("stackbreaker", "rail_lance")
GENERATORS = {}


def make(key="capacitor", wave=1, cls=WeaponGame, seed=42):
    if (seed, wave) not in GENERATORS:
        generator = lg.MapGenerator(lg.make_generator_config(wave))
        generator.generate(seed)
        GENERATORS[seed, wave] = generator
    extra = {"weapon": key} if cls is WeaponGame else {}
    return cls(seed, wave, generator=copy.deepcopy(GENERATORS[seed, wave]), **extra)


def arena(key, *offsets, kind="stalker"):
    """The player in an open room, with sturdy enemies at the given offsets."""
    game = make(key)
    room = max(game.rooms, key=lambda r: r.w*r.h)
    p = game.player
    p.x, p.y = map(float, room.center)
    for y in range(-4, 5):
        for x in range(-4, 5):
            if game.grid.flag_at(round(p.x)+x, round(p.y)+y):
                game.grid.set_flag(round(p.x)+x, round(p.y)+y, None)
    game.enemies = []
    for dx, dy in offsets:
        enemy = game.make_enemy(p.x+dx, p.y+dy, kind)
        enemy.health = enemy.max_health = 10**6
        game.enemies.append(enemy)
    return game


def swing(game, dx=1.0, dy=0.0, dt=1/60, dash=False, frames=None):
    """One press toward a bearing. Returns the times at which health dropped."""
    p = game.player
    health = sum(e.health for e in game.enemies)
    hits, now = [], 0.0
    for i in range(frames or math.ceil(p.weapon.duration/dt)+2):
        game.update_player(dt, (dx, dy) if dash and not i else (0, 0), not i,
                           (p.x+4*dx, p.y+4*dy), dash and not i)
        left = sum(e.health for e in game.enemies)
        if left < health:
            hits.append(now)
        health = left
        now += dt
    return hits


class ParityTests(SteelCase):
    def state(self, game):
        p = game.player
        fields = ("x", "y", "health", "attack_time", "attack_cooldown", "attack_elapsed", "combo_step",
                  "combo_timer", "swing", "buffer", "special", "dash_time", "dash_cooldown", "direction",
                  "left", "swing_reach", "attack_direction", "attack_lunged", "attack_button_down")
        return ([getattr(p, f) for f in fields], game.state, game.score, game.streak, game.freeze,
                [(e.kind, e.x, e.y, e.health, e.hit_flash) for e in game.enemies],
                [(d, g.x, g.y) for d, g in game.echoes], len(game.effects), game.rewards.drops,
                len(game.grid.blocked))

    def test_capacitor_matches_the_live_game_frame_by_frame(self):
        perks = ("Reach", "Sweep", "Rhythm", "Tempo", "Crush", "Lunge", "Refrain", "Afterimage",
                 "Edge", "Fang", "Cull", "Reflex")
        landed = 0
        for steel in (lg.steel, None) if lg.steel else (self.steel_stub(), None):
            for case, (wave, dt) in enumerate(((1, 1/60), (4, 1/60), (7, 1/30), (10, .05), (13, 1/144))):
                with self.subTest(wave=wave, dt=dt, steel=bool(steel)), patch.object(lg, "steel", steel):
                    live, lab = make(cls=lg.Game, wave=wave), make(wave=wave)
                    rng = random.Random(case)
                    for game in (live, lab):
                        game.player.max_health = game.player.health = 10**6
                        for name in perks[:2*case+2]:
                            game.apply_perk(name)
                        for enemy in game.enemies:
                            enemy.spawn_timer = 0
                            enemy.x, enemy.y = game.player.x+.6, game.player.y
                    start = sum(e.health for e in live.enemies)
                    move, press = (0, 0), False
                    for frame in range(500):
                        if frame % 9 == 0:
                            angle = rng.random()*math.tau
                            move = rng.choice(((0, 0), (math.cos(angle)*.7, math.sin(angle)*.7)))
                            press = rng.random() < .7
                        dash, sway = rng.random() < .03, rng.random()-.5
                        for game in (live, lab):
                            p = game.player
                            e = min(game.enemies, key=lambda e: math.dist((e.x, e.y), (p.x, p.y)),
                                    default=p)
                            game.update(dt, move, press, (e.x+sway, e.y), dash)
                        self.assertEqual(self.state(live), self.state(lab), frame)
                    landed += start > sum(e.health for e in live.enemies)
        self.assertGreater(landed, 6)

    @staticmethod
    def steel_stub():
        from tests.test_difficulty import STEEL
        return STEEL

    def test_contact_times(self):
        hits = swing(arena("capacitor", (.6, 0)), dt=.001)
        self.assertEqual(len(hits), 1)
        self.assertAlmostEqual(hits[0], .102, delta=.002)

    def test_unknown_weapon_is_the_sword(self):
        for bad in (None, "", "railgun", 7, []):
            self.assertIs(weapons.weapon(bad), WEAPONS["capacitor"])


class IsolationTests(unittest.TestCase):
    def test_the_game_does_not_load_the_prototype(self):
        code = "import sys, last_echo_game; print([m for m in sys.modules if 'weapon' in m])"
        out = subprocess.run([sys.executable, "-B", "-c", code], cwd=ROOT, text=True,
                             capture_output=True, check=True).stdout
        self.assertEqual(out.strip().splitlines()[-1], "[]")

    def test_only_the_sword_is_approved(self):
        self.assertEqual([k for k, w in WEAPONS.items() if w.approved], ["capacitor"])


class DraftTests(SteelCase):
    def test_eight_screen_directions(self):
        for key in WEAPONS:
            for name, screen in SCREEN_DIRECTIONS.items():
                with self.subTest(weapon=key, direction=name):
                    dx, dy = world_direction(*screen)
                    sx, sy = dx-dy, (dx+dy)/2
                    self.assertAlmostEqual(math.atan2(sy, sx), math.atan2(screen[1], screen[0]))
                    # In front, behind, and well to the side.
                    game = arena(key, (dx*.8, dy*.8), (-dx*.8, -dy*.8), (-dy*.8, dx*.8))
                    swing(game, dx, dy)
                    self.assertEqual([e.health < 10**6 for e in game.enemies], [True, False, False])
                    self.assertAlmostEqual(game.player.attack_direction[0], dx)

    def test_reach_and_width_edges(self):
        radius = .26
        for key in WEAPONS:
            spec = WEAPONS[key]
            # The player steps .12 forward before the first contact test.
            far = spec.reach+radius+.12
            for distance, hit in ((far-.01, True), (far+.01, False)):
                game = arena(key, (distance, 0))
                self.assertEqual(bool(swing(game)), hit, (key, distance))
        edge = WEAPONS["rail_lance"].lane_half+radius
        for side, hit in ((edge-.01, True), (edge+.01, False)):
            self.assertEqual(bool(swing(arena("rail_lance", (1.0, side)))), hit)

    def test_lance_hits_a_line_and_blade_hits_a_wide_arc(self):
        line = ((.5, 0), (1.0, 0), (1.7, 0))
        spread = ((.8, 0), (.5, .75), (.5, -.75))
        for key, offsets, wanted in (("rail_lance", line, 3), ("stackbreaker", line, 2),
                                     ("rail_lance", spread, 1), ("stackbreaker", spread, 3),
                                     ("capacitor", spread, 1)):
            game = arena(key, *offsets)
            swing(game)
            self.assertEqual(sum(e.health < 10**6 for e in game.enemies), wanted, (key, offsets))

    def test_walls_block(self):
        for key in WEAPONS:
            game = arena(key, (1.0, 0))
            self.assertTrue(swing(game), key)
            game = arena(key, (1.0, 0))
            p = game.player
            game.grid.set_flag(round(p.x)+1, round(p.y), CellFlags("wall", True, True, True))
            self.assertFalse(swing(game), key)

    def test_each_target_is_hit_once_at_the_drafted_time(self):
        for key, start in (("stackbreaker", .220), ("rail_lance", .150), ("arc_baton", .070)):
            hits = swing(arena(key, (.6, 0)), dt=.001)
            self.assertEqual(len(hits), 1, key)
            self.assertAlmostEqual(hits[0], start, delta=.002)

    def test_long_frames_never_skip_or_double_a_hit(self):
        for key in WEAPONS:
            for haste in (0, .5, 1, 2, 4):
                for dt in (1/144, 1/60, 1/30, .05, .11):
                    for phase in (0, .3, .7):
                        game = arena(key, (.6, 0))
                        game.player.haste = haste
                        game.update_player(dt*phase, (0, 0), False, (game.player.x+1, game.player.y))
                        self.assertEqual(len(swing(game, dt=dt)), 1, (key, haste, dt))

    def test_cooldown_and_haste(self):
        for key in WEAPONS:
            for haste in (0, .5):
                game = arena(key, (.6, 0))
                p = game.player
                p.haste, starts, last = haste, [], 0
                for i in range(3000):
                    before = p.attack_cooldown
                    game.update_player(.001, (0, 0), True, (p.x+1, p.y))
                    if p.attack_cooldown > before:
                        starts.append((i-last)/1000)
                        last = i
                self.assertAlmostEqual(starts[2], p.weapon.cooldown/(1+haste), delta=.002)

    def test_second_hit_chains_while_holding(self):
        for key in WEAPONS:
            game = arena(key, (.6, 0))
            p = game.player
            seen = []
            for _ in range(200):
                game.update_player(1/60, (0, 0), True, (p.x+1, p.y))
                if p.attack_elapsed == 0 and p.attack_time:
                    seen.append(p.swing)
            self.assertEqual(seen[:4], ["Attack1", "Attack3"]*2, key)

    def test_knockback_and_damage_are_relative_to_the_sword(self):
        for key, spec in WEAPONS.items():
            game = arena(key, (.6, 0))
            enemy = game.enemies[0]
            x = enemy.x
            swing(game)
            self.assertAlmostEqual(enemy.x-x, spec.knockback)
            self.assertEqual(10**6-enemy.health, round(18*spec.damage))
            self.assertEqual(game.player.damage, 18)

    def test_dash_cancels_and_dash_attack_keeps_its_aim(self):
        for key in WEAPONS:
            spec = WEAPONS[key]
            game = arena(key, (.6, 0))
            p = game.player
            game.update_player(.02, (0, 0), True, (p.x+1, p.y))
            cooldown = p.attack_cooldown
            game.update_player(.02, (-1, 0), False, (p.x+1, p.y), True)
            self.assertEqual(p.attack_time, 0)
            self.assertAlmostEqual(p.attack_cooldown, cooldown-.02)
            self.assertEqual(game.enemies[0].health, 10**6)
            game = arena(key)
            p = game.player
            game.update_player(.02, (0, 1), True, (p.x+1, p.y), True)
            self.assertEqual(p.swing, "DashAttack")
            self.assertAlmostEqual(p.swing_reach, spec.reach*spec.dash_reach)
            locked = p.attack_direction
            for _ in range(5):
                game.update_player(.02, (0, 0), False, (p.x, p.y-1))
            self.assertEqual(p.attack_direction, locked)

    def test_every_perk_applies(self):
        for key in WEAPONS:
            game = make(key)
            p, spec = game.player, WEAPONS[key]
            for perk in ("Reach", "Sweep", "Rhythm"):
                game.apply_perk(perk)
            self.assertAlmostEqual(p.reach, spec.reach+.18)
            self.assertAlmostEqual(p.arc, spec.arc_half+8)
            self.assertAlmostEqual(p.window, spec.combo_window+.2)
        self.assertAlmostEqual(weapons.lane_half_width(self.swept("rail_lance")), .20+.048)
        for key in DRAFTS:
            single = self.finisher(key)
            self.assertEqual(self.finisher(key, "Refrain"), 2*single)
            self.assertGreater(self.finisher(key, "Crush"), single)

    @staticmethod
    def swept(key):
        game = make(key)
        game.apply_perk("Sweep")
        return game.player

    @staticmethod
    def finisher(key, *perks):
        """Total damage of the second hit, including repeats."""
        game = arena(key, (.6, 0))
        for perk in perks:
            game.apply_perk(perk)
        p = game.player
        while p.swing != "Attack3":
            game.update_player(1/120, (0, 0), True, (p.x+1, p.y))
        before = game.enemies[0].health
        for _ in range(110):
            game.update_player(1/120, (0, 0), False, (p.x+1, p.y))
        return before-game.enemies[0].health

    def test_repeats_follow_the_real_contact(self):
        for key, spec in WEAPONS.items():
            self.assertEqual(spec.echo_ms-spec.anticipation_ms-spec.active_ms, 94, key)

    def test_switching_keeps_upgrades(self):
        game = make()
        for perk in ("Reach", "Sweep", "Rhythm"):
            game.apply_perk(perk)
        p = game.player
        start = p.reach, p.arc, p.window
        for key in ("rail_lance", "stackbreaker", "arc_baton", "capacitor"):
            weapons.equip(p, key)
            self.assertAlmostEqual(p.reach-WEAPONS[key].reach, .18)
        for now, then in zip((p.reach, p.arc, p.window), start):
            self.assertAlmostEqual(now, then)

    def test_guard_and_tower_rules_still_apply(self):
        for key in DRAFTS:
            game = arena(key, (.8, 0), kind="sentinel")
            game.enemies[0].guard = (-1, 0)
            self.assertFalse(swing(game), key)
            game.enemies[0].guard = (1, 0)
            game.player.attack_cooldown = 0
            self.assertTrue(swing(game), key)


class ArtAdapterTests(unittest.TestCase):
    def test_fallback_contact_frames_line_up(self):
        for spec in WEAPONS.values():
            for t, wanted in ((0, 0), (spec.active_start, SLASH_DAMAGE_START),
                              (spec.active_end, SLASH_DAMAGE_END), (1, 1)):
                self.assertAlmostEqual(weapons.art_progress(spec, t), wanted)
        for i in range(101):
            self.assertAlmostEqual(weapons.art_progress(WEAPONS["capacitor"], i/100), i/100)

    def test_missing_or_unwired_art_falls_back(self):
        key, sword = "weapons/rail_lance", "weapons/capacitor_blade"
        for entry in (None, {"wired": False}, {"wired": True, "preview_only": True}):
            self.assertEqual(weapons.sheet({key: entry} if entry else {}, key, sword), sword)
        self.assertEqual(weapons.sheet({key: {"wired": True}}, key, sword), key)

    def test_published_fragment_follows_the_contract(self):
        path = ROOT/"docs/review/C02/manifest_proposal.json"
        self.assertEqual(check_proposal.check(path)[0], [])
        data = json.loads(path.read_text(encoding="utf8"))
        entry = next(e for e in data["entries"] if e["key"].endswith("rail_lance_thrust")
                     and e["key"].startswith("player/"))
        live = {"weapons/cut_1": {}}
        for change in ({"wired": True}, {"pivot": [99, 0]}, {"durations_ms": [65, 85, 40, 45, 80, 70]},
                       {"hit_markers": [9]}, {"sockets": []}, {"blade_layer": []},
                       {"key": "weapons/cut_1", "path": "weapons/cut_1.png"}):
            self.assertTrue(check_proposal.check_entry({**entry, **change}, live, path.parent)[0], change)


if __name__ == "__main__":
    unittest.main()
