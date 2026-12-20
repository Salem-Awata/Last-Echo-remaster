import unittest

import pygame

from last_echo import assets_config as art
from last_echo.character_sprites import enemy_image, warm_actors
from last_echo.enemy_visuals import EnemyAnimations
from last_echo_game import Enemy, Game, RenderMap


class AssetUsage(unittest.TestCase):
    def test_sheets(self):
        for path in art.RUNTIME_SHEETS:
            self.assertTrue((art.ROOT / path).is_file(), path)
        for clips in art.STRIPS.values():
            for path, w, h, count in clips.values():
                image = pygame.image.load(art.ROOT / path)
                self.assertEqual(image.get_size(), (w * count, h), path)
        for skin, (path, (w,h), rows, clips) in art.DIRECTIONAL.items():
            cols, lines = art.GRID_SIZE[skin]
            self.assertEqual(pygame.image.load(path).get_size(), (cols*w, lines*h))
            self.assertEqual(len(set(rows)), 8 if skin=="ravager" else 4)
            for start, count in clips.values():
                self.assertGreater(count, 0)
                for row in rows:
                    self.assertLessEqual(row + (start+count-1)//cols, lines-1)
        w,h,n,rows = art.KNIGHT_GRID
        for path, size in [(art.GATE,(160,59)), (art.MOSS,(576,384)), (art.ATLAS,(320,320)), (art.TOWER,(512,384)),
                           (art.CASTLE,(2560,416)),
                           *((p,(w*n,h*rows)) for p in art.KNIGHT_FILES.values())]:
            self.assertEqual(pygame.image.load(path).get_size(), size)

    def test_animation_states(self):
        from last_echo.moon_visuals import tower_source
        for slot in (*art.TOWER_IDLE,*art.TOWER_ATTACK,art.TOWER_RUIN):
            self.assertTrue(tower_source(slot).get_bounding_rect())
        warm_actors(art.ACTORS, 1)
        for skin, config in art.ACTORS.items():
            for direction in range(8 if skin in ("sentinel","ravager") else 4):
                enemy = Enemy(1,1,15)
                enemy.kind = skin
                enemy.skin = skin
                enemy.sprite_direction = direction
                enemy.pattern = 1 + direction % 3
                controller = EnemyAnimations()
                for state in ("idle","walk","windup","attack","recover","hurt","die"):
                    enemy.visual_direction = (int(state != "idle"),0)
                    enemy.attack_phase = state if state in ("windup","attack","recover") else "ready"
                    enemy.hit_flash = .1 if state=="hurt" else 0
                    controller.update([] if state=="die" else [enemy], .01)
                    pose = controller.departed[0] if state=="die" else controller.pose_for(enemy)
                    self.assertEqual(pose.state,state)
                    image = enemy_image(pose,config[1])
                    self.assertIs(image,enemy_image(pose,config[1]))
                    self.assertTrue(image.get_bounding_rect(), (skin,direction,state))

    def test_seeded_room(self):
        g = Game(42,15)
        self.assertEqual(set(art.ACTORS), {e.skin for e in g.enemies})
        self.assertFalse(set(g.traps) & {(e.x,e.y) for e in g.enemies})
        a, b = [RenderMap(g.generator,42) for _ in range(2)]
        self.assertEqual(a.floor_styles,b.floor_styles)
        self.assertEqual(a.wall_styles,b.wall_styles)
        self.assertEqual(set(range(7)), {v[0] for v in a.floor_styles.values()})
