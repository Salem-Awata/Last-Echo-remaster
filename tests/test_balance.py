import unittest
from last_echo.constants import enemy_health_for_wave, architect_phase
from last_echo_game import Game


class BalanceTests(unittest.TestCase):
    def test_health_progression_and_boss(self):
        health = [enemy_health_for_wave(wave) for wave in range(1, 16)]
        self.assertEqual(health, sorted(health))
        for wave in (5, 10, 15):
            game = Game(42, wave=wave)
            boss = next(e for e in game.enemies if e.kind == "architect")
            self.assertGreater(boss.max_health, enemy_health_for_wave(wave))
            self.assertEqual(boss.health, boss.max_health)
            self.assertEqual(architect_phase(boss.health, boss.max_health), 1)
        self.assertEqual(architect_phase(60, 100), 2)
        self.assertEqual(architect_phase(20, 100), 3)
