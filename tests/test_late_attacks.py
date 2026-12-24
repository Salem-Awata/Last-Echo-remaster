import math
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import last_echo_game as lg
from last_echo import late_attacks
from last_echo.assets_config import ACTORS
from last_echo.constants import (
    LATE_COUNT_CAP, LATE_WAVE_START, RAM_CHARGE_GAP, RAM_ELITE_CHARGES,
    RANGER_ELITE_VOLLEYS, RANGER_LEAD_MAX, RANGER_LEAD_SECONDS,
    RANGER_SHOT_COUNT, RANGER_SHOT_SPREAD_DEGREES, RANGER_STAGGER_INTERVAL,
    RANGER_STAGGER_RADIUS, RANGER_VOLLEY_GAP,
)
from last_echo.npc_states import ATTACK_PROFILES


def make_enemy(kind, x=5.0, y=5.0, elite=False):
    return SimpleNamespace(kind=kind, x=x, y=y, elite=elite, radius=.26,
                           attack_phase="ready", phase_time=0.0, attack_count=0)


def make_player(x=6.0, y=5.0, vx=0.0, vy=0.0, clock=0.0):
    return SimpleNamespace(x=x, y=y, vel=[vx, vy], clock=clock)


def drive(enemy, player, enemies=None, seconds=15.0, dt=1/60, on_windup=None):
    enemies = [enemy] if enemies is None else enemies
    now = 0.0
    impacts = []
    windups = []
    seen_attack = False
    for _ in range(int(seconds / dt)):
        prev = enemy.attack_phase
        dist = math.hypot(player.x - enemy.x, player.y - enemy.y)
        hit = late_attacks.update(enemy, player, dist, True, dt, now, enemies)
        if enemy.attack_phase == "windup" and prev != "windup":
            if on_windup:
                on_windup(enemy, player, len(impacts))
            late_attacks.start_windup(enemy, player)
            windups.append(now)
        if enemy.attack_phase == "attack" and prev == "windup":
            impacts.append((now, hit, enemy.attack_count,
                            tuple(getattr(enemy, "late_shot_dirs", ())),
                            enemy.attack_facing))
            seen_attack = True
        if seen_attack and enemy.attack_phase == "ready" and prev != "ready":
            break
        now += dt
    return impacts, windups


