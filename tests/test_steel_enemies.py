import json
import unittest
from unittest.mock import patch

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
            self.assertEqual([frame("walk",0,i)[2] for i in range(4)],
                             [0,1,2,3] if kind=="sentinel" else [0,2,1,3])
            self.assertEqual(frame("walk",0)[0],prefix+"move")

    def test_brake_and_burrow(self):
        for kind,clip,t,index in (
            ("ram","windup",.621,4), ("ram","attack",.001,0),
            ("borer","windup",.779,3), ("borer","windup",.781,4),
            ("borer","windup",1.249,5), ("borer","attack",.001,0),
            ("borer","attack",.1,2),
        ):
            pose = EnemyPose(0,0,kind,0,clip,t)
            self.assertEqual(self.art.enemy_frame(pose)[:2],(ENEMY_KITS[kind]+clip,index))

    def test_relay_targets_and_pulse(self):
        import last_echo_game as game
        g = game.Game(42,1)
        p = g.player
        source,a,b,far = [game.Enemy(p.x+dx,p.y,1) for dx in (0,-2,2,4)]
        source.kind = source.skin = "ravager"
        source.aura = .001
        p.y += 4
        g.enemies = [source,a,b,far]
        for ally in (a,b,far):
            ally.health -= 8
        with patch.object(game,"steel",self.art):
            g.update_enemies(.01)
        self.assertEqual([e.max_health-e.health for e in (a,b,far)],[3,3,8])
        pose = EnemyPose(source.x,source.y,"ravager",0,"idle",0)
        for i in range(5):
            self.art.observe(g,0)
            self.assertEqual([e for e,t in self.art.repairs[source]],[a,b])
            self.assertEqual(self.art.enemy_frame(pose,source)[:3],("enemies/relay_heal",i,3))
            g.update_effects(.051)
        self.art.observe(g,0)
        self.assertEqual(self.art.enemy_frame(pose,source)[0],"enemies/relay_idle")

    def test_courier_departure(self):
        from last_echo.enemy_visuals import EnemyAnimations
        import last_echo_game as game
        for steel,expired in ((True,True),(True,False),(False,True)):
            animations = EnemyAnimations()
            e = game.Enemy(0,0,1)
            e.kind = e.skin = "courier"
            animations.update([e],0,steel=steel)
            e.escape = 0 if expired else 4
            animations.update([],0,steel=steel)
            pose, = animations.departed
            self.assertEqual(pose.state,"escape" if steel and expired else "die")
            if steel and expired:
                for i,t in enumerate((0,.1,.2,.3,.39)):
                    pose.elapsed = t
                    self.assertEqual(self.art.enemy_frame(pose)[:2],("enemies/dispatch_unit_escape",i))
                animations.update([],.02,steel=True)
                self.assertFalse(animations.departed)

    def test_connected_machine_bodies(self):
        for kind in ("drone","phantom","ram","borer","ravager","courier"):
            clips = ("idle","move","hurt") if kind=="borer" else ("idle","windup","hurt")
            for clip in clips:
                key = ENEMY_KITS[kind]+clip
                entry = self.art.entries[key]
                sheet = pg.image.load(str(ROOT/entry["path"]))
                w,h = entry["cell"]
                for j in range(4):
                    for i in range(entry["frames"]):
                        mask = pg.mask.from_surface(sheet.subsurface(i*w,j*h,w,h))
                        self.assertEqual(len(mask.connected_components()),1,(key,j,i))

    def test_split_only_on_successful_replication(self):
        import last_echo_game as game
        self.art.split_attacks = {}
        for blocked in (True,False):
            g = game.Game(42,1)
            p = g.player
            e = game.Enemy(p.x,p.y,1)
            e.kind = e.skin = "drone"
            e.attack_phase,e.phase_time,e.attack_count = "windup",.645,0
            e.attack_facing = (0,1)
            p.x -= 2
            g.enemies = [e]
            with patch.object(game,"steel",self.art), patch.object(g,"walkable_at",return_value=not blocked):
                g.update_enemies(.01)
            self.assertEqual(len(g.enemies),1 if blocked else 2)
            pose = EnemyPose(e.x,e.y,e.kind,0,"attack",0)
            if not blocked:
                for i,t in enumerate((0,.07,.15,.23)):
                    pose.elapsed = t
                    self.assertEqual(self.art.enemy_frame(pose,e)[:2],("enemies/indexer_split",i))
                self.assertEqual(self.art.enemy_frame(pose,g.enemies[1])[0],"enemies/indexer_attack")
                e.attack_count += 1
            self.assertEqual(self.art.enemy_frame(pose,e)[0],"enemies/indexer_attack")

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

    def test_guard_contacts_and_clocks(self):
        import last_echo_game as game
        self.art.blocks = {}
        g = game.Game(42,1)
        p = g.player
        e = game.Enemy(p.x+1,p.y,1)
        e.kind = e.skin = "sentinel"
        e.radius = .30
        e.health = e.max_health = 100
        e.attack_phase = "windup"
        e.guard = (-1,0)
        p.attack_direction = (1,0)
        g.enemies = [e]
        pose = EnemyPose(e.x,e.y,e.kind,game.screen_facing(*e.guard),"windup",.54)
        with patch.object(game,"steel",self.art):
            g.apply_player_slash()
            self.assertEqual(e.health,100)
            for dt,index in ((0,0),(.07,1),(.08,2)):
                g.update_effects(dt)
                self.assertEqual(self.art.enemy_frame(pose,e),("enemies/gate_guard_block",index,3,False))
            g.update_effects(.11)
            self.assertEqual(self.art.enemy_frame(pose,e),self.art.enemy_frame(pose))
            p.slash_hits.clear()
            e.guard = (1,0)
            g.apply_player_slash()
            self.assertLess(e.health,100)
            self.assertEqual(e.hit_flash,.15)
            pose.state = "hurt"
            self.assertEqual(self.art.enemy_frame(pose,e)[0],"enemies/gate_guard_hurt")
