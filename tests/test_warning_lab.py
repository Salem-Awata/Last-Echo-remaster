"""The raised warning edge and the crowd fights around it. Lab only."""
import random
from unittest.mock import patch

import pygame

import last_echo_game as lg
from last_echo.constants import LATE_COUNT_CAP
from tests.test_weapon_lab import LabCase
from tools import warning_lab as w, weapon_lab as lab

SHAPES = {"triangle": [(100, 100), (220, 130), (150, 190)], "off the screen": [(-30, 40), (90, 60), (20, 120)],
          "small ring": [(200, 200), (206, 203), (203, 209), (197, 205)]}


def shot():
    return pygame.image.tobytes(lg.screen, "RGB")


class WarningCase(LabCase):
    def scene(self, ticks=150, count=40, seed=311):
        """A moment of the scripted fight with several warnings."""
        random.seed(seed)
        game = w.CrowdFight(count, seed)
        render = w.lab_map(game)
        for tick in range(ticks):
            w.script(game, tick)
            render.enemy_animations.update(game.active_enemies, 1/60, steel=True)
        return game, render, lab.lab_camera(game)


class EdgeTests(WarningCase):
    def test_edge_lies_exactly_on_the_live_one(self):
        for name, points in SHAPES.items():
            for progress in (0, .5, 1):
                with self.subTest(name, progress=progress):
                    lg.screen.fill((12, 20, 33))
                    lg.steel.warning(lg.screen, points, progress)
                    before = shot()
                    w.edge(lg.screen, points)
                    self.assertEqual(before, shot())

    def test_today_is_the_untouched_game(self):
        game, render, cam = self.scene()
        w.draw(game, render, cam, 0)
        live = shot()
        with w.warnings("today"):
            w.draw(game, render, cam, 0)
        self.assertEqual(live, shot())

    def test_the_raised_edge_shows_more_and_spares_the_player(self):
        game, render, cam = self.scene()
        row = w.compare(game, render, cam)
        self.assertGreater(row["warnings"], 0)
        self.assertEqual(row["head"], 0)
        for style in ("line", "band"):
            self.assertGreater(row[style]["edge"], row["today"]["edge"]+20)
        self.assertGreaterEqual(row["band"]["edge"], row["line"]["edge"]-.01)

    def test_covered_actors_keep_their_outline_on_top(self):
        """The edges are drawn once, after every body and before the outlines."""
        game, render, cam = self.scene()
        order, item, mark = [], lg.draw_render_item, w.raise_edges
        with patch.object(lg, "draw_render_item", lambda it, *a: (order.append(it.kind), item(it, *a))), \
                patch.object(w, "raise_edges", lambda *a: (order.append("edges"), mark(*a))), w.warnings("line"):
            w.draw(game, render, cam, 0)
        self.assertEqual(order.count("edges"), 1)
        self.assertEqual(order[-1], "edges")
        self.assertIn("enemy", order)

    def test_nothing_stays_behind_after_a_frame(self):
        game, render, cam = self.scene()
        names = "build_render_queue", "draw_render_item", "draw_playfield"
        live = [getattr(lg, n) for n in names]
        with w.warnings("band") as field:
            w.draw(game, render, cam, 0)
            self.assertTrue(field.shapes)
            with patch.object(lg, "draw_scene", side_effect=RuntimeError), self.assertRaises(RuntimeError):
                w.draw(game, render, cam, 0)
            game.enemies, game.towers = [], {}
            w.draw(game, render, cam, 0)
            self.assertEqual(field.shapes, [])
        self.assertEqual(live, [getattr(lg, n) for n in names])
        self.assertNotIn("warning", vars(lg.steel))


class FightTests(WarningCase):
    def test_no_version_changes_the_fight(self):
        for count in (40, 80):
            today = w.play_fight(count, 310, 150)
            for style in ("line", "band"):
                with self.subTest(count, style=style):
                    self.assertEqual(today, w.play_fight(count, 310, 150, style))

    def test_the_crowd_holds_and_the_player_lives(self):
        game, _, _ = self.scene(ticks=400, count=80)
        self.assertEqual(len(game.enemies), 80)
        self.assertEqual(game.state, "playing")
        self.assertGreater(game.hits, 0)
        self.assertEqual(game.hits, sum(game.hit_by.values()))
        self.assertEqual(game.player.health, game.player.max_health)

    def test_a_deadly_hit_is_counted_and_spends_no_revive(self):
        game = w.CrowdFight(40)
        game.player.revive = 1
        game.take_hit("brute", 10**6)
        self.assertEqual((game.hits, game.state, game.player.revive), (1, "playing", 1))

    def test_the_real_limit_is_still_forty(self):
        self.assertEqual(LATE_COUNT_CAP, 40)


class BlindTests(WarningCase):
    def test_both_versions_get_two_rounds(self):
        firsts = set()
        for seed in range(20):
            blind = w.Blind(45, luck=random.Random(seed))
            firsts.add(blind.now)
            self.assertEqual(sorted(blind.order), [False, False, True, True])
            self.assertNotEqual(blind.order[0], blind.order[1])     # Each pair shares one fight.
            self.assertNotEqual(blind.order[2], blind.order[3])
        self.assertEqual(firsts, {"today", "band"})

    def test_result_names_the_versions_only_at_the_end(self):
        blind, game = w.Blind(45, "line", random.Random(1)), w.CrowdFight(40)
        for hits in (3, 5, 4, 2):
            self.assertFalse(blind.done)
            game.hits, game.hit_by = hits, {"brute": hits}
            blind.finish(game)
        self.assertTrue(blind.done)
        self.assertIn("raised line", blind.text(40))
        self.assertIn(f"Hit {sum(h for r, h, _ in blind.rounds if not r)} times as today", blind.text(40))