class LateAttackTests(unittest.TestCase):
    def test_numbers_and_gates(self):
        self.assertEqual(LATE_COUNT_CAP, 40)
        self.assertEqual(RANGER_SHOT_COUNT, 3)
        self.assertEqual(RANGER_ELITE_VOLLEYS, 2)
        self.assertEqual(RAM_ELITE_CHARGES, 2)
        self.assertGreater(RANGER_SHOT_SPREAD_DEGREES, 0)
        self.assertGreater(RANGER_LEAD_SECONDS, 0)
        self.assertGreater(RANGER_LEAD_MAX, 0)
        self.assertGreater(RANGER_VOLLEY_GAP, 0)
        self.assertGreater(RANGER_STAGGER_INTERVAL, 0)
        self.assertGreater(RANGER_STAGGER_RADIUS, 0)
        self.assertGreater(RAM_CHARGE_GAP, 0)
        self.assertTrue(late_attacks.is_special(make_enemy("ranger")))
        self.assertTrue(late_attacks.is_special(make_enemy("ram", elite=True)))
        self.assertFalse(late_attacks.is_special(make_enemy("ram")))
        self.assertFalse(late_attacks.is_special(make_enemy("brute")))

    def test_ranger_leads_moving_player_and_spreads_three_shots(self):
        enemy = make_enemy("ranger", 5, 5)
        still = make_player(5, 8)
        still_dirs = late_attacks.lead_directions(enemy, still)
        self.assertEqual(len(still_dirs), 3)
        self.assertAlmostEqual(still_dirs[1][0], 0.0, places=6)
        self.assertAlmostEqual(still_dirs[1][1], 1.0, places=6)

        moving = make_player(5, 8, vx=4.0, vy=0.0)
        dirs = late_attacks.lead_directions(enemy, moving)
        lead = min(RANGER_LEAD_MAX, 4.0 * RANGER_LEAD_SECONDS)
        expected = math.atan2(3.0, lead)
        base = math.atan2(dirs[1][1], dirs[1][0])
        self.assertAlmostEqual(base - expected, 0.0, places=2)
        self.assertEqual(len(dirs), RANGER_SHOT_COUNT)
        angles = [math.atan2(dy, dx) for dx, dy in dirs]
        spread = math.radians(RANGER_SHOT_SPREAD_DEGREES)
        self.assertAlmostEqual(angles[1] - angles[0], spread, places=6)
        self.assertAlmostEqual(angles[2] - angles[1], spread, places=6)

        late_attacks.start_windup(enemy, moving)
        self.assertEqual(enemy.attack_facing, enemy.late_shot_dirs[1])
        self.assertEqual(len(enemy.late_shot_dirs), 3)

    def test_ranger_spread_hits_along_each_shot_lane(self):
        enemy = make_enemy("ranger", 5, 5)
        player = make_player(5, 8)
        late_attacks.start_windup(enemy, player)
        for dx, dy in enemy.late_shot_dirs:
            target = make_player(enemy.x + 4.0 * dx, enemy.y + 4.0 * dy)
            self.assertTrue(late_attacks.shot_hits(enemy, target))
        off = make_player(enemy.x + 2.0 * math.cos(.6), enemy.y + 2.0 * math.sin(.6))
        self.assertFalse(late_attacks.shot_hits(enemy, off))

    def test_elite_ranger_fires_two_telegraphed_volleys(self):
        windup = ATTACK_PROFILES["ranger"][0]
        player = make_player(5, 8)
        for elite, expected in ((False, 1), (True, 2)):
            enemy = make_enemy("ranger", 5, 5, elite=elite)

            def reaim(e, p, fired):
                if fired:
                    p.vel = [4.0, 0.0]

            impacts, windups = drive(enemy, player, on_windup=reaim)
            with self.subTest(elite=elite):
                self.assertEqual(len(impacts), expected)
                self.assertEqual(len(windups), expected)
                self.assertEqual(enemy.attack_count, expected)
                for i, (t, hit, count, dirs, facing) in enumerate(impacts):
                    self.assertTrue(hit)
                    self.assertEqual(count, i + 1)
                    self.assertEqual(len(dirs), RANGER_SHOT_COUNT)
                    self.assertGreaterEqual(t - windups[i], windup - 2 / 60)
                if expected == 2:
                    self.assertGreaterEqual(impacts[1][0] - impacts[0][0],
                                            windup + RANGER_VOLLEY_GAP - 2 / 60)
                    self.assertAlmostEqual(impacts[0][4][0], 0.0, places=6)
                    self.assertAlmostEqual(impacts[0][4][1], 1.0, places=6)
                    self.assertGreater(impacts[1][4][0], 0.1)

    def test_nearby_rangers_stagger_impacts(self):
        windup = ATTACK_PROFILES["ranger"][0]
        player = make_player(5, 8)
        a = make_enemy("ranger", 5, 5)
        b = make_enemy("ranger", 6, 5)
        for e in (a, b):
            e.attack_phase = "windup"
            e.phase_time = windup
            e.late_volleys = 1
            e.late_volley = 0
        self.assertTrue(late_attacks.update(a, player, 3.0, True, 0.0, 0.0, [a, b]))
        self.assertEqual(a.attack_phase, "attack")
        self.assertEqual(a.late_fired_at, 0.0)
        self.assertFalse(late_attacks.update(b, player, 3.0, True, 0.0, 0.0, [a, b]))
        self.assertEqual(b.attack_phase, "windup")
        self.assertEqual(b.phase_time, windup)
        self.assertFalse(late_attacks.update(b, player, 3.0, True, 0.0,
                                             RANGER_STAGGER_INTERVAL * .5, [a, b]))
        self.assertEqual(b.attack_phase, "windup")
        self.assertTrue(late_attacks.update(b, player, 3.0, True, 0.0,
                                            RANGER_STAGGER_INTERVAL + .01, [a, b]))
        self.assertEqual(b.attack_phase, "attack")

        far = make_enemy("ranger", 5 + RANGER_STAGGER_RADIUS + .5, 5)
        far.attack_phase = "windup"
        far.phase_time = windup
        far.late_volleys = 1
        far.late_volley = 0
        self.assertTrue(late_attacks.update(far, player, 3.0, True, 0.0, 0.0, [a, far]))

    def test_elite_ram_charges_twice_with_reaim_and_warning(self):
        windup, active, _, reach = ATTACK_PROFILES["ram"]
        ram = make_enemy("ram", 5, 5, elite=True)
        player = make_player(5, 8)

        def on_windup(e, p, fired):
            if fired:
                p.x, p.y = 8, 5

        impacts, windups = drive(ram, player, on_windup=on_windup)
        self.assertEqual(len(impacts), 2)
        self.assertEqual(len(windups), 2)
        self.assertEqual(ram.attack_count, 2)
        self.assertAlmostEqual(impacts[0][4][0], 0.0, places=6)
        self.assertAlmostEqual(impacts[0][4][1], 1.0, places=6)
        self.assertAlmostEqual(impacts[1][4][0], 1.0, places=6)
        self.assertAlmostEqual(impacts[1][4][1], 0.0, places=6)
        self.assertGreaterEqual(impacts[1][0] - impacts[0][0],
                                active + RAM_CHARGE_GAP + windup - 3 / 60)
        for i, (t, _, _, _, _) in enumerate(impacts):
            self.assertGreaterEqual(t - windups[i], windup - 2 / 60)

    def test_game_wiring_is_steel_and_late_wave_only(self):
        for steel, wave, late in ((object(), 20, True), (None, 20, False),
                                  (object(), LATE_WAVE_START - 1, False)):
            game = lg.Game(42, 20)
            player = game.player
            enemy = lg.Enemy(round(player.x) + 3, round(player.y), 20)
            enemy.kind = enemy.skin = "ranger"
            enemy.radius = ACTORS["ranger"][2]
            enemy.elite = False
            game.enemies = [enemy]
            game.wave = wave
            player.vel = [0.0, 4.0]
            with patch.object(lg, "steel", steel):
                game.update_enemies(1 / 60)
            with self.subTest(steel=bool(steel), wave=wave):
                self.assertEqual(enemy.attack_phase, "windup")
                if late:
                    self.assertEqual(len(enemy.late_shot_dirs), 3)
                    self.assertGreater(enemy.attack_facing[1], 0.05)
                else:
                    self.assertFalse(hasattr(enemy, "late_shot_dirs"))
                    self.assertAlmostEqual(enemy.attack_facing[1], 0.0, places=6)


if __name__ == "__main__":
    unittest.main()
