import json
import unittest

import pygame as pg

from last_echo.camera import Camera
from last_echo.steel_art import ArchiveBackground, ROOT, SteelArt


class SteelSky(unittest.TestCase):
    def setUp(self):
        art = SteelArt.__new__(SteelArt)
        art.entries = json.loads((ROOT/"manifest.json").read_bytes())["assets"]
        art.cells = {}
        for key,a in art.entries.items():
            if key.startswith("sky/"):
                art.cells[key,1,0,0] = pg.image.load(str(ROOT/a["path"]))
        self.sky = ArchiveBackground(art)

    def frame(self,x,y,zoom=1,seconds=0,biome="cold"):
        dst = pg.Surface((640,400))
        self.sky.draw(dst,Camera(x,y,zoom),seconds,biome)
        return pg.image.tobytes(dst,"RGB")

    def test_world_and_time(self):
        base = self.frame(-300,117)
        self.assertEqual(base,self.frame(-600,234,zoom=2))
        self.assertEqual(base,self.frame(-300,117,seconds=5000))
        self.assertEqual(base,self.frame(-300+320*16,117-200*16))
        self.assertNotEqual(base,self.frame(-236,149))
        self.assertEqual(len({self.frame(0,0,biome=k) for k in self.sky.BASES}),3)

    def test_cached_surfaces_match_rgba(self):
        for (key,_,_,_),src in self.sky.art.cells.items():
            native = pg.Surface(src.get_size(),depth=32)
            cached = native.copy()
            native.blit(src,(0,0))
            cached.blit(self.sky.art.sky_plane(key),(0,0))
            self.assertTrue(pg.image.tobytes(native,"RGB")==pg.image.tobytes(cached,"RGB"),key)

    def test_pixel_steps_across_tile_seams(self):
        # Compare actual destination pixels to independent modular addressing,
        # including negative offsets and all four viewport corners.
        for x,y in ((0,0),(-8,-16),(16,24),(5119,3199),(-2576,1616)):
            dst = pg.Surface((640,400))
            self.sky.draw(dst,Camera(x,y,1))
            for u in (0,1,77,159,318,319,320,321,508,638,639):
                for v in (0,1,63,80,89,199,200,201,383,398,399):
                    color = self.sky.art.cells["sky/archive_shaft",1,0,0].get_at((u,v))
                    for name,div in (("gantry",16),("cables",8)):
                        tile = self.sky.art.cells["sky/"+name,1,0,0]
                        px = tile.get_at(((u+round(x/div))%320,(v+round(y/div))%200))
                        if px.a:
                            color = px
                    if min(u,639-u)<80 and min(v,399-v)<50:
                        mask = self.sky.art.cells["sky/vignette",1,0,0].get_at((u%160,v%100))
                        if mask.a:
                            color = mask
                    self.assertEqual(dst.get_at((u,v)),color)
