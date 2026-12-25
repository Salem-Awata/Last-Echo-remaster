import math
import unittest
from unittest.mock import patch

import last_echo_game as lg
from last_echo.constants import (
    ARCHITECT_HEALTH_SCALE, COIN_VALUE, ELITE_SPEED_MULTIPLIER,
    ENEMY_COUNT_BASE, ENEMY_DAMAGE_SCALE, ENEMY_HEALTH_SCALE,
    ENEMY_PHANTOM_SPEED_BONUS, ENEMY_SPEED_SCALE, LATE_COUNT_CAP,
    WAVE_DAMAGE_BASE, WAVE_HEALTH_BASE, WAVE_SPAWN_DELAY_BASE,
    architect_health_scale, enemy_health_for_wave, late_wave_count,
    wave_scaling,
)
from last_echo.rewards import Rewards


class WaveScalingTests(unittest.TestCase):
    def test_one_formula_growth_and_caps(self):
        one = wave_scaling(1)
        self.assertEqual(one["health"], WAVE_HEALTH_BASE)
        self.assertEqual(one["damage"], WAVE_DAMAGE_BASE)
        self.assertEqual(one["speed"], 1.5)
        self.assertEqual(one["count"], ENEMY_COUNT_BASE + 1)
        self.assertEqual(one["spawn_delay"], WAVE_SPAWN_DELAY_BASE)
        for key in ("health_multiplier", "damage_multiplier",
                    "speed_multiplier", "spawn_delay_multiplier"):
            self.assertEqual(one[key], 1.0)

        two = wave_scaling(2)
        self.assertAlmostEqual(two["health"], one["health"] * 1.08)
        self.assertAlmostEqual(two["damage"], one["damage"] * 1.04)
        self.assertAlmostEqual(two["speed"], one["speed"] * 1.01)
        self.assertAlmostEqual(two["spawn_delay"], one["spawn_delay"] * .97)
        self.assertEqual(two["count"], one["count"] + 1)

        capped = wave_scaling(26)
        self.assertEqual(capped["speed_multiplier"], 1.25)
        self.assertEqual(capped["spawn_delay_multiplier"], .25)
        self.assertEqual(wave_scaling(80)["speed_multiplier"], 1.25)
        self.assertEqual(wave_scaling(80)["spawn_delay_multiplier"], .25)
        self.assertEqual(wave_scaling(38)["count"], LATE_COUNT_CAP)
        self.assertEqual(wave_scaling(80)["count"], LATE_COUNT_CAP)

        self.assertEqual(enemy_health_for_wave(7), wave_scaling(7)["health"])
        self.assertEqual(late_wave_count(12), wave_scaling(12)["count"])
        self.assertEqual(late_wave_count(75), wave_scaling(75)["count"])

    def test_enemy_constructor_reads_wave_scaling(self):
        stats = wave_scaling(7)
        enemy = lg.Enemy(0, 0, 7)
        self.assertEqual(enemy.max_health, stats["health"])
        self.assertEqual(enemy.health, stats["health"])
        self.assertEqual(enemy.damage, stats["damage"])
        self.assertEqual(enemy.speed, stats["speed"])
        self.assertEqual(enemy.base_speed, stats["speed"])
        self.assertEqual(enemy.spawn_delay, stats["spawn_delay"])
        self.assertEqual(enemy.spawn_timer, 0.0)

    def test_game_spawn_uses_stats_and_stages_delays(self):
        with patch.object(lg, "steel", None):
            game = lg.Game(42, wave=7)
        stats = wave_scaling(7)
        self.assertEqual(len(game.enemies), stats["count"])
        self.assertEqual([enemy.spawn_timer for enemy in game.enemies],
                         [index * stats["spawn_delay"]
                          for index in range(stats["count"])])
        self.assertEqual(len(game.active_enemies), 1)
        for enemy in game.enemies:
            self.assertEqual(enemy.spawn_delay, stats["spawn_delay"])
            self.assertAlmostEqual(enemy.damage,
                                   stats["damage"] * ENEMY_DAMAGE_SCALE.get(enemy.kind, 1.0))
            self.assertAlmostEqual(enemy.max_health,
                                   stats["health"] * ENEMY_HEALTH_SCALE.get(enemy.kind, 1.0))
            expected_speed = stats["speed"] * ENEMY_SPEED_SCALE[enemy.kind]
            expected_speed *= ELITE_SPEED_MULTIPLIER if enemy.elite else 1.0
            if enemy.kind == "phantom":
                expected_speed *= ENEMY_PHANTOM_SPEED_BONUS
            self.assertAlmostEqual(enemy.speed, expected_speed)
            self.assertEqual(enemy.base_speed, enemy.speed)

    def test_pending_spawns_wait_and_block_wave_clear(self):
        with patch.object(lg, "steel", None):
            game = lg.Game(42, wave=3)
            delay = wave_scaling(3)["spawn_delay"]
            total = len(game.enemies)
            self.assertEqual(len(game.active_enemies), 1)
            game.enemies.remove(game.active_enemies[0])
            self.assertEqual(game.active_enemies, [])
            game.check_wave(0.016)
            self.assertEqual(game.state, "playing")
            self.assertEqual(game.wave_break, 0.0)
            game.update_spawns(delay - .01)
            self.assertEqual(game.active_enemies, [])
            game.update_spawns(.02)
            self.assertEqual(len(game.active_enemies), 1)
            for _ in range(total):
                game.update_spawns(delay)
            self.assertEqual(len(game.active_enemies), total - 1)
            self.assertEqual(len(game.enemies), total - 1)
            self.assertTrue(all(enemy.spawn_timer == 0.0 for enemy in game.enemies))

    def test_kind_and_architect_modifiers(self):
        with patch.object(lg, "steel", None):
            game = lg.Game(42, wave=10)
            stats = wave_scaling(10)
            stalker = game.make_enemy(0, 0, "stalker")
            self.assertEqual(stalker.max_health, stats["health"])
            self.assertEqual(stalker.damage, stats["damage"])
            self.assertEqual(stalker.speed, stats["speed"])
            phantom = game.make_enemy(0, 0, "phantom")
            self.assertEqual(phantom.max_health, stats["health"] * .5)
            self.assertAlmostEqual(phantom.speed, stats["speed"]
                                   * ENEMY_SPEED_SCALE["phantom"]
                                   * ENEMY_PHANTOM_SPEED_BONUS)
            brute = game.make_enemy(0, 0, "brute")
            self.assertEqual(brute.max_health, stats["health"] * 1.35)
            self.assertEqual(brute.damage, stats["damage"] * 2.0)
            architect = game.make_enemy(0, 0, "architect")
            self.assertEqual(architect.max_health,
                             stats["health"] * architect_health_scale(10))
            self.assertEqual(architect.damage, stats["damage"] * 2.0)
            elite = game.make_enemy(0, 0, "stalker", elite=True)
            self.assertAlmostEqual(elite.speed, stats["speed"] * ELITE_SPEED_MULTIPLIER)
            self.assertEqual(ARCHITECT_HEALTH_SCALE[5], 2.0)

    def test_summon_and_split_use_wave_scaling(self):
        with patch.object(lg, "steel", None):
            game = lg.Game(42, wave=5)
            stats = wave_scaling(5)
            boss = game.enemies[0]
            game.enemies = [boss]
            game.traps = []
            game.summon_adds(boss, 2)
            adds = game.enemies[1:]
            self.assertEqual(len(adds), 2)
            for drone in adds:
                self.assertTrue(drone.summoned)
                self.assertEqual(drone.max_health, stats["health"])
                self.assertEqual(drone.damage, stats["damage"])
                self.assertAlmostEqual(drone.speed,
                                       stats["speed"] * ENEMY_SPEED_SCALE["drone"])
                self.assertEqual(drone.spawn_delay, stats["spawn_delay"])
                self.assertEqual(drone.spawn_timer, 0.0)

            game = lg.Game(42, wave=7)
            player = game.player
            source = game.make_enemy(player.x, player.y, "drone")
            source.attack_phase, source.phase_time, source.attack_count = "windup", .645, 0
            source.attack_facing = (0, 1)
            player.x -= 2
            game.enemies = [source]
            with patch.object(game, "walkable_at", return_value=True):
                game.update_enemies(.01)
            self.assertEqual(len(game.enemies), 2)
            child = game.enemies[1]
            split_stats = wave_scaling(7)
            self.assertTrue(child.summoned)
            self.assertEqual(child.max_health, split_stats["health"])
            self.assertEqual(child.damage, split_stats["damage"])
            self.assertAlmostEqual(child.speed,
                                   split_stats["speed"] * ENEMY_SPEED_SCALE["drone"])
            self.assertEqual(child.spawn_delay, split_stats["spawn_delay"])
            self.assertEqual(child.spawn_timer, 0.0)


