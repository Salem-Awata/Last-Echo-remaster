import unittest

from last_echo.constants import FINAL_WAVE
from last_echo.mapgen import MapGenerator
from last_echo_game import Game, make_generator_config, next_wave_seed


class VictoryTests(unittest.TestCase):
    """The game is endless: clearing any wave leads to a shop and the next wave."""

    def clear_to_shop(self, wave):
        game = Game(42, wave=wave)
        game.enemies.clear()
        game.boss_fall = 0
        game.check_wave(1 / 60)
        self.assertEqual(game.state, "playing")
        game.check_wave(4)
        return game

    def test_no_final_wave(self):
        self.assertIsNone(FINAL_WAVE)

    def test_old_final_wave_continues_to_next_wave(self):
        game = self.clear_to_shop(15)
        self.assertEqual(game.state, "shop")
        score = game.score
        game.leave_shop()
        game.next_wave_generator = MapGenerator(make_generator_config(16)).generate(
            next_wave_seed(42, 16))
        game.check_wave(0.1)
        self.assertEqual((game.state, game.wave), ("playing", 16))
        self.assertTrue(game.enemies)
        self.assertEqual(game.score, score)
        self.assertIsNone(game.next_wave_generator)

    def test_high_wave_start_is_not_capped(self):
        self.assertEqual(make_generator_config(99).wave, 99)
        game = Game(42, wave=99)
        self.assertEqual((game.state, game.wave), ("playing", 99))
        self.assertTrue(game.enemies)
        game.spawn_wave(100)
        self.assertEqual((game.state, game.wave), ("playing", 100))

    def test_every_wave_opens_shop(self):
        for wave in (1, 14, 20, 99):
            with self.subTest(wave=wave):
                self.assertEqual(self.clear_to_shop(wave).state, "shop")
