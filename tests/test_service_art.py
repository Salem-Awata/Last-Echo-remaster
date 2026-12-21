"""Exercise visual state selection without opening a display."""
import json
import unittest
from types import SimpleNamespace
from unittest.mock import Mock
from last_echo.steel_art import SteelArt, ROOT
from last_echo.constants import SLASH_DAMAGE_START, SLASH_DAMAGE_END, SLASH_DURATION
from last_echo.machines import draw_unit
from last_echo_game import Player


class ServiceArt(unittest.TestCase):
    def setUp(self):
        self.art = SteelArt.__new__(SteelArt)
        self.art.entries = json.loads((ROOT/"manifest.json").read_bytes())["assets"]
        self.art.blit = Mock()
        self.p = Player(0,0)
        self.game = SimpleNamespace(player=self.p,started=0)

    def keys(self,active=None):
        self.art.blit.reset_mock()
        draw_unit(None,self.p,32,40,1,self.art,active)
        return [call.args[1] for call in self.art.blit.call_args_list]

    def test_windows(self):
        for name in ("cut_1","cut_2","dash_strike"):
            a = self.art.entries["player/service_unit_"+name]
            times = a["durations_ms"]
            self.assertEqual(sum(times),SLASH_DURATION*1000)
            first,last = a["hit_markers"]
            self.assertAlmostEqual(sum(times[:first])/sum(times),SLASH_DAMAGE_START)
            self.assertAlmostEqual(sum(times[:last+1])/sum(times),SLASH_DAMAGE_END)

    def test_strikes(self):
        self.p.attack_time = .1
        self.p.attack_elapsed = .15
        for swing,key in (("Attack1","cut_1"),("Attack3","cut_2"),("DashAttack","dash")):
            self.p.swing = swing
            self.assertIn("weapons/"+key,self.keys(.5))
            self.assertNotIn("weapons/"+key,self.keys())

    def test_finisher_reserved(self):
        for key in ("weapons/finish","player/service_unit_finisher"):
            self.assertTrue(self.art.entries[key]["preview_only"])

    def test_dash(self):
        self.p.dash_time = .075
        self.assertEqual(self.art.pose(self.p),("dash",0,.5))

    def test_spawn(self):
        self.art.observe(self.game,0)
        self.assertIn("player/service_unit_spawn",self.keys())
        self.p.clock = 1
        self.art.observe(self.game,0)
        self.assertIn("player/service_unit_idle",self.keys())

    def test_revive(self):
        self.p.revive = 1
        self.art.observe(self.game,0)
        self.p.revive = 0
        self.art.observe(self.game,0)
        self.assertIn("player/service_unit_revive",self.keys())

    def test_death(self):
        self.p.health = 0
        self.art.observe(self.game,.9)
        self.assertEqual(self.keys(),["world/contact_shadow","player/service_unit_death"])
        self.assertEqual(self.art.frame("player/service_unit_death",self.art.dead),8)

    def test_behind(self):
        self.p.aim_x = -1
        self.assertEqual(self.keys()[-1],"player/service_unit_idle")

    def test_halo(self):
        self.p.halo = True
        self.assertEqual(self.keys()[1],"player/halo")

    def test_guard(self):
        self.art.impact(None,(10,10),2,True,.08,0,-1)
        self.art.blit.assert_called_once_with(None,"weapons/guard",(10,10),2,2,12)

    def test_hurt(self):
        self.p.visual_hurt = .1
        self.assertIn("player/service_unit_hurt",self.keys())