class WaveFeedbackTests(unittest.TestCase):
    def test_wave_earned_coins_track_all_income_and_reset(self):
        rewards = Rewards()
        rewards.configure_wave(2)
        rewards.wave_coins = 999
        rewards.configure_wave(3)
        self.assertEqual(rewards.wave_coins, 0)
        rewards.bonus_coins(12)
        rewards.drop(0, 0)
        player = lg.Player(0, 0)
        rewards.collect(player)
        self.assertEqual(rewards.coins, 12 + COIN_VALUE)
        self.assertEqual(rewards.wave_coins, 12 + COIN_VALUE)
        self.assertTrue(rewards.buy("heal", player))
        self.assertGreaterEqual(rewards.wave_coins, 12 + COIN_VALUE)
        rewards.configure_wave(4)
        self.assertEqual(rewards.wave_coins, 0)
        self.assertGreater(rewards.coins, 0)

    def test_player_dps_uses_combo_haste_and_echo(self):
        player = lg.Player(0, 0)
        self.assertAlmostEqual(lg.player_dps(player),
                               (18 + round(18 * 1.3)) / (2 * lg.PLAYER_ATTACK_COOLDOWN))
        base = lg.player_dps(player)
        player.haste = 1.0
        self.assertAlmostEqual(lg.player_dps(player), base * 2)
        player.haste = 0
        without_echo = lg.player_dps(player)
        player.echo = 1
        self.assertGreater(lg.player_dps(player), without_echo)
        player.echo = 0
        player.finish = 1.0
        self.assertGreater(lg.player_dps(player), without_echo)
        boosted = lg.player_dps(player, boosted=True)
        self.assertGreater(boosted, lg.player_dps(player))

    def test_debug_overlay_reports_all_metrics(self):
        with patch.object(lg, "steel", None):
            game = lg.Game(42, wave=4)
        stats = wave_scaling(4)
        game.rewards.bonus_coins(5)
        game.rewards.drop(game.player.x, game.player.y)
        game.rewards.collect(game.player)
        game.enemies[0].spawn_timer = 0.0
        lines = lg.debug_overlay_lines(game, 59.94)
        text = "\n".join(lines)
        self.assertIn("59.9", text)
        self.assertIn("WAVE 4", text)
        self.assertIn("ALIVE 1", text)
        self.assertIn(f"PENDING {len(game.enemies) - 1}", text)
        self.assertIn(f"HP x{stats['health_multiplier']:.2f}", text)
        self.assertIn(f"DMG x{stats['damage_multiplier']:.2f}", text)
        self.assertIn(f"SPD x{stats['speed_multiplier']:.2f}", text)
        self.assertIn(f"SPAWN x{stats['spawn_delay_multiplier']:.2f}", text)
        self.assertIn(f"PLAYER DPS {lg.player_dps(game.player, game.boost):.1f}", text)
        self.assertIn("WAVE COINS +15", text)
        self.assertIn("DROP x1.00", text)
        self.assertIn("BONUS x1.00", text)
        self.assertIn(f"{stats['count']}", text)
        self.assertIn(f"GAP {stats['spawn_delay']:.2f}s", text)


if __name__ == "__main__":
    unittest.main()
