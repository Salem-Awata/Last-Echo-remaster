import unittest
from last_echo.sprite_colors import biome_for_wave, BIOMES


class BiomeTests(unittest.TestCase):
    def test_wave_ranges(self):
        for wave in range(1, 16):
            expected = "cold" if wave <= 5 else "ash" if wave <= 10 else "dusk"
            self.assertEqual(biome_for_wave(wave), expected)
            self.assertIn(expected, BIOMES)
