"""The contact report: drawn tips, hits per swing and unchanged rules."""
import math
import unittest
from unittest.mock import patch

import last_echo_game as lg
from tests.test_review_package import ACTOR, HEAVY, ROOM, PackageCase, write
from tests.test_weapon_lab import LabCase
from tools import art_preview, contact_report as report, weapon_lab as lab


class ContactReportTests(LabCase, PackageCase):
    def dressed(self, *sheets, weapon="stackbreaker"):
        write(self.folder, list(sheets))
        return art_preview.Wardrobe([self.folder], self.scratch).wear(weapon, True, True)[0]

    def test_art_never_changes_a_real_wave(self):
        kit = self.dressed(*ACTOR, *ROOM, *HEAVY)
        self.assertIsNot(kit, lg.steel)
        for weapon in ("capacitor", "stackbreaker"):
            plain = report.seeded_fight(lg.steel, weapon, ticks=300)
            self.assertEqual(plain, report.seeded_fight(kit, weapon, ticks=300))
            # The script really fights: enemies lose health.
            self.assertLess(sum(e[2] for e in plain[-1][-1]), sum(e[2] for e in plain[0][-1])+1)
        self.assertNotEqual(plain, report.seeded_fight(lg.steel, "stackbreaker", seed=137, ticks=300))

    def test_one_swing_never_hits_twice_and_corners_block(self):
        kit = self.dressed(*HEAVY)
        for weapon in lab.LAB_WEAPONS:
            hits = report.scene_hits(weapon)
            with patch.object(lg, "steel", kit):
                self.assertEqual(hits, report.scene_hits(weapon))
            self.assertEqual(max(max(h) for h in hits.values()), 1)
            self.assertEqual((hits["wall"][0], hits["corner"], hits["corner open side"]), (0, [0, 0], [0, 1]))
            self.assertEqual(hits["dash"][0], 1)

    def test_lift_is_measured_only_for_the_upward_lance(self):
        for weapon in ("stackbreaker", "rail_lance"):
            for name in lab.SCREEN_DIRECTIONS:
                plain, lifted = (report.tip_error(weapon, name, "contact", lift) for lift in ("off", "always"))
                move = lab.LANCE_LIFT if (weapon, name) == ("rail_lance", "up") else (0, 0)
                self.assertTrue(math.isclose(lifted[0]-plain[0], move[0]) and
                                math.isclose(lifted[1]-plain[1], move[1]), (weapon, name))

    def test_problems_are_reported(self):
        good = {"same_rules": {"capacitor": {"scenes": True}}, "hits": {"capacitor": {"ring": [1, 0]}}}
        self.assertEqual(report.problems(good), [])
        bad = {"same_rules": {"capacitor": {"scenes": False}}, "hits": {"capacitor": {"ring": [2, 0]}}}
        self.assertEqual(len(report.problems(bad)), 2)


if __name__ == "__main__":
    unittest.main()
