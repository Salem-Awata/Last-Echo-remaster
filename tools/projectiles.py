"""Small flying circles that cannot skip a target or a wall. Lab only, not used by the game.

All positions are grid cells and all times seconds. A pellet moves along a straight line.
Instead of testing where it is after each frame, we ask how far it can fly before its
circle first touches something. So a slow frame gives the same hits as a fast one.

A target that walks during the frame is followed along its own straight line, so both are
compared at the same moment. The end of the range still counts: touching a target or a wall
at exactly the last bit of the range is a hit. TINY only absorbs rounding.
"""
from dataclasses import dataclass, field
import math

from last_echo.collision import cell_half_size, slide_move

TINY = 1e-9


@dataclass
class Pellet:
    x: float
    y: float
    dx: float                   # Unit direction.
    dy: float
    speed: float
    left: float                 # Cells it may still fly.
    radius: float = .05
    delay: float = 0            # Seconds until it leaves the barrel, inside this frame.
    flown: float = 0
    shot: int = 0
    number: int = 0
    trail: list = field(default_factory=list)       # Corner points of this frame's path, for drawing.


def circle_contact(x, y, dx, dy, cx, cy, radius):
    """Distance along the ray to a circle, 0 when already inside, None when it misses."""
    ox, oy = cx-x, cy-y
    if ox*ox+oy*oy <= radius*radius:
        return 0.0
    along = ox*dx+oy*dy
    if along <= 0:
        return None
    side = radius*radius-(ox*ox+oy*oy-along*along)
    return along-math.sqrt(side) if side >= 0 else None


def rect_contact(x, y, dx, dy, left, top, right, bottom):
    """Distance along the ray to a rectangle, 0 when already inside, None when it misses."""
    near, far = 0.0, math.inf
    for at, step, low, high in ((x, dx, left, right), (y, dy, top, bottom)):
        if abs(step) < TINY:
            if not low < at < high:
                return None
            continue
        a, b = sorted(((low-at)/step, (high-at)/step))
        near, far = max(near, a), min(far, b)
    return near if near < far else None


def box_contact(x, y, dx, dy, cx, cy, half, radius):
    """A flying circle against a square cell: the square grown by the radius, with round corners."""
    found = [rect_contact(x, y, dx, dy, cx-half-radius, cy-half, cx+half+radius, cy+half),
             rect_contact(x, y, dx, dy, cx-half, cy-half-radius, cx+half, cy+half+radius)]
    found += [circle_contact(x, y, dx, dy, cx+a*half, cy+b*half, radius) for a in (-1, 1) for b in (-1, 1)]
    return min((f for f in found if f is not None), default=None)


def wall_contact(grid, pellet, limit):
    """First obstacle within limit cells, as (distance, cell), or None."""
    x, y, r = pellet.x, pellet.y, pellet.radius
    ex, ey, best = x+pellet.dx*limit, y+pellet.dy*limit, None
    for cx in range(math.floor(min(x, ex)-r+.5), math.floor(max(x, ex)+r+.5)+1):
        for cy in range(math.floor(min(y, ey)-r+.5), math.floor(max(y, ey)+r+.5)+1):
            half = cell_half_size(grid, cx, cy)
            at = half and box_contact(x, y, pellet.dx, pellet.dy, cx, cy, half, r)
            if half and at is not None and at <= limit and (best is None or at < best[0]):
                best = at, (cx, cy)
    return best


def standing(enemy):
    """The default for targets that do not move during the frame."""
    return 0.0, 0.0


def target_contact(pellet, x, y, drift_x, drift_y, radius):
    """Cells the pellet flies until it touches a target, or None.

    The target is at (x, y) when the pellet starts and drifts this far for each cell flown.
    Seen from the target only the difference of the two movements counts.
    """
    dx, dy = pellet.dx-drift_x, pellet.dy-drift_y
    pace = math.hypot(dx, dy)
    if pace < TINY:             # Both move alike, so only a touch from the start counts.
        return 0.0 if math.hypot(x-pellet.x, y-pellet.y) <= radius else None
    at = circle_contact(pellet.x, pellet.y, dx/pace, dy/pace, x, y, radius)
    return None if at is None else at/pace


