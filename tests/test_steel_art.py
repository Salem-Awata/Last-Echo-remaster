import json
import unittest
from unittest.mock import patch
import pygame as pg
from last_echo.steel_art import SteelArt, BLADE, ROOT, origin, validate, wall_mask


class SteelTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.entries = json.loads((ROOT/"manifest.json").read_bytes())["assets"]

    def test_bad_size(self):
        with self.assertRaises(ValueError):
            validate(self.entries[BLADE],(56,56),1)

    def test_bad_pivot(self):
        with self.assertRaises(ValueError):
            validate(dict(self.entries[BLADE],pivot=[56,28]),(56,448),1)

    def test_bad_socket(self):
        a = dict(self.entries[BLADE],sockets=[[{"grip":(-1,0)}]]*8)
        with self.assertRaises(ValueError):
            validate(a,(56,448),1)

    def test_bad_duration(self):
        with self.assertRaises(ValueError):
            validate(dict(self.entries[BLADE],durations_ms=[]),(56,448),1)

    def test_origin(self):
        self.assertEqual(origin((320,200),(24,40),1),(296,160))
        self.assertEqual(origin((320,200),(24,40),2),(272,120))

    def test_mirror(self):
        for key,a in self.entries.items():
            if not key.startswith(("enemies/","player/")):
                continue
            if key.startswith("enemies/gate_guard_"):
                self.assertFalse(a["mirror_allowed"])
                self.assertEqual(a["rows"],["front_right","front_left","rear_right","rear_left"])
                for direction,row in enumerate(a["sockets"]):
                    for frame in row:
                        self.assertEqual(frame["shield"][0]>a["pivot"][0],direction in (0,2))
                continue
            x = a["pivot"][0]
            for right,left in zip(a["sockets"][:2],a["sockets"][2:]):
                for frame,mirror in zip(right,left):
                    for name,(u,v) in frame.items():
                        self.assertEqual(mirror[name],[2*x-u,v])

    def test_rear(self):
        a = self.entries["player/service_unit_run"]
        self.assertEqual(a["blade_layer"],["over","behind"]*2)
        for front,rear in zip(*a["sockets"][:2]):
            for joint in ("shoulder","hand"):
                self.assertNotEqual(front[joint],rear[joint])

    def test_mask(self):
        offsets = [(6,5),(5,6),(4,5),(5,4)]
        for n in range(16):
            cells = {p for i,p in enumerate(offsets) if n & (1<<i)}
            self.assertEqual(wall_mask(cells|{(6,6)},5,5),n)

    def test_cache(self):
        # Use a memory surface as the conversion target without opening a window.
        load = pg.image.load
        def read(path):
            src = load(path)
            return type("Sheet",(),{"convert_alpha":lambda self:src})()
        with patch.object(pg.image,"load",side_effect=read) as reader:
            art = SteelArt()
            n = sum(1+("double" in a) for a in self.entries.values())
            self.assertEqual(reader.call_count,n)
            self.assertEqual(art.angle(BLADE,0,-1),6)
            self.assertEqual(art.frame("player/service_unit_run",.08),1)
            for _ in range(2):
                art.blit(pg.Surface((64,64)),BLADE,(32,32))
            self.assertEqual(reader.call_count,n)
