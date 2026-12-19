import unittest
from last_echo.constants import DASH_COOLDOWN, DASH_DURATION
from last_echo_game import Game


class DashTests(unittest.TestCase):
    def test_dash_and_cooldown(self):
        game = Game(12345)
        player = game.player
        start = (player.x, player.y)
        game.update_player(1/60, (0.5, -0.5), False, (player.x, player.y), True)
        self.assertNotEqual(start, (player.x, player.y))
        self.assertGreater(player.dash_time, 0)
        self.assertLessEqual(player.dash_time, DASH_DURATION)
        self.assertGreater(player.dash_cooldown, 0)
        for _ in range(12):
            game.update_player(1/60, (0, 0), False, (player.x, player.y))
        self.assertEqual(player.dash_time, 0)
        self.assertLess(player.dash_cooldown, DASH_COOLDOWN)
        before = player.dash_cooldown
        game.update_player(1/60, (0.5, -0.5), False, (player.x, player.y), True)
        self.assertLess(player.dash_cooldown, before)
        self.assertEqual(player.dash_time, 0)
