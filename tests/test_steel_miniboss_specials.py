import math
import unittest
from unittest.mock import patch

import last_echo_game as lg
from last_echo import miniboss_attacks
from last_echo.assets_config import ACTORS
from last_echo.camera import Camera
from last_echo.constants import (
    STEEL_MINIBOSS_KINDS, STEEL_MINIBOSS_RAM_CHARGES,
    STEEL_MINIBOSS_RING_GAPS, STEEL_MINIBOSS_RING_RAYS,
)
from last_echo.mapgen import MapGrid, ROOM


def arena(kind, wave=10, enemy_pos=(8.0, 10.0), player_pos=(10.0, 10.0)):
    game = lg.Game(42, wave)
    game.grid = MapGrid(20, 20, ROOM)
    game.player.x, game.player.y = player_pos
    game.player.clock = 0.0
    enemy = lg.Enemy(enemy_pos[0], enemy_pos[1], wave)
    enemy.kind = enemy.skin = kind
    enemy.radius = ACTORS[kind][2]
    enemy.miniboss = True
    enemy.attack_phase = "ready"
    enemy.phase_time = 0.0
    enemy.attack_count = 0
    game.enemies = [enemy]
    hits = []
    game.take_hit = lambda source, damage: hits.append((source, damage))
    return game, enemy, hits


def drive(game, seconds, dt=0.05):
    elapsed = 0.0
    while elapsed < seconds - 1e-9:
        game.update_enemies(dt)
        game.player.clock += dt
        elapsed += dt


class MinibossSpecialTests(unittest.TestCase):
    def test_every_miniboss_triggers_one_cooldown_special_with_warning(self):
        for kind in STEEL_MINIBOSS_KINDS:
            with self.subTest(kind=kind), patch.object(lg, "steel", object()):
                game, enemy, _ = arena(kind)
                game.update_enemies(0.016)
                self.assertEqual(enemy.miniboss_special, kind)
                self.assertEqual(enemy.attack_phase, "windup")
                self.assertGreaterEqual(enemy.windup_duration, 0.60)
                self.assertGreater(enemy.special_ready_at, game.player.clock)
                polygons = miniboss_attacks.warning_polygons(enemy)
                self.assertTrue(polygons)
                if kind == "sentinel":
                    self.assertEqual(len(polygons),
                                     STEEL_MINIBOSS_RING_RAYS - len(STEEL_MINIBOSS_RING_GAPS))
                else:
                    self.assertEqual(len(polygons), 1)
                projected = lg.enemy_warning_polygons(enemy, Camera())
                self.assertEqual(len(projected), len(polygons))
                enemy.miniboss_special = None
                self.assertFalse(miniboss_attacks.trigger_in_range(
                    enemy, game.player, game.grid, game.wave,
                    enemy.special_ready_at - 0.01))
                self.assertTrue(miniboss_attacks.ready(enemy, enemy.special_ready_at))

    def test_brute_ground_slam_circle_hits_inside_and_can_be_dodged(self):
        with patch.object(lg, "steel", object()):
            for dodge in (False, True):
                game, enemy, hits = arena("brute")
                drive(game, 0.5)
                self.assertEqual(enemy.miniboss_special, "brute")
                self.assertEqual(enemy.attack_phase, "windup")
                polygon = miniboss_attacks.warning_polygons(enemy)[0]
                for px, py in polygon:
                    self.assertAlmostEqual(math.hypot(
                        px - enemy.special_center[0], py - enemy.special_center[1]),
                        2.2, places=4)
                if dodge:
                    game.player.x, game.player.y = 18.0, 10.0
                drive(game, 1.0)
                self.assertEqual(hits, [] if dodge else [("brute", enemy.damage)])

    def test_ram_special_charges_twice_each_with_its_own_warning(self):
        with patch.object(lg, "steel", object()):
            game, enemy, hits = arena("ram")
            drive(game, 0.5)
            self.assertEqual(enemy.attack_phase, "windup")
            first_windup = enemy.windup_duration
            drive(game, 1.2)
            self.assertEqual(len(hits), 1)
            self.assertEqual(enemy.attack_phase, "windup")
            self.assertEqual(enemy.late_charge, 2)
            self.assertGreaterEqual(enemy.windup_duration, 0.60)
            self.assertEqual(enemy.windup_duration, first_windup)
            self.assertEqual(len(miniboss_attacks.warning_polygons(enemy)), 1)
            drive(game, 2.0)
            self.assertEqual(len(hits), STEEL_MINIBOSS_RAM_CHARGES)
            self.assertIsNone(enemy.miniboss_special)

    def test_ram_two_charges_are_dodgeable(self):
        with patch.object(lg, "steel", object()):
            game, enemy, hits = arena("ram")
            drive(game, 0.5)
            game.player.x, game.player.y = 8.0, 16.0
            drive(game, 3.0)
            self.assertEqual(hits, [])

    def test_borer_burrows_then_erupts_at_marked_spot(self):
        with patch.object(lg, "steel", object()):
            for dodge in (False, True):
                game, enemy, hits = arena("borer", player_pos=(11.0, 10.0))
                drive(game, 0.5)
                self.assertEqual(enemy.miniboss_special, "borer")
                center = enemy.special_center
                self.assertAlmostEqual(center[0], 11.0)
                self.assertAlmostEqual(center[1], 10.0)
                if dodge:
                    game.player.x, game.player.y = 18.0, 10.0
                drive(game, 1.0)
                self.assertAlmostEqual(enemy.x, center[0], places=4)
                self.assertEqual(hits, [] if dodge else [("borer", enemy.damage)])

    def test_ravager_cone_sweep_hits_front_and_misses_behind(self):
        with patch.object(lg, "steel", object()):
            for behind in (False, True):
                game, enemy, hits = arena("ravager")
                drive(game, 0.5)
                self.assertEqual(enemy.miniboss_special, "ravager")
                polygon = miniboss_attacks.warning_polygons(enemy)[0]
                self.assertGreater(len(polygon), 10)
                if behind:
                    game.player.x, game.player.y = 6.0, 10.0
                drive(game, 1.0)
                self.assertEqual(hits, [] if behind else [("ravager", enemy.damage)])

    def test_sentinel_ring_of_shots_has_clear_dodgeable_gaps(self):
        with patch.object(lg, "steel", object()):
            for gap in (False, True):
                game, enemy, hits = arena("sentinel")
                drive(game, 0.5)
                self.assertEqual(enemy.miniboss_special, "sentinel")
                self.assertEqual(len(miniboss_attacks.warning_polygons(enemy)), 6)
                if gap:
                    base = math.atan2(game.player.y - enemy.y, game.player.x - enemy.x) - math.pi / 2
                    angle = base + STEEL_MINIBOSS_RING_GAPS[0] * 2 * math.pi / STEEL_MINIBOSS_RING_RAYS
                    game.player.x = enemy.special_center[0] + math.cos(angle) * 2.0
                    game.player.y = enemy.special_center[1] + math.sin(angle) * 2.0
                drive(game, 1.0)
                self.assertEqual(hits, [] if gap else [("sentinel", enemy.damage)])

    def test_special_attacks_are_steel_gated(self):
        with patch.object(lg, "steel", None):
            for kind in STEEL_MINIBOSS_KINDS:
                with self.subTest(kind=kind):
                    game, enemy, _ = arena(kind)
                    drive(game, 2.0)
                    self.assertIsNone(getattr(enemy, "miniboss_special", None))
                    self.assertFalse(hasattr(enemy, "special_ready_at"))


if __name__ == "__main__":
    unittest.main()
