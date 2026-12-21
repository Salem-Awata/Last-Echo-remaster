import json
import unittest

import pygame as pg

from last_echo.assets_config import DEATH_TIME
from last_echo.enemy_visuals import EnemyPose
from last_echo.npc_states import ATTACK_PROFILES
from last_echo.steel_art import SteelArt, ROOT, ENEMY_KITS, hit_variant


class SteelEnemies(unittest.TestCase):
    def setUp(self):
        self.art = SteelArt.__new__(SteelArt)
        self.art.entries = json.loads((ROOT/"manifest.json").read_bytes())["assets"]

    def test_pose_clocks(self):
        for kind, prefix in ENEMY_KITS.items():
            def frame(state, t, direction=0):
                return self.art.enemy_frame(EnemyPose(0,0,kind,direction,state,t))
            wind,active,recovery,_ = ATTACK_PROFILES[kind]
            for state,clip,clock in (("windup","windup",wind), ("attack","attack",active),
                                     ("die","death",DEATH_TIME.get(kind,.4)), ("hurt","hurt",.15)):
                key = prefix+clip
                count = self.art.entries[key]["frames"]
                self.assertEqual(frame(state,0)[:2],(key,0))
                self.assertEqual(frame(state,clock-.001)[:2],(key,count-1))
                self.assertEqual(frame(state,clock+.1)[:2],(key,count-1))
            self.assertEqual(frame("recover",0),frame("attack",active))
            self.assertEqual(frame("recover",recovery),frame("idle",0))
            self.assertTrue(frame("hurt",.015)[3])
            self.assertFalse(frame("hurt",.05)[3])
            self.assertEqual([frame("walk",0,i)[2] for i in range(4)],[0,2,1,3])
            self.assertEqual(frame("walk",0)[0],prefix+"move")

    def test_flash_mask(self):
        for prefix in ENEMY_KITS.values():
            entry = self.art.entries[prefix+"hurt"]
            cell = pg.image.load(str(ROOT/entry["path"])).subsurface((0,0),entry["cell"])
            white = hit_variant(cell)
            colors = set()
            for x in range(cell.get_width()):
                for y in range(cell.get_height()):
                    p = white.get_at((x,y))
                    self.assertEqual(p.a,cell.get_at((x,y)).a)
                    if p.a:
                        colors.add(tuple(p[:3]))
            self.assertEqual(colors,{(166,245,241),(244,255,255)})
