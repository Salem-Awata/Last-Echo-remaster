"""The audit of the reported art errors and the four simulated fights."""
import unittest
from unittest.mock import patch

import pygame

import last_echo_game as lg
from tests.test_weapon_lab import LabCase
from tools import art_audit as audit, combat_bench as bench


def mask(*rows):
    result = pygame.Mask((len(rows[0]), len(rows)))
    for y, row in enumerate(rows):
        for x, cell in enumerate(row):
            result.set_at((x, y), cell == "#")
    return result


class AuditTests(LabCase):
    def test_torn_pieces_are_counted(self):
        before = mask("#####.#", ".......", "##.....")
        self.assertEqual(audit.torn(before, before), (0, 0, 0))
        after = mask("##.#...", ".......", "##.....")
        self.assertEqual(audit.torn(before, after), (1, 1, 1))

    def test_held_lance_on_the_line(self):
        study = audit.line_study()
        # The sword's sheet stands in here. It has rows of its own for these four only.
        for name in ("right", "down", "left", "up"):
            self.assertLessEqual(study[name]["after"]["side"], .02, name)
        self.assertGreater(study["up"]["before"]["side"], .4)
        self.assertEqual(study["up"]["move"][1], 0)
        # The study changes one picture and nothing afterwards.
        plain = audit.report.drawn("rail_lance", "up", "contact")[1]
        self.assertEqual(plain, audit.report.drawn("rail_lance", "up", "contact")[1])

    def test_almost_the_next_direction(self):
        outside, every = audit.half_angle("capacitor", lg.steel, "cut_1")
        self.assertTrue(0 < outside < every)


class BenchTests(LabCase):
    def test_fights_end_and_repeat(self):
        for fight, enemies in bench.FIGHTS.items():
            first = bench.play(fight, "capacitor", 1)
            self.assertTrue(first["cleared"], fight)
            self.assertEqual(first, bench.play(fight, "capacitor", 1))
            self.assertLessEqual(first["best_chain"], len(enemies))
            self.assertGreaterEqual(first["swings"]*first["hits_per_swing"], len(enemies))

    def test_the_shield_only_blocks_while_closed(self):
        game = bench.BenchGame("corridor", "capacitor", 0)
        shield = game.enemies[0]
        for clock, blocked in ((.5, True), (2.5, False)):
            game.clock, game.player.special, game.player.swing = clock, False, "Attack1"
            game.update_enemies(0)
            game.player.attack_direction, game.player.swing_reach = (1, 0), 2
            game.player.slash_hits.clear()
            before = shield.health
            game.apply_player_slash()
            self.assertEqual(shield.health == before, blocked, clock)

    def test_a_fight_that_is_never_won_is_reported(self):
        with patch.object(bench, "LIMIT", 0):
            self.assertFalse(bench.play("ring", "capacitor", 0)["cleared"])


if __name__ == "__main__":
    unittest.main()
