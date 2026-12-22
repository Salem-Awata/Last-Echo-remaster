"""Regression checks for the Steel map, zoom and stopping animation."""
import json
import unittest
from types import SimpleNamespace
from unittest.mock import Mock

import pygame as pg

from last_echo_game import Game, RenderMap
from last_echo.camera import Camera
from last_echo.steel_art import ROOT, SteelArt


class SteelMapControls(unittest.TestCase):
    def test_release_stops_walk_while_velocity_decays(self):
        game = Game(42, 1)
        player = game.player
        art = SteelArt.__new__(SteelArt)
        art.entries = json.loads((ROOT / 'manifest.json').read_bytes())['assets']
        aim = (player.x + 1, player.y)
        game.update_player(1/60, (1, 0), False, aim)
        self.assertEqual(art.pose(player)[0], "run")
        game.update_player(1/60, (0, 0), False, aim)
        self.assertNotEqual(player.visual_motion, (0, 0))
        self.assertEqual(art.pose(player)[0], "idle")

    def test_overview_fits_sector_without_touching_camera(self):
        game = Game(42, 15)
        render_map = RenderMap(game.generator, 42)
        art = SteelArt.__new__(SteelArt)
        art.nine = Mock(return_value=pg.Surface((616, 280)))
        art.fonts = {1: SimpleNamespace(render=lambda *args: pg.Surface((1, 1)))}
        art.marker = Mock()
        screen = pg.Surface((640, 400))
        cam = Camera(zoom=2)
        cam.center_on(game.player.x, game.player.y)
        before = (cam.x, cam.y, cam.zoom)
        art.overview(screen, render_map, game)
        self.assertEqual((cam.x, cam.y, cam.zoom), before)
        for call in art.marker.call_args_list:
            x, y = call.args[3]
            self.assertTrue(6 <= x <= 610 and 6 <= y <= 274)
        _, cx, cy, factor = render_map.instrument_map
        for x, y, *_ in render_map.floors:
            self.assertLessEqual(abs(x - cx) * factor, 278)
            self.assertLessEqual(abs(y - cy) * factor, 105)

    def test_procedural_props_are_exact_integer_pixels(self):
        art = SteelArt.__new__(SteelArt)
        for kind in ("cover", "destructible_crate", "destructible_barrel"):
            native = art.prop_surface(kind, 1)
            double = art.prop_surface(kind, 2)
            for y in range(48):
                for x in range(48):
                    color = native.get_at((x,y))
                    for dy in (0,1):
                        for dx in (0,1):
                            self.assertEqual(double.get_at((2*x+dx,2*y+dy)), color)
