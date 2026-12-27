"""The prepared grid answers and the tiled separation match the plain rules exactly."""
import math
import random
from types import SimpleNamespace
import unittest

from last_echo.collision import GridLookup, can_stand, slide_move
from last_echo.echo_mind import separate
from last_echo.enemy_navigation import ROUTES_KEPT, next_step
from last_echo.grid_flags import CellFlags
from last_echo.mapgen import MapGrid, ROOM
from last_echo.npc_states import clear_view
from last_echo.steel_tactics import _clear_route

KINDS = "wall", "pillar", "cover", "destructible_crate", "hazard"


def make_grid(rng, size=18):
    grid = MapGrid(size, size, ROOM)
    for _ in range(size*size//6):
        change(grid, rng)
    return grid


def change(grid, rng):
    x, y = rng.randrange(grid.width), rng.randrange(grid.height)
    kind = rng.choice(KINDS+(None, "empty"))
    if kind == "empty":
        grid.set(x, y, 0)
    else:
        grid.set_flag(x, y, kind and CellFlags(kind, kind != "hazard", False, False))


def plain(grid):
    """The same grid without prepared answers, so callers ask cell by cell."""
    return SimpleNamespace(is_walkable=grid.is_walkable, flag_at=grid.flag_at,
                           is_traversable=grid.is_traversable)


def separate_plain(grid, enemies, dt):
    """Every pair in list order, as the rule was first written."""
    for i, a in enumerate(enemies):
        for b in enemies[i+1:]:
            dx, dy = a.x-b.x, a.y-b.y
            gap, d = a.radius+b.radius+.055, math.hypot(dx, dy)
            if abs(dx) >= gap or abs(dy) >= gap or d >= gap:
                continue
            ux, uy = (dx/d, dy/d) if d else (1, 0)
            step = min(2*dt, (gap-d)*.5)
            for e, sign in ((a, 1), (b, -1)):
                if e.attack_phase in ("ready", "recover", "attack"):
                    e.x, e.y = slide_move(grid, e.x, e.y, sign*step*ux, sign*step*uy, e.radius)


class CrowdLookupTests(unittest.TestCase):
    def test_standing_moving_and_seeing(self):
        rng = random.Random(1)
        for _ in range(12):
            grid = make_grid(rng)
            slow = plain(grid)
            for _ in range(400):
                # Halves and tile edges are the cases where rounding could differ.
                x, y = (rng.choice((rng.uniform(-1, 18), rng.randrange(-2, 37)/2)) for _ in "xy")
                u, v = x+rng.uniform(-4, 4), y+rng.uniform(-4, 4)
                radius = rng.choice((.2, .26, .4, .49, .5, .63, 1.2))
                self.assertEqual(can_stand(grid, x, y, radius), can_stand(slow, x, y, radius))
                self.assertEqual(slide_move(grid, x, y, u-x, v-y, radius),
                                 slide_move(slow, x, y, u-x, v-y, radius))
                self.assertEqual(clear_view(grid, x, y, u, v), clear_view(slow, x, y, u, v))
                enemy = SimpleNamespace(x=x, y=y, radius=radius)
                self.assertEqual(_clear_route(grid, enemy, (u, v)), _clear_route(slow, enemy, (u, v)))

    def test_shared_routes(self):
        rng = random.Random(2)
        for _ in range(6):
            grid = make_grid(rng)
            goals = [(rng.randrange(18), rng.randrange(18)) for _ in range(ROUTES_KEPT+20)]
            for _ in range(500):
                start, goal = (rng.randrange(-1, 19), rng.randrange(-1, 19)), rng.choice(goals)
                self.assertEqual(next_step(start, goal, grid), next_step(start, goal, plain(grid)))
                self.assertLessEqual(len(grid.lookup.routes), ROUTES_KEPT)

    def test_a_changed_cell_updates_the_answers(self):
        rng = random.Random(3)
        grid = make_grid(rng)
        for _ in range(300):
            next_step((rng.randrange(18), 5), (9, 9), grid)
            change(grid, rng)
            fresh = GridLookup(grid)
            self.assertEqual((grid.lookup.open, grid.lookup.roomy, grid.lookup.routes),
                             (fresh.open, fresh.roomy, {}))

    def test_separation_keeps_the_order_of_every_push(self):
        rng = random.Random(4)
        moved = 0
        for count in (0, 1, 2, 40, 150):
            grid = make_grid(rng)
            crowd = [SimpleNamespace(x=rng.uniform(5, 9), y=rng.uniform(5, 9),
                                     radius=rng.choice((.2, .26, .3, .63)),
                                     attack_phase=rng.choice(("ready", "windup", "attack", "recover")))
                     for _ in range(count)]
            if count > 2:
                crowd[1].x, crowd[1].y = crowd[0].x, crowd[0].y
            other = [SimpleNamespace(**vars(e)) for e in crowd]
            before = [(e.x, e.y) for e in crowd]
            for _ in range(20):
                separate(grid, crowd, 1/60)
                separate_plain(grid, other, 1/60)
                self.assertEqual([(e.x, e.y) for e in crowd], [(e.x, e.y) for e in other])
            moved += before != [(e.x, e.y) for e in crowd]
        self.assertGreaterEqual(moved, 2)


if __name__ == "__main__":
    unittest.main()
