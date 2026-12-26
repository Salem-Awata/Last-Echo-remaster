import math
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import last_echo_game as lg
from last_echo import steel_tactics
from last_echo.assets_config import ACTORS
from last_echo.constants import (
    STEEL_MIN_RECOVERY, STEEL_MIN_WINDUP, STEEL_WAVE_START, steel_attack_group,
)
from last_echo.mapgen import MapGrid, ROOM
from last_echo.npc_states import ATTACK_PROFILES, update_attack_state


def make_arena(wave, positions, kind="stalker", vel=(0.0, 0.0), elite=False):
    game = lg.Game(42, wave)
    game.grid = MapGrid(20, 20, ROOM)
    game.player.x, game.player.y = 10.0, 10.0
    game.player.vel = list(vel)
    game.take_hit = lambda *args: None
    game.enemies = []
    for x, y in positions:
        enemy = lg.Enemy(x, y, wave)
        enemy.kind = enemy.skin = kind
        enemy.radius = ACTORS[kind][2]
        enemy.attack_phase = "ready"
        enemy.phase_time = 0.0
        enemy.attack_count = 0
        enemy.elite = elite
        game.enemies.append(enemy)
    return game


class SteelTacticsTests(unittest.TestCase):
    def test_profiles_are_steel_wave_gated_and_keep_warning_floor(self):
        self.assertEqual(STEEL_WAVE_START, 6)
        self.assertEqual(STEEL_MIN_WINDUP, 0.35)
        for kind, base in ATTACK_PROFILES.items():
            with self.subTest(kind=kind):
                self.assertEqual(steel_tactics.attack_profile(kind, 5), base)
                early = steel_tactics.attack_profile(kind, 6)
                late = steel_tactics.attack_profile(kind, 30)
                self.assertGreaterEqual(early[0], STEEL_MIN_WINDUP)
                self.assertGreaterEqual(late[0], STEEL_MIN_WINDUP)
                self.assertEqual(early[1], base[1])
                self.assertEqual(late[1], base[1])
                self.assertEqual(early[3], base[3])
                self.assertEqual(late[3], base[3])
                self.assertGreaterEqual(late[2], STEEL_MIN_RECOVERY)
                self.assertLessEqual(late[2], base[2])
                if base[0] > STEEL_MIN_WINDUP:
                    self.assertLessEqual(early[0], base[0])
                    self.assertLessEqual(late[0], early[0])
                self.assertLessEqual(late[2], early[2])

        enemy = SimpleNamespace(kind="sentinel")
        profile = (0.40, 0.20, 0.30, 1.38)
        self.assertFalse(update_attack_state(enemy, 1.38, 0.01, True, profile))
        self.assertFalse(update_attack_state(enemy, 1.38, 0.20, True, profile))
        self.assertTrue(update_attack_state(enemy, 1.38, 0.20, True, profile))
        self.assertEqual(enemy.attack_phase, "attack")

    def test_attack_group_grows_with_wave_and_caps(self):
        groups = [steel_attack_group(wave) for wave in (6, 8, 9, 12, 14, 15, 30)]
        self.assertEqual(groups, [2, 2, 3, 4, 4, 5, 5])

    def test_melee_prediction_and_surround_positions(self):
        game = make_arena(10, [(8.0, 10.0), (12.0, 10.0)], vel=(4.0, 0.0))
        profile = steel_tactics.attack_profile("stalker", 10)
        lead = 4.0 * profile[0] * steel_tactics.predict_lead_factor(10)
        target = steel_tactics.predicted_target(
            game.grid, game.enemies[0], game.player, profile[0], 10)
        self.assertAlmostEqual(target[0], 10.0 + lead, places=5)
        self.assertAlmostEqual(target[1], 10.0, places=5)
        game.player.vel = [0.0, 0.0]
        self.assertEqual(steel_tactics.predicted_target(
            game.grid, game.enemies[0], game.player, profile[0], 10), (10.0, 10.0))

        game.player.vel = [4.0, 0.0]
        goals = steel_tactics.assign_surround(game.grid, game.enemies, game.player)
        self.assertEqual(len(goals), 2)
        xs = sorted(goal[0] for goal in goals.values())
        self.assertGreater(xs[1], 12.0)
        self.assertAlmostEqual(goals[game.enemies[0]][1], 10.0, places=6)
        self.assertAlmostEqual(goals[game.enemies[1]][1], 10.0, places=6)
        self.assertNotEqual(goals[game.enemies[0]], goals[game.enemies[1]])

    def test_prediction_avoids_walls_and_keeps_clear_view(self):
        game = make_arena(10, [(9.0, 10.0)], vel=(0.0, 4.0))
        game.grid = MapGrid(20, 20, ROOM)
        game.grid.cells[11][10] = 0
        profile = steel_tactics.attack_profile("stalker", 10)
        target = steel_tactics.predicted_target(
            game.grid, game.enemies[0], game.player, profile[0], 10)
        self.assertTrue(game.grid.is_traversable(round(target[0]), round(target[1])))
        self.assertLess(target[1], 11.0)
        self.assertGreater(target[1], 10.0)
        self.assertTrue(lg.clear_view(game.grid, 9.0, 10.0, target[0], target[1]))

    def test_game_windup_predicts_melee_and_records_warning(self):
        game = make_arena(10, [(9.5, 10.0)], vel=(0.0, 4.0))
        profile = steel_tactics.attack_profile("stalker", 10)
        with patch.object(lg, "steel", object()):
            game.update_enemies(1 / 60)
        enemy = game.enemies[0]
        self.assertEqual(enemy.attack_phase, "windup")
        self.assertEqual(enemy.windup_duration, profile[0])
        self.assertGreaterEqual(enemy.windup_duration, STEEL_MIN_WINDUP)
        expected = steel_tactics.predicted_target(
            game.grid, enemy, game.player, profile[0], 10)
        self.assertEqual(enemy.target, expected)
        self.assertGreater(enemy.target[1], 10.0)
        self.assertGreater(enemy.attack_facing[1], 0.0)

    def test_off_mode_melee_does_not_predict_or_record_steel_warning(self):
        game = make_arena(10, [(9.5, 10.0)], vel=(0.0, 4.0))
        with patch.object(lg, "steel", None):
            game.update_enemies(1 / 60)
        enemy = game.enemies[0]
        self.assertEqual(enemy.attack_phase, "windup")
        self.assertFalse(hasattr(enemy, "windup_duration"))
        self.assertAlmostEqual(enemy.attack_facing[1], 0.0, places=6)

    def test_coordinated_group_caps_concurrent_attacks_and_rotates(self):
        game = make_arena(6, [(10.6, 10.0), (9.4, 10.0), (10.0, 9.4), (10.0, 10.6)])
        group = steel_attack_group(6)
        self.assertEqual(group, 2)
        with patch.object(lg, "steel", object()):
            game.update_enemies(1 / 60)
            active = [enemy for enemy in game.enemies
                      if enemy.attack_phase in ("windup", "attack")]
            waiting = [enemy for enemy in game.enemies if enemy.attack_phase == "ready"]
            self.assertEqual(len(active), group)
            self.assertEqual(len(waiting), 2)
            self.assertTrue(all(enemy.action == "cutoff" for enemy in waiting))
            self.assertEqual(len({enemy.goal for enemy in waiting}), 2)
            self.assertTrue(all(enemy.goal != (10, 10) for enemy in waiting))
            peak = len(active)
            for _ in range(150):
                game.update_enemies(1 / 60)
                active = [enemy for enemy in game.enemies
                          if enemy.attack_phase in ("windup", "attack")]
                peak = max(peak, len(active))
                self.assertLessEqual(len(active), group)
            self.assertLessEqual(peak, group)
            self.assertTrue(all(enemy.attack_count >= 1 for enemy in game.enemies))

    def test_steel_borer_still_tunnels_during_shortened_windup(self):
        game = make_arena(30, [(11.5, 10.0)], kind="borer")
        with patch.object(lg, "steel", object()):
            game.update_enemies(1 / 60)
            enemy = game.enemies[0]
            self.assertEqual(enemy.attack_phase, "windup")
            self.assertLess(enemy.windup_duration,
                            ATTACK_PROFILES["borer"][0] - 0.47)
            start = enemy.x
            for _ in range(45):
                game.update_enemies(1 / 60)
            self.assertLess(enemy.x, start - 0.5)
            self.assertLess(abs(enemy.x - 10.36), 0.15)

    def test_ranger_stays_on_legacy_aim_until_late_steel(self):
        game = make_arena(15, [(13.0, 10.0)], kind="ranger", vel=(0.0, 4.0))
        with patch.object(lg, "steel", object()):
            game.update_enemies(1 / 60)
        enemy = game.enemies[0]
        self.assertEqual(enemy.attack_phase, "windup")
        self.assertFalse(hasattr(enemy, "late_shot_dirs"))
        self.assertAlmostEqual(enemy.attack_facing[1], 0.0, places=6)
        self.assertGreaterEqual(enemy.windup_duration, STEEL_MIN_WINDUP)

    def test_elite_ram_late_charge_keeps_predicted_facing(self):
        game = make_arena(20, [(8.0, 10.0)], kind="ram", vel=(0.0, 4.0), elite=True)
        with patch.object(lg, "steel", object()):
            game.update_enemies(1 / 60)
        enemy = game.enemies[0]
        self.assertEqual(enemy.attack_phase, "windup")
        self.assertGreater(enemy.target[1], 10.0)
        self.assertGreater(enemy.attack_facing[1], 0.0)
        self.assertTrue(math.isclose(
            enemy.windup_duration, steel_tactics.attack_profile("ram", 20)[0]))


if __name__ == "__main__":
    unittest.main()
