"""Circle against nearby grid boxes. All coordinates are in tile units."""
import math

from last_echo.constants import PROP_HALF_SIZE


def cell_half_size(grid, x, y):
    """Return zero for open cells, otherwise the obstacle half width."""
    if not grid.is_walkable(x, y):
        return 0.5
    flag = grid.flag_at(x, y)
    if flag is not None and flag.blocks_move:
        return PROP_HALF_SIZE.get(flag.kind, 0.5)
    return 0.0


class GridLookup:
    """Prepared answers about one grid, so a crowd does not ask cell by cell.

    open   : cells an actor may enter, the same answer as is_traversable()
    roomy  : open cells whose eight neighbours are open too
    routes : searches already started from a goal, see enemy_navigation.next_step

    MapGrid keeps it current through set() and set_flag().
    """

    def __init__(self, grid):
        self.grid = grid
        self.routes = {}
        self.open = {(x, y) for y in range(grid.height) for x in range(grid.width)
                     if grid.is_traversable(x, y)}
        self.roomy = {cell for cell in self.open if self.has_room(*cell)}

    def has_room(self, x, y):
        return all((x + dx, y + dy) in self.open for dy in (-1, 0, 1) for dx in (-1, 0, 1))

    def refresh(self, x, y):
        """One cell changed. Only its neighbourhood and the routes can differ."""
        (self.open.add if self.grid.is_traversable(x, y) else self.open.discard)((x, y))
        for cy in range(y - 1, y + 2):
            for cx in range(x - 1, x + 2):
                (self.roomy.add if self.has_room(cx, cy) else self.roomy.discard)((cx, cy))
        self.routes.clear()


def can_stand(grid, x, y, radius):
    """Check only the cells touched by the actor's bounding circle."""
    # A circle narrower than a cell cannot reach past the direct neighbours.
    lookup = getattr(grid, "lookup", None)
    if (lookup is not None and radius < 0.5
            and (math.floor(x + 0.5), math.floor(y + 0.5)) in lookup.roomy):
        return True
    left = math.floor(x - radius + 0.5)
    right = math.floor(x + radius + 0.5)
    top = math.floor(y - radius + 0.5)
    bottom = math.floor(y + radius + 0.5)
    for cy in range(top, bottom + 1):
        for cx in range(left, right + 1):
            half = cell_half_size(grid, cx, cy)
            if not half:
                continue
            dx = max(abs(x - cx) - half, 0)
            dy = max(abs(y - cy) - half, 0)
            if dx * dx + dy * dy < radius * radius:
                return False
    return True


def slide_move(grid, x, y, dx, dy, radius):
    """Move each axis separately so a blocked axis can slide along a wall."""
    # Small steps prevent a fast dash from jumping across a thin obstacle.
    steps = max(1, math.ceil(max(abs(dx), abs(dy)) / 0.1))
    dx, dy = dx / steps, dy / steps
    floor = math.floor
    lookup = getattr(grid, "lookup", None)
    roomy = lookup.roomy if lookup is not None and radius < 0.5 else ()
    for _ in range(steps):
        # Open surroundings need no call, the same shortcut as in can_stand.
        if ((floor(x + dx + 0.5), floor(y + 0.5)) in roomy
                or can_stand(grid, x + dx, y, radius)):
            x += dx
        if ((floor(x + 0.5), floor(y + dy + 0.5)) in roomy
                or can_stand(grid, x, y + dy, radius)):
            y += dy
    return x, y
