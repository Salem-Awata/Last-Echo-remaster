import unittest
from last_echo_game import Game
from last_echo.rewards import Rewards, shop_choices


class RewardTests(unittest.TestCase):
    def test_collection_and_purchase(self):
        game = Game(12345)
        rewards = game.rewards
        rewards.drop(game.player.x, game.player.y)
        rewards.collect(game.player)
        self.assertEqual(rewards.coins, 10)
        self.assertFalse(rewards.buy("health", game.player))
        rewards.coins = 25
        hp = game.player.max_health
        self.assertTrue(rewards.buy("health", game.player))
        self.assertEqual(game.player.max_health, hp + 15)
        self.assertEqual(rewards.coins, 0)

    def test_shop_pauses_and_continues(self):
        game = Game(12345)
        game.enemies.clear()
        game.check_wave(1/60)
        game.check_wave(4)
        self.assertEqual(game.state, "shop")
        self.assertEqual(len(game.shop_options), 3)
        self.assertEqual(game.shop_options, shop_choices(12345, 1))
        game.leave_shop()
        self.assertEqual(game.state, "playing")
