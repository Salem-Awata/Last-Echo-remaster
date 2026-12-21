"""Exercise the real Tower gates without a display or modifying a wave."""
import json
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from last_echo_game import Player, Tower
from last_echo.steel_art import SteelArt, ROOT, MORTAR


class MortarTest(unittest.TestCase):
    def setUp(self):
        self.art = SteelArt.__new__(SteelArt)
        self.art.entries = json.loads((ROOT/"manifest.json").read_bytes())["assets"]
        self.tower = Tower(2,2)
        self.g = SimpleNamespace(player=Player(3,2),started=0,towers={(2,2):self.tower},
                                 enemies=[object()],effects=[])
        self.art.observe(self.g,0)

    def sample(self,dt=0):
        self.g.player.clock += dt
        self.art.observe(self.g,dt)
        return self.art.mortar_frame(self.tower,self.tower.frame())

    def lock(self):
        self.tower.timer = 0
        self.tower.update(self.g,0)
        self.assertEqual(self.sample(),(MORTAR+"lock",0,False))

    @patch("pygame.time.get_ticks",return_value=1120)
    def test_idle_lock_fire(self,_):
        self.assertEqual(self.sample(),(MORTAR+"idle",7,False))
        self.lock()
        self.g.player.x += 1
        self.tower.update(self.g,.91)
        self.assertEqual(self.sample(.91),(MORTAR+"lock",4,False))
        self.tower.update(self.g,.10)
        self.assertEqual(self.sample(.1),(MORTAR+"fire",0,False))
        self.assertEqual(self.sample(.06),(MORTAR+"fire",1,False))
        self.assertEqual(self.sample(.07),(MORTAR+"fire",2,False))
        self.assertEqual(self.sample(.09)[0],MORTAR+"idle")
        self.assertEqual(self.tower.timer,3.5)

    def test_cancelled_lock(self):
        self.lock()
        self.g.enemies.clear()
        self.tower.update(self.g,.02)
        self.assertEqual(self.sample(.02)[0],MORTAR+"idle")

    def test_interruption_break_and_ruin(self):
        self.lock()
        self.tower.hp = 1
        self.tower.timer = 1.5
        self.tower.target = None
        self.assertEqual(self.sample(),(MORTAR+"hurt",0,True))
        self.assertEqual(self.sample(.08),(MORTAR+"hurt",1,False))
        self.assertEqual(self.sample(.09)[0],MORTAR+"idle")
        self.tower.hp = 0
        self.assertEqual(self.sample(),(MORTAR+"break",0,False))
        self.assertEqual(self.sample(.35),(MORTAR+"break",5,False))
        for dt in (.06,4):
            self.assertEqual(self.sample(dt),(MORTAR+"ruin",0,False))
