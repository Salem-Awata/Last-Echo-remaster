"""The 16:9 window, the menus and the loading page."""
import os
from pathlib import Path
import subprocess
import sys
import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import last_echo_game as lg
from last_echo import viewport
from tests.test_difficulty import STEEL, make

ROOT = Path(__file__).resolve().parents[1]
CANVAS = 640, 360


class WindowTests(unittest.TestCase):
    def test_steel_is_16_9_and_the_legacy_frame_stays(self):
        for art, height in (("steel", 360), ("", 400)):
            run = subprocess.run([sys.executable, "-c", "from last_echo import iso_projection as p;"
                                  "print(p.SCREEN_WIDTH, p.SCREEN_HEIGHT)"], cwd=ROOT, text=True,
                                 capture_output=True, env=dict(os.environ, LAST_ECHO_ART=art))
            self.assertEqual(run.stdout.split(), ["640", str(height)])

    def test_picture_fits_and_stays_centered(self):
        for area, rect in (((1920, 1080), (0, 0, 1920, 1080)), ((1920, 1009), (63, 0, 1794, 1009)),
                           ((1280, 1024), (0, 152, 1280, 720)), ((640, 360), (0, 0, 640, 360))):
            with self.subTest(area):
                self.assertEqual(tuple(viewport.fit(CANVAS, area)), rect)

    def test_first_window_leaves_room_on_common_screens(self):
        for desktop in ((1366, 768), (1536, 864), (1920, 1080), (2560, 1440), (3440, 1440)):
            w, h = viewport.first_size(CANVAS, desktop)
            with self.subTest(desktop):
                self.assertEqual(w*9, h*16)
                self.assertLess(w, desktop[0])
                self.assertLess(h, desktop[1]*.9)
                self.assertGreater(h, desktop[1]*.6)

    def test_mouse_reaches_every_canvas_pixel(self):
        view = viewport.View.__new__(viewport.View)
        view.canvas, view.rect = CANVAS, viewport.fit(CANVAS, (1920, 1009))
        self.assertEqual(view.locate(view.rect.topleft), (0, 0))
        self.assertEqual(view.locate((view.rect.right-1, view.rect.bottom-1)), (639, 359))
        self.assertEqual(view.locate((0, 2000)), (0, 359))      # Outside: the nearest edge.


class MenuTests(unittest.TestCase):
    def setUp(self):
        self.steel = patch.object(lg, "steel", STEEL)
        self.steel.start()
        self.addCleanup(self.steel.stop)

    def test_buttons_stay_on_screen_and_apart(self):
        game = SimpleNamespace(boss_reward=[0, 0, 0])
        rows = [[r for r, _ in lg.menu_buttons(kind)] for kind in ("title", "pause", "gameover", "win")]
        for rects in [*rows, lg.shop_buttons(), lg.reward_cards(game)]:
            for i, rect in enumerate(rects):
                self.assertTrue(0 <= rect.left and rect.right <= 640 and 0 <= rect.top)
                self.assertLessEqual(rect.bottom, lg.SCREEN_HEIGHT)
                self.assertEqual(rect.collidelist(rects[:i]), -1)

    def test_the_browser_has_no_quit(self):
        with patch.object(viewport, "WEB", True):
            self.assertNotIn("QUIT", [n for _, n in lg.menu_buttons("title")])

    def test_build_counts_shop_and_boss_upgrades(self):
        game = make("normal", 5)
        game.state, game.shop_options, game.rewards.coins = "shop", ["Edge", "Fang", "Heart"], 1000
        self.assertTrue(game.buy_shop_option(0))
        game.boss_reward = [("upgrade", "Edge")]
        self.assertTrue(game.take_boss_reward(0))
        self.assertEqual(game.build, {"Edge": 2})

    def test_arrows_only_for_hidden_enemies_near_the_end(self):
        game = make("normal", 5)
        cam = lg.play_camera()
        cam.center_on(game.player.x, game.player.y)
        for enemy in game.enemies:
            enemy.x, enemy.y, enemy.spawn_timer = game.player.x+20, game.player.y, 0
        with patch.object(lg, "screen", MagicMock()), patch.object(lg.pygame.draw, "polygon") as drawn:
            for count, arrows in ((7, 0), (2, 2)):
                drawn.reset_mock()
                game.enemies = (game.enemies*7)[:count]
                lg.draw_pointers(game, cam)
                self.assertEqual(drawn.call_count, 2*arrows)     # Outline and arrow.
                for call in drawn.call_args_list:
                    for x, y in call.args[2]:
                        self.assertTrue(0 <= x <= 640 and 0 <= y <= lg.SCREEN_HEIGHT)


class LoadingPageTests(unittest.TestCase):
    def test_page_shows_the_game_and_no_runtime_boxes(self):
        page = (ROOT/"tools/web/index.tmpl").read_text(encoding="utf8")
        for needed in ("@ICON@", "@LOGO@", 'id="infobox"', 'id="progress"', 'id="status"', "boot_done()"):
            self.assertIn(needed, page)
        for old in ("powderblue", "background: green", "#7f7f7f"):
            self.assertNotIn(old, page)


if __name__ == "__main__":
    unittest.main()
