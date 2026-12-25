import math
import unittest

from last_echo_game import Game, Enemy, Tower
from last_echo.assets_config import ACTORS, TOWER_RUIN
from last_echo.mapgen import MapGrid, ROOM
from last_echo.npc_states import ATTACK_PROFILES


def arena(kind):
    g = Game(42, 13)
    g.grid = MapGrid(14,14,ROOM)
    g.towers = {}
    g.traps = []
    g.player.x,g.player.y = 7.,7.
    g.enemies = [Enemy(1,6,13),Enemy(1,8,13)]
    for e in g.enemies:
        e.kind = e.skin = kind
        e.radius = ACTORS[kind][2]
    return g


class RoomBot(unittest.TestCase):
    def test_roles(self):
        for kind in ACTORS:
            with self.subTest(role=kind):
                g = arena(kind)
                pair = g.enemies[:]
                warnings = {}
                recoveries = set()
                retreated = set()
                moved = set()
                hits = 0
                stacked = 0
                original = g.take_hit
                def check_hit(source,damage):
                    nonlocal hits
                    self.assertTrue(any(e.kind==source and e.attack_phase=="attack" and
                                        warnings.get(e,0)>=int(60*ATTACK_PROFILES[source][0])-1
                                        for e in g.enemies))
                    hits += 1
                    original(source,damage)
                g.take_hit = check_hit
                for i in range(360):
                    g.player.health = 100
                    old = {e:(e.x,e.y) for e in g.enemies}
                    g.update_enemies(1/60)
                    for e in old:
                        self.assertLess(math.dist(old[e],(e.x,e.y)),.23)
                        if math.dist((e.start_x,e.start_y),(e.x,e.y))>.45:
                            moved.add(e)
                        if e.attack_phase=="windup":
                            warnings[e] = warnings.get(e,0)+1
                        if e.action == "retreat":
                            retreated.add(e)
                        if e.attack_phase=="recover":
                            recoveries.add(e)
                            warnings[e] = 0
                    a,b = pair
                    stacked = stacked+1 if math.hypot(a.x-b.x,a.y-b.y)<.2 else 0
                    self.assertLess(stacked,12)
                self.assertTrue(all(e in moved for e in pair))
                if kind=="courier":
                    self.assertEqual(hits,0)
                    self.assertEqual(retreated,set(pair))
                else:
                    self.assertGreater(hits,0)
                    self.assertTrue(recoveries)

    def test_dash_and_warning(self):
        g = arena("stalker")
        p = g.player
        tower = Tower(7,8)
        tower.timer = 0
        tower.update(g,.01)
        self.assertIsNotNone(tower.target)
        hp = p.health
        p.dash_time = .1
        g.take_hit("wolf",20)
        tower.update(g,1.)
        self.assertEqual(p.health,hp)
        self.assertIsNone(tower.target)
        tower.hp = 0
        self.assertEqual(tower.frame(),TOWER_RUIN)

    def test_frontal_shield(self):
        g = arena("sentinel")
        e = g.enemies[0]
        e.x,e.y = 7.7,7
        p = g.player
        p.attack_direction = 1,0
        e.guard = -1,0
        g.apply_player_slash()
        self.assertEqual(e.health,e.max_health)
        p.slash_hits.clear()
        e.guard = 1,0
        g.apply_player_slash()
        self.assertLess(e.health,e.max_health)
