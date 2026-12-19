import unittest

from last_echo_game import Game, make_generator_config
from last_echo.mapgen import MapGenerator, MapValidator, rooms_for_wave
from last_echo.templates import template_for_wave


class StepZeroTests(unittest.TestCase):
    def test_wave_one_has_one_small_room(self):
        for seed in range(8):
            game = Game(seed)
            self.assertEqual(len(game.rooms), 1)
            room = game.rooms[0]
            self.assertLessEqual(room.w, 14)
            self.assertLessEqual(room.h, 10)
            self.assertTrue(room.contains(game.player.x, game.player.y))
            self.assertEqual(len(game.enemies), 3)
            for enemy in game.enemies:
                self.assertTrue(room.contains(enemy.x, enemy.y))
                self.assertTrue(game.grid.is_traversable(int(enemy.x), int(enemy.y)))
                distance = abs(enemy.x - game.player.x) + abs(enemy.y - game.player.y)
                self.assertGreaterEqual(distance, 8)

    def test_counts_and_connectivity(self):
        for wave in (1, 2, 5, 10, 14, 15):
            for seed in (0, 7, 42):
                with self.subTest(wave=wave, seed=seed):
                    generated = MapGenerator(make_generator_config(wave)).generate(seed)
                    self.assertEqual(len(generated.rooms), rooms_for_wave(wave))
                    self.assertEqual(MapValidator(generated.grid, generated.rooms,
                                                  generated.spawn).validate(), [])

    def test_seed_repeatability(self):
        first = MapGenerator(make_generator_config(5)).generate(12345)
        second = MapGenerator(make_generator_config(5)).generate(12345)
        self.assertEqual(first.grid.cells, second.grid.cells)
        self.assertEqual(first.grid.flags, second.grid.flags)
        self.assertEqual(first.spawn, second.spawn)

    def test_boss_template_every_fifth_wave(self):
        for wave in (5, 10, 15, 20, 25, 30):
            self.assertEqual(template_for_wave(wave, "boss"), "boss")
            self.assertIsNone(template_for_wave(wave, "arena"))
        self.assertEqual(template_for_wave(6, "arena"), "reactor")


if __name__ == "__main__":
    unittest.main()
