import json
import unittest

import pygame as pg

from last_echo.steel_art import SteelArt, ROOT


class Instruments(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        art = SteelArt.__new__(SteelArt)
        art.entries = json.loads((ROOT/"manifest.json").read_bytes())["assets"]
        art.cells = {}
        for key in ("ui/instrument_bezels", "ui/meter_strips"):
            entry = art.entries[key]
            sheet = pg.image.load(str(ROOT/entry["path"]))
            w,h = entry["cell"]
            for i in range(entry["frames"]):
                art.cells[key,1,0,i] = sheet.subsurface(i*w,0,w,h)
        cls.art = art

    def test_fill_width_and_crop(self):
        for i,name in enumerate(("hp","dash","boss","enemy")):
            tile = self.art.cells["ui/meter_strips",1,0,i]
            for w,h in ([(24,3),(48,6)] if name=="enemy" else [(94,10),(224,10)]):
                surface = pg.Surface((w+2,h+2))
                for ratio in (1, .58, .07, 0, -.2, 1.2):
                    self.art.meter(surface,name,(1,1,w,h),ratio)
                    end = min(w,max(0,round(w*ratio)))
                    for x in range(w):
                        expected = tile.get_at((x%16,(10-h)//2))[:3] if x<end else (12,20,33)
                        self.assertEqual(surface.get_at((x+1,1))[:3],expected)

    def test_caps_and_tiling(self):
        key = "ui/instrument_bezels"
        for i in range(5):
            src = self.art.cells[key,1,0,i]
            dst = self.art.nine(key,(77,31),i)
            for x in (0,1,4,5,11,55,71,72,76):
                for y in range(31):
                    u = x if x<5 else x-61 if x>=72 else 5+(x-5)%6
                    v = y if y<5 else y-15 if y>=26 else 5+(y-5)%6
                    self.assertEqual(dst.get_at((x,y)),src.get_at((u,v)))
