import unittest
from last_echo_game import Game, make_generator_config, next_wave_seed
from last_echo.mapgen import MapGenerator


class TransitionTests(unittest.TestCase):
    def test_waits_for_next_map_after_shop(self):
        game = Game(42)
        game.enemies.clear()
        game.check_wave(1/60)
        game.check_wave(4)
        game.leave_shop()
        game.check_wave(0.1)
        self.assertEqual(game.wave, 1)
        game.next_wave_generator = MapGenerator(make_generator_config(2)).generate(
            next_wave_seed(42, 2))
        game.check_wave(0.1)
        self.assertEqual(game.wave, 2)
        self.assertEqual(len(game.rooms), 2)
