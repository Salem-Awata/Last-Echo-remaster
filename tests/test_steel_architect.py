import json
import unittest
from unittest.mock import patch
from weakref import WeakKeyDictionary

from last_echo.assets_config import DEATH_TIME
from last_echo.enemy_visuals import EnemyPose
from last_echo.steel_art import SteelArt, ROOT


class SteelArchitect(unittest.TestCase):
    def setUp(self):
        self.art = SteelArt.__new__(SteelArt)
        self.art.entries = json.loads((ROOT/"manifest.json").read_bytes())["assets"]
        self.art.shifts = WeakKeyDictionary()

    def test_chassis(self):
        for state,clip,clock,n in (("idle","idle",1.09,6),("walk","move",.7,8),
                                   ("hurt","hurt",.15,3),("die","death",DEATH_TIME["architect"],16)):
            frames = set()
            for j in range(1000):
                pose = EnemyPose(0,0,"architect",j%4,state,j*clock/1000)
                key,i,row,flash = self.art.enemy_frame(pose)
                self.assertEqual(key,"boss/architect_"+clip)
                self.assertEqual(row,(0,2,1,3)[j%4])
                self.assertEqual(flash,state=="hurt" and pose.elapsed<.034)
                frames.add(i)
            self.assertEqual(frames,set(range(n)))
        pose.elapsed = clock+1
        self.assertEqual(self.art.enemy_frame(pose)[1],15)

    def test_phase_changes_and_summons(self):
        import last_echo_game as game
        g = game.Game(42,5)
        boss = next(e for e in g.enemies if e.kind=="architect")
        boss.x,boss.y = g.generator.spawn
        g.player.x,g.player.y = boss.x+3,boss.y-1
        boss.pattern = 1  # Locked attack phase is independent of the HP display.
        self.assertEqual(self.art.core_frame(boss,1),("boss/core_plates",0))
        for phase in (2,3):
            g.enemies = [boss]
            boss.health = boss.max_health//(2 if phase==2 else 4)
            with patch.object(game,"steel",self.art):
                g.update_enemies(.001)
            self.assertEqual(len([e for e in g.enemies if e.kind=="drone"]),2)
            key = "boss/core_open_"+str(phase)
            for i,ms in enumerate(self.art.entries[key]["durations_ms"]):
                self.assertEqual(self.art.core_frame(boss,1),(key,i))
                g.update_effects(ms/1000+.00001)
            self.assertEqual(self.art.core_frame(boss,1),("boss/core_plates",phase-1))
