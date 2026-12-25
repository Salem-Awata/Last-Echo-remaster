import os
import random
import unittest
from unittest.mock import patch

import last_echo_game as lg
from last_echo.constants import (
    ENEMY_COUNT_BASE, ENEMY_SPEED_SCALE, LATE_COUNT_CAP,
    LATE_ELITE_CHANCE_CAP, LATE_SPEED_CAP, LATE_WAVE_START,
    late_elite_chance, late_wave_count, wave_scaling,
)

WAVES = (16, 20, 30, 40, 50, 75)


def raw_speed(enemy, wave):
    speed = wave_scaling(wave)["speed"]
    speed *= ENEMY_SPEED_SCALE[enemy.kind] * (1.45 if enemy.elite else 1)
    if enemy.kind == "phantom":
        speed *= 1.55
    return speed


class LateWaveScalingTests(unittest.TestCase):
    def test_constants_and_helper_curves(self):
        self.assertEqual(LATE_WAVE_START, 16)
        self.assertEqual(LATE_SPEED_CAP, 3.0)
        self.assertGreater(LATE_COUNT_CAP, ENEMY_COUNT_BASE + 15)
        counts = [late_wave_count(w) for w in WAVES]
        chances = [late_elite_chance(w) for w in WAVES]
        self.assertEqual(counts, sorted(counts))
        self.assertTrue(all(c <= LATE_COUNT_CAP for c in counts))
        self.assertEqual(chances, sorted(chances))
        self.assertTrue(all(0 < c <= LATE_ELITE_CHANCE_CAP for c in chances))
        self.assertEqual(late_wave_count(LATE_WAVE_START - 1),
                         ENEMY_COUNT_BASE + LATE_WAVE_START - 1)
        self.assertEqual(late_elite_chance(LATE_WAVE_START - 1), 0.0)

    def test_steel_count_and_speed_cap(self):
        with patch.object(lg, "steel", object()):
            for wave in WAVES:
                game = lg.Game(42, wave=wave)
                with self.subTest(wave=wave):
                    self.assertEqual(len(game.enemies), late_wave_count(wave))
                    self.assertTrue(game.enemies)
                    for enemy in game.enemies:
                        self.assertLessEqual(enemy.speed, LATE_SPEED_CAP)
                        self.assertEqual(enemy.base_speed, enemy.speed)
                        self.assertAlmostEqual(enemy.speed,
                                               min(LATE_SPEED_CAP, raw_speed(enemy, wave)))
                    if wave >= 20:
                        self.assertTrue(any(raw_speed(e, wave) > LATE_SPEED_CAP
                                            for e in game.enemies))

    def test_steel_rising_elite_chance(self):
        with patch.object(lg, "steel", object()), \
             patch.object(random.Random, "random", return_value=0.2):
            elites = []
            for wave in WAVES:
                game = lg.Game(42, wave=wave)
                elites.append(sum(1 for e in game.enemies if e.elite))
            self.assertEqual(elites[0], 1)
            self.assertEqual(elites, sorted(elites))
            self.assertGreater(elites[-1], elites[0])

    def test_flag_off_shares_wave_scaling_without_steel_cap(self):
        with patch.object(lg, "steel", None):
            for wave in WAVES:
                game = lg.Game(42, wave=wave)
                with self.subTest(wave=wave):
                    self.assertEqual(len(game.enemies), late_wave_count(wave))
                    self.assertEqual(sum(1 for e in game.enemies if e.elite), 1)
                    for enemy in game.enemies:
                        self.assertAlmostEqual(enemy.speed, raw_speed(enemy, wave))

    def test_env_start_wave_only_with_steel(self):
        cases = [
            ({"LAST_ECHO_ART": "steel", "LAST_ECHO_START_WAVE": "40"}, 40),
            ({"LAST_ECHO_ART": "off", "LAST_ECHO_START_WAVE": "40"}, None),
            ({"LAST_ECHO_ART": "steel"}, None),
            ({"LAST_ECHO_ART": "steel", "LAST_ECHO_START_WAVE": "abc"}, None),
            ({"LAST_ECHO_ART": "steel", "LAST_ECHO_START_WAVE": "0"}, None),
            ({"LAST_ECHO_ART": "steel", "LAST_ECHO_START_WAVE": "-3"}, None),
        ]
        for env, expected in cases:
            with self.subTest(env=env), patch.dict(os.environ, env, clear=True):
                self.assertEqual(lg.env_start_wave(), expected)
