"""Flying pellets and the shotgun prototype. Lab only."""
import math
import random
import unittest
from types import SimpleNamespace

import pygame

import last_echo_game as lg
from last_echo.grid_flags import CellFlags
from tests.test_weapon_lab import LabCase
from tools import projectiles as fly, shotgun_lab as shotgun
from tools.projectiles import Pellet


class Room:
    """Open floor with one or more square walls."""

    def __init__(self, *walls):
        self.walls = walls

    def is_walkable(self, x, y):
        return (x, y) not in self.walls

    def flag_at(self, x, y):
        return None


def target(x, y, radius=.25):
    return SimpleNamespace(x=x, y=y, radius=radius)


def ends(pellets, dt, grid=Room(), enemies=(), seconds=1.0):
    """Fly for some time in equal frames and collect every end."""
    result = []
    for _ in range(round(seconds/dt)):
        pellets = fly.fly(pellets, dt, grid, lambda: enemies,
                          lambda p, kind, thing: result.append((p.number, kind, round(p.flown, 6))))
    return result, pellets


RATES = 30, 60, 120, 240


class SweepTests(unittest.TestCase):
    def test_nothing_is_skipped_in_a_long_frame(self):
        for dt in (1/240, 1/60, .05, 1.0):
            self.assertEqual(ends([Pellet(0, 0, 1, 0, 14, 3)], dt, enemies=[target(2, 0, .05)])[0],
                             [(0, "enemy", 1.9)], dt)
            self.assertEqual(ends([Pellet(0, 0, 1, 0, 14, 3)], dt, Room((2, 0)))[0], [(0, "wall", 1.45)], dt)

    def test_range_ends_exactly(self):
        for dt in (1/120, 1/30, 1.0):
            result, left = ends([Pellet(0, 0, 0, 1, 14, 3)], dt)
            self.assertEqual((result, left), ([(0, "range", 3)], []))
        self.assertEqual(ends([Pellet(0, 0, 1, 0, 14, 1.6)], 1.0, enemies=[target(2, 0, .25)])[0], [(0, "range", 1.6)])

    def test_corners_are_round_for_the_pellet(self):
        # The wall's corner is at (.5, .5). The pellet flies along the diagonal beside it.
        k = math.sqrt(.5)
        for gap, hit in ((.049, True), (.051, False)):
            start = .5-2*k+gap*k, .5+2*k+gap*k          # Passes the corner at exactly this gap.
            found = fly.wall_contact(Room((0, 0)), Pellet(*start, k, -k, 14, 9), 4)
            self.assertEqual(found is not None, hit, gap)
        # Straight past the side: touching is a hit, a hair further is not.
        for y, hit in ((.549, True), (.551, False)):
            self.assertEqual(fly.wall_contact(Room((2, 0)), Pellet(0, y, 1, 0, 14, 9), 5) is not None, hit)

    def test_a_wall_protects_what_is_behind_it(self):
        result, _ = ends([Pellet(0, 0, 1, 0, 14, 3)], .2, Room((1, 0)), [target(2, 0)])
        self.assertEqual(result, [(0, "wall", .45)])
        result, _ = ends([Pellet(0, 0, 1, 0, 14, 3)], .2, Room((2, 0)), [target(1, 0)])
        self.assertEqual(result, [(0, "enemy", .7)])

    def test_sweep_agrees_with_tiny_steps(self):
        luck = random.Random(3)
        for _ in range(300):
            angle, enemy = luck.uniform(0, math.tau), target(luck.uniform(-2, 2), luck.uniform(-2, 2))
            pellet = Pellet(0, 0, math.cos(angle), math.sin(angle), 14, 3)
            grid = Room((luck.randint(1, 2), luck.randint(-1, 2)))
            distance, kind, _ = fly.first_contact(grid, [enemy], pellet, 3)
            wanted = 3, None
            for i in range(3001):
                x, y = pellet.dx*i/1000, pellet.dy*i/1000
                wx, wy = grid.walls[0]
                if math.hypot(max(0, abs(x-wx)-.5), max(0, abs(y-wy)-.5)) <= .05:
                    wanted = i/1000, "wall"
                    break
                if math.hypot(x-enemy.x, y-enemy.y) <= .30:
                    wanted = i/1000, "enemy"
                    break
            if kind != wanted[1]:       # Only a graze shorter than one tiny step may differ.
                self.assertIsNone(wanted[1])
                near = Pellet(0, 0, pellet.dx, pellet.dy, 14, 3, radius=.0499)
                self.assertNotEqual(fly.first_contact(grid, [enemy], near, 3)[1], kind)
            else:
                self.assertAlmostEqual(distance, wanted[0], delta=.0011)