def first_contact(grid, enemies, pellet, limit, path=None):
    """What stops the pellet within limit cells: (distance, kind, thing). A wall wins a tie.

    path(enemy) gives its place when the pellet starts and its drift, see target_contact.
    """
    wall = wall_contact(grid, pellet, limit+TINY)
    best = (wall[0], "wall", wall[1]) if wall else None
    for enemy in enemies:
        x, y, drift_x, drift_y = path(enemy) if path else (enemy.x, enemy.y, 0.0, 0.0)
        radius = enemy.radius+pellet.radius
        # Most targets are too far away for this frame. Skip them before the exact test.
        if (abs(x-pellet.x) > radius+TINY+limit*(1+abs(drift_x)) or
                abs(y-pellet.y) > radius+TINY+limit*(1+abs(drift_y))):
            continue
        at = target_contact(pellet, x, y, drift_x, drift_y, radius)
        if at is not None and at <= limit+TINY and (best is None or at < best[0]-TINY):
            best = at, "enemy", enemy
    return (min(best[0], limit), *best[1:]) if best else (limit, None, None)


def fly(pellets, dt, grid, targets, landed, moved=standing):
    """Move every pellet by dt seconds and call landed(pellet, kind, thing) for each end.

    Ends are handled in the order in which they happen, because a hit can push or kill
    an enemy that another pellet is about to reach. targets() returns the living enemies.
    kind is "enemy", "wall" or "range". Returns the pellets still in the air.

    Call this after the enemies have moved. enemy.x and enemy.y are then its place at the end
    of the frame, and moved(enemy) returns the (x, y) cells it walked during these dt seconds.
    While landed() runs, the enemy stands where it was touched.
    """
    for pellet in pellets:
        pellet.trail = [(pellet.x, pellet.y)]
    flying, now = list(pellets), 0.0

    def still_to_walk(enemy, at):
        """The part of its walk that is left at this moment of the frame."""
        x, y = moved(enemy)
        part = max(0, 1-at/dt) if dt else 0
        return x*part, y*part

    while flying:
        enemies, first = targets(), None
        for pellet in flying:
            start = now+pellet.delay

            def path(enemy):
                x, y = moved(enemy)
                if not x and not y:
                    return enemy.x, enemy.y, 0.0, 0.0
                rest_x, rest_y = still_to_walk(enemy, start)
                cells = dt*pellet.speed or 1
                return enemy.x-rest_x, enemy.y-rest_y, x/cells, y/cells
            limit = min(pellet.left, max(0, dt-start)*pellet.speed)
            if limit >= pellet.left-TINY:       # The range ends in this frame, at the same place at every rate.
                limit = pellet.left
            distance, kind, thing = first_contact(grid, enemies, pellet, limit, path)
            if kind is None and limit == pellet.left:
                kind = "range"
            if kind:
                at = pellet.delay+distance/pellet.speed
                if first is None or at < first[0]-TINY:
                    first = at, pellet, kind, thing
        step = min(first[0], dt-now) if first else dt-now
        for pellet in flying:
            path_length = max(0, step-pellet.delay)*pellet.speed
            pellet.delay = max(0, pellet.delay-step)
            pellet.x, pellet.y = pellet.x+pellet.dx*path_length, pellet.y+pellet.dy*path_length
            pellet.left, pellet.flown = pellet.left-path_length, pellet.flown+path_length
            pellet.trail.append((pellet.x, pellet.y))
        now += step
        if not first:
            break
        _, pellet, kind, thing = first
        flying.remove(pellet)
        rest = still_to_walk(thing, now) if kind == "enemy" else (0, 0)
        if any(rest):
            thing.x, thing.y = thing.x-rest[0], thing.y-rest[1]
        landed(pellet, kind, thing)
        if any(rest):           # The hit may have pushed it, so the rest of its walk starts there.
            thing.x, thing.y = slide_move(grid, thing.x, thing.y, *rest, thing.radius)
    return flying
