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


def can_stand(grid, x, y, radius):
    """Check only the cells touched by the actor's bounding circle."""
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
    for _ in range(steps):
        if can_stand(grid, x + dx, y, radius):
            x += dx
        if can_stand(grid, x, y + dy, radius):
            y += dy
    return x, y