class GunTests(unittest.TestCase):
    def test_same_shots_at_every_update_rate(self):
        plans = []
        for rate in (30, 60, 120):
            gun, shots = shotgun.Gun(), []
            for tick in range(6*rate):
                shots += [(tick+1)/rate-left for left in gun.step(1/rate, held=tick < 5*rate, pressed=tick == 0)]
            plans.append(([round(s, 6) for s in shots], gun.shells))
        self.assertEqual(plans[0], plans[1])
        self.assertEqual(plans[1], plans[2])
        # A held button empties the gun and then waits for the full reload.
        self.assertEqual(plans[0][0][:5], [0, .55, 1.1, 1.65, 3.25])

    def test_one_long_frame_loses_nothing(self):
        gun = shotgun.Gun()
        self.assertEqual([round(2-t, 6) for t in gun.step(2, held=True, pressed=True)], [0, .55, 1.1, 1.65])

    def test_reload_can_be_broken_off(self):
        gun = shotgun.Gun()
        gun.shells = 1
        gun.step(.1, reload=True)
        gun.step(.35)                               # One shell is in, the next one is started.
        self.assertEqual((gun.shells, round(gun.loading, 6)), (2, .35))
        self.assertEqual(gun.step(.01, held=True), [])                  # Holding does not break it off,
        self.assertEqual(len(gun.step(.01, held=True, pressed=True)), 1)       # a new press does.
        self.assertEqual((gun.shells, gun.loading), (1, None))          # The loaded shell was kept.

    def test_dash_restarts_only_the_shell_in_hand(self):
        gun = shotgun.Gun()
        gun.shells = 2
        gun.step(.3, reload=True)
        gun.step(.15, dashing=True)
        self.assertEqual((gun.shells, gun.loading), (2, .4))
        gun.step(.41)
        self.assertEqual(gun.shells, 3)

    def test_empty_and_early_presses(self):
        gun = shotgun.Gun()
        gun.shells, gun.loading = 0, .4
        self.assertEqual(gun.step(.1, pressed=True), [])                # Too early, forgotten later.
        self.assertEqual(gun.step(.31), [])
        self.assertEqual(gun.shells, 1)
        gun = shotgun.Gun()
        gun.step(.4, pressed=True)
        self.assertEqual([round(t, 6) for t in gun.step(.2, pressed=True)], [.05])     # A bit early is kept.

    def test_fan_is_fixed_and_inside_the_spread(self):
        state = random.getstate()
        spec = shotgun.GUN
        first = shotgun.fan(spec, 1, 42, 7)
        self.assertEqual(first, shotgun.fan(spec, 1, 42, 7))
        self.assertNotEqual(first, shotgun.fan(spec, 1, 42, 8))
        self.assertEqual(state, random.getstate())
        for shot in range(200):
            self.assertTrue(all(abs(a) <= math.radians(spec.spread) for a in shotgun.fan(spec, 0, 42, shot)))


