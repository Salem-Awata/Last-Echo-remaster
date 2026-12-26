"""The art comparison and the lance lift that leaves contact alone."""
import math
import unittest

import last_echo_game as lg
from last_echo import weapons
from tests.test_review_package import ACTOR, HEAVY, ROOM, PackageCase, write
from tests.test_weapon_lab import LabCase
from tools import art_compare as compare, art_preview, weapon_lab as lab


class TimedLiftTests(LabCase):
    def test_contact_is_never_lifted_and_never_jumps(self):
        trace = compare.lift_trace()
        phases = [f["phase"] for f in trace["frames"]]
        self.assertEqual(sorted(set(phases)), ["active", "anticipation", "recovery"])
        for frame in trace["frames"]:
            if frame["phase"] == "active":
                self.assertEqual(frame["timed"]["offset"], [0, 0])
                self.assertTrue(frame["timed"]["same_picture"])
        for phase in ("anticipation", "recovery"):
            self.assertIn(list(lab.LANCE_LIFT), [f["timed"]["offset"] for f in trace["frames"] if f["phase"] == phase])
        # Switching the full lift on in one frame moves the lance by the whole distance.
        self.assertAlmostEqual(trace["largest_step"]["always"], math.hypot(*lab.LANCE_LIFT), delta=.1)
        self.assertLessEqual(trace["largest_step"]["timed"], 3)
        self.assertEqual(trace["hits"]["timed"], trace["hits"]["off"])
        self.assertEqual(sum(trace["hits"]["off"]), 1)

    def test_only_the_straight_up_lance_moves(self):
        for weapon in lab.LAB_WEAPONS:
            for name in lab.SCREEN_DIRECTIONS:
                plain, _ = compare.swing_frames(weapon, name, rate=30)
                timed, _ = compare.swing_frames(weapon, name, lift="timed", rate=30)
                moved = any(a[1]["pos"] != b[1]["pos"] for a, b in zip(plain, timed))
                self.assertEqual(moved, (weapon, name) == ("rail_lance", "up"), (weapon, name))

    def test_share_at_the_edges_and_with_haste(self):
        game = lab.LabGame("open", "rail_lance")
        p = game.player
        p.attack_direction = lab.world_direction(*lab.SCREEN_DIRECTIONS["up"])
        self.assertEqual(lab.timed_lift(p), 0)          # No attack, no lift.
        for haste in (0, .5):
            p.attack_duration = p.attack_time = p.weapon.duration/(1+haste)
            for ms, wanted in ((0, 0), (25, .5), (75, 1), (150, 0), (190, 0), (230, 0), (305, 1), (380, 0)):
                p.attack_elapsed = weapons.art_progress(p.weapon, ms/380)*p.attack_duration
                self.assertAlmostEqual(lab.timed_lift(p), wanted, msg=(haste, ms))


class CompareTests(LabCase, PackageCase):
    def test_effects_are_measured_on_and_between_rows(self):
        live = lg.steel
        found = compare.effect_outside("stackbreaker", live, "cut_1")
        self.assertGreaterEqual(found["between_rows"], found["on_row"])
        lance = compare.effect_outside("rail_lance", live, "cut_1")
        self.assertGreater(lance["on_row"], 50)         # The sword's wide arc is no lance thrust.

    def test_tip_and_dash(self):
        normal, dash = (compare.tip_on_ground("rail_lance", "right", d) for d in (False, True))
        self.assertEqual((normal["reach"], dash["reach"]), (1.4, 1.75))
        self.assertGreater(normal["along"], .5)

    def test_sector_walk_comes_back(self):
        write(self.folder, [*ACTOR, *ROOM, *HEAVY])
        closet = art_preview.Wardrobe([self.folder], self.scratch)
        walk = compare.sector_walk(closet, "stackbreaker")
        self.assertEqual(walk[0], walk[3])
        self.assertEqual(len(set(walk)), 3)

    def test_problems_are_reported(self):
        def frame(phase, same):
            return {"phase": phase, "timed": {"same_picture": same}}
        good = {"rules": {"a": {"control": [True]}}, "hits": {"a": {"ring": [1]}},
                "sectors": {"a": {"control": ["1", "2", "3", "1"]}},
                "lift": {"hits": {"off": [1], "timed": [1]}, "frames": [frame("active", True), frame("recovery", False)]}}
        self.assertEqual(compare.problems(good), [])
        bad = {"rules": {"a": {"control": [False]}}, "hits": {"a": {"ring": [2]}},
               "sectors": {"a": {"control": ["1", "2", "3", "4"]}},
               "lift": {"hits": {"off": [1], "timed": [0]}, "frames": [frame("active", False)]}}
        self.assertEqual(len(compare.problems(bad)), 5)


if __name__ == "__main__":
    unittest.main()
