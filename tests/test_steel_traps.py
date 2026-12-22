import json
import unittest
from unittest.mock import patch

import pygame as pg

from last_echo.steel_art import ROOT, SteelArt, TRAP_KITS
from last_echo.traps import KINDS


class SteelTraps(unittest.TestCase):
    def setUp(self):
        self.art = SteelArt.__new__(SteelArt)
        self.art.entries = json.loads((ROOT/"manifest.json").read_bytes())["assets"]

    def test_all_exposures(self):
        self.assertEqual(set(TRAP_KITS),set(KINDS))
        for kind,name in TRAP_KITS.items():
            for state,start,length in (("inactive",0,.56),("warning",.56,.30),("active",.86,.14)):
                for i in range(4):
                    for fraction in (.001,.5,.999):
                        phase = start+length*(i+fraction)/4
                        key,index = self.art.trap_frame(kind,phase)
                        self.assertEqual((key,index),(f"traps/{name}_{state}",i))

    def test_hit_boundary(self):
        import last_echo_game as game
        g = game.Game(42,1)
        g.traps = [(g.player.x,g.player.y)]
        hp = g.player.health
        for phase,clip,i in ((.55999,"inactive",3),(.56,"warning",0),(.86,"warning",3),
                             (.86001,"active",0),(.99,"active",3)):
            with patch.object(g,"trap_time",return_value=phase):
                g.update_floor()
            self.assertEqual(self.art.trap_frame("plate",phase),("traps/pressure_plate_"+clip,i))
            self.assertEqual(g.player.health,hp-(8 if phase>.86 else 0))

    def test_front_wall_covers_trap_pixels(self):
        a = self.art
        a.cells = {}
        for z,field in ((1,"path"),(2,"double")):
            plate = "traps/pressure_plate_warning"
            wall = "world/bulkhead"
            for key in (wall,plate):
                entry = a.entries[key]
                w,h = entry["cell"]
                a.cells[key,z,0,0] = pg.image.load(str(ROOT/entry[field])).subsurface(0,0,w*z,h*z)
            dst = pg.Surface((96*z,96*z),pg.SRCALPHA)
            a.trap_tile(dst,(48*z,40*z),z,plate,0)
            before = dst.copy()
            wall_only = pg.Surface(dst.get_size(),pg.SRCALPHA)
            a.blit(wall_only,wall,(48*z,64*z),z)
            a.blit(dst,wall,(48*z,64*z),z)
            overlap = 0
            for y in range(96*z):
                for x in range(96*z):
                    wall_pixel = wall_only.get_at((x,y))
                    trap_pixel = before.get_at((x,y))
                    if wall_pixel.a:
                        self.assertEqual(dst.get_at((x,y)),wall_pixel)
                        overlap += bool(trap_pixel.a)
                    elif trap_pixel.a:
                        self.assertEqual(dst.get_at((x,y)),trap_pixel)
                    else:
                        self.assertEqual(dst.get_at((x,y)).a,0)
            self.assertGreater(overlap,0)
            # Shifted test arrangement guarantees the wall really overlaps the plate.
            self.assertGreater(pg.mask.from_surface(wall_only).count(),500*z*z)

    def test_traps_spawn_only_on_traversable_tiles(self):
        from last_echo_game import Game
        count = 0
        for seed in range(30):
            for wave in (2,5,11):
                game = Game(seed,wave)
                for col,row in game.traps:
                    count += 1
                    self.assertTrue(game.grid.is_walkable(col,row))
                    self.assertTrue(game.grid.is_traversable(col,row))
                    self.assertNotIn((col,row),game.grid.blocked)
                    self.assertNotIn((col,row),game.generator.doors)
        self.assertGreater(count,0)
