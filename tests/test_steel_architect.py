import json
import unittest
from unittest.mock import patch
from weakref import WeakKeyDictionary

from last_echo.assets_config import DEATH_TIME
from last_echo.enemy_visuals import EnemyPose
from last_echo.npc_states import ATTACK_PROFILES, update_attack_state
from types import SimpleNamespace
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

    def test_locked_attack_exposures(self):
        from last_echo.enemy_visuals import EnemyAnimations
        wind,active,recovery,reach = ATTACK_PROFILES["architect"]
        self.assertEqual(reach,2.1)
        for pattern,name in enumerate(("clamp","piston","overload"),1):
            # HP has crossed into phase III while the old attack is locked.
            enemy = SimpleNamespace(kind="architect",health=5,max_health=100,
                                    hit_flash=0,attack_timer=0,x=0,y=0,pattern=pattern)
            animations = EnemyAnimations()
            hit_count = 0
            seen = set()
            for tick in range(2400):
                hit = update_attack_state(enemy,1,.001)
                if enemy.attack_phase=="ready":
                    break
                hit_count += int(hit)
                animations.update([enemy],.001)
                pose = animations.pose_for(enemy)
                key,i,_,_ = self.art.enemy_frame(pose,enemy)
                if hit:
                    self.assertEqual((key,i),("boss/"+name+"_active",0))
                seen.add((key,i))
            self.assertEqual(hit_count,1)
            expected = set()
            for state,clock in (("wind",wind),("active",active),("recover",recovery)):
                key = "boss/"+name+"_"+state
                a = self.art.entries[key]
                self.assertEqual(sum(a["durations_ms"]),round(clock*1000))
                expected.update((key,i) for i in range(a["frames"]))
            self.assertEqual(seen,expected)