class RateTests(unittest.TestCase):
    """The two defects of Q06: moving targets and the exact end of the range."""

    def cross(self, rate, side, speed, reach=3, radius=.1, grid=Room()):
        """One pellet along +x, one target one cell ahead that walks along -y."""
        enemy, pellets, result = target(1, side, radius), [Pellet(0, 0, 1, 0, 14, reach)], []
        for tick in range(rate):
            enemy.y = side-speed*(tick+1)/rate
            pellets = fly.fly(pellets, 1/rate, grid, lambda: [enemy],
                              lambda p, kind, thing: result.append((kind, round(p.flown, 6))),
                              lambda e: (0, -speed/rate))
        self.assertEqual(pellets, [])
        return result

    def test_moving_target_agrees_with_the_exact_answer(self):
        seen = set()
        for speed in (0, 6, 12, 21):
            for side in (i*.05-.3 for i in range(46)):
                # Solve |pellet - target| = .15 for the time.
                a, b, c = 14**2+speed**2, -2*(14+speed*side), 1+side**2-.15**2
                root = b*b-4*a*c
                flown = 14*(-b-math.sqrt(root))/(2*a) if root >= 0 else None
                wanted = [("range", 3)] if flown is None or not 0 <= flown <= 3 else [("enemy", round(flown, 6))]
                seen.add(wanted[0][0])
                for rate in RATES:
                    self.assertEqual(self.cross(rate, side, speed), wanted, (speed, side, rate))
        self.assertEqual(seen, {"range", "enemy"})

    def test_the_reported_crossing(self):
        for rate in RATES:
            self.assertEqual(self.cross(rate, .07, 6), [("range", 3)], rate)
            self.assertEqual(self.cross(rate, .40, 6)[0][0], "enemy", rate)      # This one really meets.

    def test_the_end_of_the_range_is_included(self):
        for rate in RATES:
            for start in (0, 7.0, 65.3):
                for far, wanted in ((-1e-6, "enemy"), (0, "enemy"), (1e-6, "range")):
                    enemy = target(start+3+.26+.05+far, 0, .26)
                    result, left = ends([Pellet(start, 0, 1, 0, 14, 3)], 1/rate, enemies=[enemy])
                    self.assertEqual((len(result), result[0][1], left), (1, wanted, []), (rate, start, far))
                    # A wall follows the same rule: its side is at 2.5, less the pellet's radius.
                    result, _ = ends([Pellet(0, 0, 1, 0, 14, 2.45-far)], 1/rate, Room((3, 0)))
                    self.assertEqual([r[1] for r in result], ["wall" if far <= 0 else "range"], (rate, far))

    def test_a_wall_wins_a_tie_despite_rounding(self):
        for rate in RATES:
            for radius in (.1, .125, .25, .26, .3, .35):
                result, _ = ends([Pellet(0, 0, 1, 0, 14, 3)], 1/rate, Room((1, 0)), [target(.5+radius, 0, radius)])
                self.assertEqual([r[1] for r in result], ["wall"], (rate, radius))

    def test_a_walking_target_is_touched_where_it_is_and_keeps_walking(self):
        enemy, seen = target(1, 0, .1), []
        enemy.y = -.6                       # It walked from .6 to -.6 in this one long frame.

        def push(pellet, kind, thing):
            seen.append(math.hypot(thing.x-pellet.x, thing.y-pellet.y))
            thing.x += .2
        fly.fly([Pellet(0, 0, 1, 0, 10, 3)], .2, Room(), lambda: [enemy], push, lambda e: (0, -1.2))
        self.assertAlmostEqual(seen[0], .15)
        self.assertAlmostEqual(enemy.x, 1.2)
        self.assertAlmostEqual(enemy.y, -.6)


