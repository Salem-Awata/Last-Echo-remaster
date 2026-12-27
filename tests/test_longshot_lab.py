"""Longshot's body in the shotgun room. Lab only, same rules as the Service Unit."""
from unittest.mock import patch

import pygame

import last_echo_game as lg
from tests.test_review_package import PackageCase, ROOM, copied, write
from tests.test_weapon_lab import LabCase
from tools import review_package as review, shotgun_lab as shotgun, weapon_lab as lab

BODY = [copied("player/service_unit_"+a, "player/longshot_"+a) for a in review.CORE_ACTIONS]


class LongshotTests(LabCase, PackageCase):
    def kit(self, *sheets, edit=None):
        write(self.folder, list(sheets), edit=edit)
        return shotgun.longshot_kit(self.folder, self.scratch)

    def test_only_a_lab_that_asks_may_show_it(self):
        write(self.folder, BODY)
        self.blocked(self.review(), "unknown ID")
        self.assertEqual(self.review().accepted(), {})
        asked = review.review_packages([self.folder], self.scratch/"asked", ranged=("longshot",))
        self.assertTrue(asked.ok)
        with self.assertRaises(ValueError):
            review.review_packages([self.folder], self.scratch/"other", ranged=("hex_compiler",))

    def test_other_new_ids_stay_blocked(self):
        def rename(e):
            for i, key in ((0, "player/hex_compiler_idle"), (1, "player/longshot_revive"), (-1, "world/orbit_glass_floor")):
                e[i].update(key=key, path=key+".png", double=key+"_2x.png")
        write(self.folder, [*BODY, ROOM[0]], edit=rename)
        found = review.review_packages([self.folder], self.scratch/"asked", ranged=("longshot",))
        for key in ("player/hex_compiler_idle", "player/longshot_revive", "world/orbit_glass_floor"):
            self.assertIn("unknown ID", found.items[key].problems[0])

    def test_all_five_sheets_or_none(self):
        kit, problem = self.kit(*BODY)
        self.assertEqual(problem, "")
        self.assertIsNot(kit, lg.steel)
        kit, problem = self.kit(*BODY[:3], BODY[4])
        self.assertIs(kit, lg.steel)
        self.assertIn("player/longshot_hurt missing", problem)
        kit, problem = self.kit(*BODY, edit=lambda e: e[1].update(pivot=[23, 40]))
        self.assertIs(kit, lg.steel)
        self.assertIn("player/longshot_run pivot", problem)

    def test_same_fight_with_either_body(self):
        kit, _ = self.kit(*BODY)
        seen = []
        for art in (lg.steel, kit):
            with patch.object(lg, "steel", art):
                seen.append([(g.player.x, g.player.y, g.gun.shells, len(g.pellets), len(g.log),
                              tuple(e.health for e in g.enemies)) for _, g in shotgun.demo()])
        self.assertEqual(*seen)

    def test_weapon_hangs_at_the_hand_in_every_view(self):
        kit, _ = self.kit(*BODY)
        with patch.object(lg, "steel", kit):
            for moment, share in shotgun.BOARD:
                for direction in lab.SCREEN_DIRECTIONS:
                    game, hands, gun = shotgun.posed(moment, share, direction), [], shotgun.draw_gun
                    p, cam = game.player, lab.lab_camera(game, 2)
                    with patch.object(shotgun, "draw_gun", lambda dst, hand, *a: (hands.append(hand), gun(dst, hand, *a))):
                        shotgun.draw(game, lab.lab_map(game), cam, 0, clean=True)
                    key, i, row, _ = kit.player_frame(p)
                    with self.subTest(moment, share=share, direction=direction):
                        self.assertEqual(key, "player/service_unit_"+("idle" if moment == "kick" else moment))
                        entry, (x, y) = kit.entries[key], lg.actor_foot_anchor(p, cam)
                        u, v = entry["sockets"][row][i]["hand"]
                        a, b = entry["pivot"]
                        self.assertEqual(hands, [(round(x)+2*(u-a), round(y)+2*(v-b))])
