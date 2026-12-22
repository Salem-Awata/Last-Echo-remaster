"""Only actual foreground wall pixels may tint a hidden character."""
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import pygame as pg
import last_echo_game as game
from last_echo.camera import Camera
from last_echo.render_queue import RenderItem, ACTOR_LAYER, WALL_LAYER
from last_echo.steel_art import SteelArt


class WallSilhouettes(unittest.TestCase):
    def test_player_and_enemy_silhouettes_respect_depth_and_alpha(self):
        art = SteelArt.__new__(SteelArt)
        art.entries = {key: {"pivot": (0,0)} for key in ("body","world/bulkhead")}
        actor = pg.Surface((4,4),pg.SRCALPHA)
        actor.fill((244,255,255))
        actor.set_at((0,0),(0,0,0,0))
        actor.set_at((2,2),(0,0,0,0))
        wall = pg.Surface((4,4),pg.SRCALPHA)
        wall.fill((53,76,99))
        wall.set_at((0,1),(0,0,0,0))
        art.cells = {("body",1,0,0): actor, ("world/bulkhead",1,0,0): wall}
        art.player_frame = lambda player: ("body",0,0,None)
        art.enemy_frame = lambda pose,enemy: ("body",0,0,None)
        art.has_enemy = lambda kind: True
        render = SimpleNamespace(steel_masks={(0,0):0},
                                 enemy_animations=SimpleNamespace(pose_for=lambda enemy: enemy))
        screen = pg.Surface((16,16))
        cam = Camera(zoom=1)
        wall_item = RenderItem(2,WALL_LAYER,"wall",(0,0),(4,3),0)

        def draw_actor(item, camera, animations):
            screen.blit(actor,item.foot_anchor)

        with patch.object(game,"steel",art),patch.object(game,"screen",screen),patch.object(game,"draw_render_item",draw_actor):
            for kind,tint in (("player",(72,222,228)),("enemy",(135,167,184))):
                body = RenderItem(1,ACTOR_LAYER,kind,SimpleNamespace(kind="stalker"),(2,3),1)
                screen.fill((0,0,0))
                game.draw_steel_scene([body,wall_item],render,cam)
                self.assertEqual(screen.get_at((4,3))[:3],tint)
                self.assertEqual(screen.get_at((4,4))[:3],(244,255,255))
                self.assertEqual(screen.get_at((3,4))[:3],(244,255,255))
                self.assertEqual(screen.get_at((7,4))[:3],(53,76,99))
                self.assertEqual(screen.get_at((4,5))[:3],(53,76,99))
                screen.fill((0,0,0))
                game.draw_steel_scene([wall_item,body],render,cam)
                self.assertEqual(screen.get_at((4,3))[:3],(244,255,255))
                foreground = RenderItem(3,ACTOR_LAYER,"enemy",SimpleNamespace(kind="stalker"),(4,3),2)
                screen.fill((0,0,0))
                game.draw_steel_scene([body,wall_item,foreground],render,cam)
                self.assertEqual(screen.get_at((5,3))[:3],(244,255,255))