class ShotgunGameTests(LabCase):
    def run_scene(self, scene, rate, seconds=2.0, whole=False):
        game = shotgun.ShotgunGame(scene)
        p = game.player
        aim = game.enemies[0].x, game.enemies[0].y
        for tick in range(round(seconds*rate)):
            if whole:
                game.update(1/rate, (0, 0), tick < rate, aim)
            else:                   # The targets stand still.
                game.update_player(1/rate, (0, 0), tick < rate, aim)
                game.fly_pellets(1/rate)
        return game

    def test_same_hits_at_every_update_rate(self):
        for scene in shotgun.SCENES:
            for whole in (False, True):
                if whole and scene != "corner":     # Targets that walk back move once per frame.
                    continue
                logs = [self.run_scene(scene, rate, whole=whole).log for rate in (30, 60, 120)]
                self.assertTrue(logs[0])
                self.assertEqual(logs[0], logs[1], scene)
                self.assertEqual(logs[1], logs[2], scene)

    def test_walking_targets_are_hit_alike_at_every_update_rate(self):
        logs = []
        for rate in RATES:
            game = shotgun.ShotgunGame("shield")
            p, game.enemies = game.player, []
            for kind, x, y in (("sentinel", 1.6, -.25), ("brute", 1.8, .45), ("stalker", 2.6, 0)):
                enemy = game.place(kind, p.x+x, p.y+y)
                enemy.home = enemy.x, enemy.y-1000
            for tick in range(rate//2):     # One shot. Between two shots a push may last one frame longer.
                game.update(1/rate, (0, 0), tick == 0, (p.x+4, p.y))
            logs.append([(e["pellet"], e["end"], round(e["flown"], 3), e["damage"]) for e in game.log])
        self.assertTrue({"enemy", "shield"} <= {e[1] for e in logs[0]}, logs[0])
        for log in logs[1:]:
            self.assertEqual(log, logs[0])

    def test_every_pellet_is_counted_once(self):
        for scene in shotgun.SCENES:
            game = self.run_scene(scene, 60)
            self.assertEqual(sorted((e["shot"], e["pellet"]) for e in game.log),
                             [(s, n) for s in range(1, game.gun.shots+1) for n in range(6)])
            shot = shotgun.last_shot(game)
            self.assertEqual(sum(shot[k] for k in ("enemy", "shield", "wall", "range", "air")), 6)

    def test_damage_in_the_log_is_the_health_lost(self):
        game = shotgun.ShotgunGame("shield")
        everyone = list(game.enemies)
        health = sum(e.health for e in everyone)
        target = everyone[1]
        for tick in range(60):
            game.update_player(1/60, (0, 0), tick == 0, (target.x, target.y))
            game.fly_pellets(1/60)
        self.assertAlmostEqual(sum(e["damage"] for e in game.log), health-sum(max(0, e.health) for e in everyone), places=4)

    def test_wall_and_shield_stop_pellets(self):
        game = self.run_scene("corner", 60, 1)
        self.assertEqual({e["end"] for e in game.log if abs(e["pellet"]-2.5) < 1}, {"wall"})
        game = self.run_scene("shield", 60, 1)
        self.assertIn("shield", {e["end"] for e in game.log})
        self.assertEqual(sum(e["damage"] for e in game.log), 0)

    def test_the_sword_never_swings(self):
        game = shotgun.ShotgunGame()
        for tick in range(120):         # update() stores the press for the sword before we see it.
            game.update(1/60, (0, 0), tick % 20 < 10, (game.player.x+4, game.player.y))
            self.assertEqual(game.player.attack_time, 0)

    def test_closer_is_much_better(self):
        rows = [line.split("|") for line in shotgun.by_distance(10).splitlines() if line.startswith("| ")][1:]
        damage = [float(r[3]) for r in rows]
        self.assertEqual(damage, sorted(damage, reverse=True))
        self.assertGreater(damage[1], 2*damage[3])
        self.assertEqual(damage[-1], 0)

    def test_drawing_changes_no_rule(self):
        def state(game):
            return ([(p.x, p.y, p.left) for p in game.pellets], game.log, game.gun.__dict__,
                    [(e.x, e.y, e.health) for e in game.enemies], random.getstate())
        game = self.run_scene("range", 60, .1)
        before = repr(state(game))
        render = shotgun.lab.lab_map(game)
        for clean in (True, False):
            shotgun.draw(game, render, shotgun.camera(game), 0, True, clean)
        self.assertEqual(repr(state(game)), before)
        picture = pygame.image.tobytes(lg.screen, "RGB")
        shotgun.draw(game, render, shotgun.camera(game), 0, False, True)
        self.assertNotEqual(pygame.image.tobytes(lg.screen, "RGB"), picture)

    def test_a_pellet_beside_cover_still_counts(self):
        # The live line-of-sight test looks at whole cells. The flight itself is exact.
        game = shotgun.ShotgunGame("shield")
        p, game.enemies = game.player, []
        game.grid.set_flag(round(p.x)+1, round(p.y)+1, CellFlags("cover", True, True, False))
        enemy = game.place("stalker", p.x+1, p.y+.3)
        for tick in range(30):
            game.update_player(1/60, (0, 0), tick == 0, (enemy.x, enemy.y))
            game.fly_pellets(1/60)
        self.assertGreater(enemy.hits, 0)


if __name__ == "__main__":
    unittest.main()
