import unittest

from last_echo.constants import FINAL_WAVE
from last_echo_game import Game, make_generator_config, menu_buttons


class VictoryTests(unittest.TestCase):
    def test_final_clear_wins_once_without_shop_or_next_wave(self):
        game = Game(42, wave=FINAL_WAVE)
        game.enemies.clear()
        game.check_wave(1 / 60)
        self.assertEqual(game.state, "won")
        self.assertEqual(game.wave, FINAL_WAVE)
        score = game.score
        game.update(1 / 60, (0, 0), False, (0, 0))
        self.assertEqual(game.score, score)
        self.assertIsNone(game.next_wave_generator)
        self.assertEqual([label for _, label in menu_buttons("win")],
                         ["RESTART", "MAIN MENU"])

    def test_wave_limit(self):
        self.assertEqual(make_generator_config(99).wave, FINAL_WAVE)
        game = Game(42, wave=99)
        self.assertEqual(game.wave, FINAL_WAVE)
        game.spawn_wave(FINAL_WAVE + 1)
        self.assertEqual(game.state, "won")
        self.assertEqual(game.wave, FINAL_WAVE)

    def test_earlier_wave_still_opens_shop(self):
        game = Game(42, wave=FINAL_WAVE - 1)
        game.enemies.clear()
        game.check_wave(1 / 60)
        game.check_wave(4)
        self.assertEqual(game.state, "shop")
