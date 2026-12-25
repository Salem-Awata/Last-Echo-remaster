import unittest
from unittest.mock import Mock, patch

import last_echo_game as lg
from last_echo.constants import (
    COIN_VALUE, SHOP_PRICES, STEEL_WORLD_DROP_RATE,
    late_wave_count, steel_kill_coin_drops, steel_kill_drop_rate,
    steel_reroll_price, steel_shop_price,
)
from last_echo.rewards import Rewards, shop_choices


class SteelEconomyTests(unittest.TestCase):
    def test_late_kill_coin_drops_stay_at_floor_then_rise_with_enemy_count(self):
        self.assertEqual([steel_kill_coin_drops(wave) for wave in range(1, 6)],
                         [late_wave_count(wave) for wave in range(1, 6)])
        drops = [steel_kill_coin_drops(wave) for wave in range(6, 31)]
        self.assertEqual(drops[0], 8)
        self.assertEqual(drops[-1], 10)
        self.assertTrue(all(a <= b for a, b in zip(drops, drops[1:])))
        self.assertTrue(all(8 <= count <= late_wave_count(wave)
                            for wave, count in zip(range(6, 31), drops)))
        self.assertEqual(steel_kill_coin_drops(6), 8)
        self.assertEqual(steel_kill_coin_drops(15), 8)
        self.assertEqual(steel_kill_coin_drops(20), 8)
        self.assertEqual(steel_kill_coin_drops(30), 10)
        self.assertGreater(steel_kill_coin_drops(30) * COIN_VALUE,
                           steel_kill_coin_drops(6) * COIN_VALUE)
        self.assertEqual(steel_kill_drop_rate(5), 1.0)
        self.assertLess(steel_kill_drop_rate(30), steel_kill_drop_rate(6))

    def test_rewards_scale_kill_drops_and_bonuses_only_under_steel(self):
        rewards = Rewards()
        rewards.configure_wave(30, steel=True)
        self.assertAlmostEqual(rewards.kill_drop_rate, steel_kill_drop_rate(30))
        for _ in range(late_wave_count(30)):
            rewards.kill_drop(5.0, 5.0)
        self.assertEqual(len(rewards.drops), steel_kill_coin_drops(30))

        rewards = Rewards()
        rewards.configure_wave(30, steel=True)
        for _ in range(late_wave_count(30)):
            rewards.bonus_coins(2)
        self.assertEqual(rewards.coins, 20)

        legacy = Rewards()
        legacy.configure_wave(30, steel=False)
        for _ in range(3):
            legacy.kill_drop(5.0, 5.0)
        legacy.bonus_coins(2)
        self.assertEqual(len(legacy.drops), 3)
        self.assertEqual(legacy.coins, 2)

    def test_game_spawn_configures_rewards_for_current_mode(self):
        with patch.object(lg, "steel", object()):
            game = lg.Game(42, wave=10)
        self.assertAlmostEqual(game.rewards.kill_drop_rate, steel_kill_drop_rate(10))
        self.assertAlmostEqual(game.rewards.bonus_multiplier, steel_kill_drop_rate(10))
        with patch.object(lg, "steel", None):
            game = lg.Game(42, wave=10)
        self.assertEqual(game.rewards.kill_drop_rate, 1.0)
        self.assertEqual(game.rewards.bonus_multiplier, 1.0)

    def test_world_drops_scale_only_under_steel(self):
        rewards = Rewards()
        rewards.configure_wave(10, steel=True)
        self.assertAlmostEqual(rewards.world_drop_rate, STEEL_WORLD_DROP_RATE)
        for _ in range(5):
            rewards.world_drop(1, 1)
        self.assertEqual(len(rewards.drops), int(5 * STEEL_WORLD_DROP_RATE + 1e-9))

        legacy = Rewards()
        legacy.configure_wave(10, steel=False)
        self.assertEqual(legacy.world_drop_rate, 1.0)
        for _ in range(5):
            legacy.world_drop(1, 1)
        self.assertEqual(len(legacy.drops), 5)

        with patch.object(lg, "steel", object()):
            game = lg.Game(1, wave=6)
        with patch.object(lg, "steel", None):
            plain = lg.Game(1, wave=6)
        treasure = sum(room.room_type == "treasure" for room in plain.rooms)
        self.assertEqual(len(game.rewards.drops),
                         int(treasure * STEEL_WORLD_DROP_RATE + 1e-9))
        self.assertEqual(len(plain.rewards.drops), treasure)

    def test_steel_shop_prices_rise_with_wave_and_purchases(self):
        self.assertEqual(steel_shop_price(0, 1, 0), 30)
        self.assertGreater(steel_shop_price(0, 10, 0), steel_shop_price(0, 1, 0))
        self.assertGreater(steel_shop_price(0, 10, 1), steel_shop_price(0, 10, 0))
        self.assertGreater(steel_shop_price(0, 10, 10), steel_shop_price(0, 10, 1))
        self.assertGreater(steel_shop_price(4, 10, 2), steel_shop_price(4, 10, 0))
        self.assertGreater(steel_shop_price(3, 10), steel_shop_price(3, 1))
        self.assertEqual(steel_shop_price(5, 10), 0)

        with patch.object(lg, "steel", object()):
            game = lg.Game(42, wave=5)
            game.state = "shop"
            game.shop_options = ["Edge", "Guard", "Phoenix"]
            game.shop_bought = False
            game.rewards.coins = 10000
            first = game.shop_price(0)
            self.assertEqual(first, steel_shop_price(0, 5, 0))
            self.assertTrue(game.buy_shop_option(0))
            self.assertEqual(game.rewards.coins, 10000 - first)
            self.assertEqual(game.shop_purchases, 1)
            self.assertFalse(game.buy_shop_option(1))

            game.shop_bought = False
            second = game.shop_price(1)
            self.assertGreater(second, steel_shop_price(1, 5, 0))
            self.assertTrue(game.buy_shop_option(1))
            self.assertEqual(game.shop_purchases, 2)
            self.assertEqual(game.shop_price(5), 0)
            game.wave = 10
            self.assertEqual(game.shop_price(0), steel_shop_price(0, 10, 2))

    def test_steel_reroll_price_scales_with_wave_and_shop_round(self):
        with patch.object(lg, "steel", object()):
            game = lg.Game(42, wave=10)
            game.state = "shop"
            game.shop_options = shop_choices(42, 10)
            game.shop_bought = False
            game.rewards.coins = 1000
            first = game.reroll_price()
            self.assertEqual(first, steel_reroll_price(10, 0))
            self.assertTrue(game.reroll_shop())
            self.assertEqual(game.rewards.coins, 1000 - first)
            self.assertEqual(game.shop_round, 1)
            self.assertEqual(game.shop_options, shop_choices(42, 10 + 100))
            second = game.reroll_price()
            self.assertEqual(second, steel_reroll_price(10, 1))
            self.assertGreater(second, first)
            self.assertTrue(game.reroll_shop())
            self.assertEqual(game.rewards.coins, 1000 - first - second)
            self.assertEqual(game.shop_round, 2)
            game.wave = 20
            self.assertGreater(game.reroll_price(), second)
            game.shop_bought = True
            coins = game.rewards.coins
            self.assertFalse(game.reroll_shop())
            self.assertEqual(game.rewards.coins, coins)

    def test_steel_overclock_uses_scaled_price_and_counts_purchase(self):
        with patch.object(lg, "steel", object()):
            game = lg.Game(42, wave=10)
            game.state = "shop"
            game.shop_options = shop_choices(42, 10)
            game.rewards.coins = 10000
            first = game.shop_price(4)
            self.assertEqual(first, steel_shop_price(4, 10, 0))
            lg.purchase(game, 4, Mock())
            self.assertTrue(game.boost)
            self.assertEqual(game.rewards.coins, 10000 - first)
            self.assertEqual(game.shop_purchases, 1)
            game.boost = False
            second = game.shop_price(4)
            self.assertGreater(second, first)
            lg.purchase(game, 4, Mock())
            self.assertTrue(game.boost)
            self.assertEqual(game.rewards.coins, 10000 - first - second)
            self.assertEqual(game.shop_purchases, 2)

    def test_off_mode_shop_prices_and_reroll_are_unchanged(self):
        with patch.object(lg, "steel", None):
            game = lg.Game(42, wave=10)
            game.state = "shop"
            game.shop_options = shop_choices(42, 10)
            game.shop_bought = False
            game.rewards.coins = 1000
            self.assertEqual(game.shop_price(0),
                             round(SHOP_PRICES["ability"] * (1 + 0.15 * 9)))
            self.assertEqual(game.shop_price(3), SHOP_PRICES["heal"])
            self.assertEqual(game.shop_price(4), 20)
            self.assertEqual(game.reroll_price(), 5)
            self.assertTrue(game.reroll_shop())
            self.assertEqual(game.rewards.coins, 995)
            self.assertTrue(game.reroll_shop())
            self.assertEqual(game.rewards.coins, 990)
            game.shop_options = ["Edge", "Guard", "Phoenix"]
            self.assertTrue(game.buy_shop_option(0))
            self.assertEqual(game.shop_purchases, 0)
            other = lg.Game(42, wave=1)
            other.state = "shop"
            other.shop_options = shop_choices(42, 1)
            other.rewards.coins = 100
            lg.purchase(other, 4, Mock())
            self.assertTrue(other.boost)
            self.assertEqual(other.rewards.coins, 80)


if __name__ == "__main__":
    unittest.main()
