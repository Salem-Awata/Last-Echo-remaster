import unittest
from unittest.mock import Mock, patch

import last_echo_game as lg
from last_echo.constants import wave_scaling


class WholeHealthTests(unittest.TestCase):
    def test_fractional_damage_is_rounded_when_applied(self):
        with patch.object(lg, "steel", None):
            game = lg.Game(42, wave=10)
        player = game.player
        player.health = 100
        damage = wave_scaling(10)["damage"] * lg.STEEL_SUPPORT_BUFF_DAMAGE
        self.assertNotEqual(damage, round(damage))
        game.take_hit("stalker", damage)
        self.assertIsInstance(player.health, int)
        self.assertEqual(player.health, 100 - round(damage))

    def test_hit_after_armor_is_whole_and_always_at_least_one(self):
        with patch.object(lg, "steel", None):
            game = lg.Game(42, wave=1)
        player = game.player
        player.health = 100
        player.armor = 2
        game.take_hit("stalker", 8.6)
        self.assertIsInstance(player.health, int)
        self.assertEqual(player.health, 93)
        player.health = 100
        player.armor = 50
        game.take_hit("stalker", 0.2)
        self.assertIsInstance(player.health, int)
        self.assertEqual(player.health, 99)

    def test_healing_is_rounded_and_keeps_health_whole(self):
        with patch.object(lg, "steel", None):
            game = lg.Game(42, wave=3)
            player = game.player
            player.health = 50
            game.heal_player(2.6)
            self.assertIsInstance(player.health, int)
            self.assertEqual(player.health, 53)
            game.heal_player(1000)
            self.assertEqual(player.health, player.max_health)
            self.assertIsInstance(player.health, int)

            player.health = 40.4
            game.rewards.coins = 100
            self.assertTrue(game.rewards.buy("heal", player))
            self.assertIsInstance(player.health, int)
            self.assertEqual(player.health, 70)

            player.health = 50
            game.enemies = []
            game.boss_fall = 0
            game.wave_break = 0
            player.regen = 2.6
            game.check_wave(0)
            self.assertIsInstance(player.health, int)
            self.assertEqual(player.health, 53)

            player.health = 40
            game.state = "shop"
            game.shop_options = ["Heart"]
            game.shop_bought = False
            game.rewards.coins = game.shop_price(0)
            self.assertTrue(game.buy_shop_option(0))
            self.assertIsInstance(player.health, int)
            self.assertEqual(player.health, 60)

    def test_leech_heals_a_whole_amount_on_hit(self):
        with patch.object(lg, "steel", None):
            game = lg.Game(42, wave=1)
        player = game.player
        px, py = player.x, player.y
        game.enemies = [lg.Enemy(px + 0.5, py - 0.5, 1)]
        enemy = game.enemies[0]
        enemy.health = enemy.max_health = 100
        player.health = 50
        player.leech = 2.6
        aim = (px + 1, py - 1)
        game.update_player(1 / 60, (0, 0), True, aim)
        for _ in range(20):
            game.update_player(1 / 60, (0, 0), False, aim)
        self.assertLess(enemy.health, 100)
        self.assertIsInstance(player.health, int)
        self.assertEqual(player.health, 53)

    def test_health_text_is_whole_and_never_zero_while_alive(self):
        self.assertEqual(lg.health_text(42.4, 100), "42/100")
        self.assertEqual(lg.health_text(42.6, 100), "43/100")
        self.assertEqual(lg.health_text(0.4, 100), "1/100")
        self.assertEqual(lg.health_text(0, 100), "0/100")
        self.assertEqual(lg.health_text(100, 100.0), "100/100")

    def test_hud_shows_whole_player_hp_in_plain_and_steel_modes(self):
        for steel in (None, Mock()):
            with self.subTest(steel=steel is not None):
                labels = []
                with patch.object(lg, "steel", steel), \
                     patch.object(lg, "screen", Mock()), \
                     patch.object(lg, "panel"), \
                     patch.object(lg, "label",
                                  side_effect=lambda text, *a, **k: labels.append(str(text))):
                    game = lg.Game(42, wave=2)
                    game.enemies = []
                    game.player.health = 42.6
                    game.player.max_health = 100
                    lg.draw_hud(game)
                self.assertIn("43/100", labels)
                self.assertFalse(any("42.6" in text for text in labels))

    def test_debug_enemy_hp_text_uses_whole_numbers(self):
        stats = wave_scaling(10)
        with patch.object(lg, "steel", None):
            game = lg.Game(42, wave=10)
        line = next(text for text in lg.debug_overlay_lines(game)
                    if "ENEMY  HP" in text)
        self.assertIn(
            f"ENEMY  HP {round(stats['health'])}  DMG {round(stats['damage'])}",
            line)
        self.assertNotIn(f"{stats['health']:.1f}", line)
        self.assertNotIn(f"{stats['damage']:.1f}", line)


if __name__ == "__main__":
    unittest.main()
