"""Choose nearby walkable navigation goals for different enemy silhouettes."""
import math
from collections import deque


def nearest_open(grid, x, y):
    cx, cy = round(x), round(y)
    if grid.is_traversable(cx, cy):
        return cx, cy
    candidates = [(cx + dx, cy + dy)
                  for dy in range(-2, 3) for dx in range(-2, 3)
                  if grid.is_traversable(cx + dx, cy + dy)]
    if not candidates:
        return None
    return min(candidates, key=lambda p: (p[0] - x) ** 2 + (p[1] - y) ** 2)


def _walkable(walkable, cell):
    if hasattr(walkable, "is_traversable"):
        return walkable.is_traversable(*cell)
    try:
        return walkable(*cell)
    except TypeError:
        return walkable(cell)


ROUTES_KEPT = 64  # Goals remembered per grid. A crowd shares far fewer at a time.


def _shared_next_step(start, goal, lookup):
    """next_step() that continues the search an earlier enemy began from this goal.

    The search runs outward from the goal, so the step it finds for a tile does not
    depend on who asked first.
    """
    routes, open_cells = lookup.routes, lookup.open
    if goal not in open_cells:
        return None
    route = routes.pop(goal, None) or ({goal: None}, deque([goal]))
    routes[goal] = route  # Last used stays longest.
    if len(routes) > ROUTES_KEPT:
        del routes[next(iter(routes))]
    came, queue = route
    while queue and start not in came:
        cell = queue.popleft()
        x, y = cell
        for n in ((x+1, y), (x-1, y), (x, y+1), (x, y-1)):
            if n in open_cells and n not in came:
                came[n] = cell
                queue.append(n)
    return came.get(start)


def next_step(start, goal, walkable):
    """Return the next tile from start toward goal, or None if unreachable."""
    lookup = getattr(walkable, "lookup", None)
    if lookup is not None:
        return _shared_next_step(start, goal, lookup)
    if not _walkable(walkable, goal):
        return None
    came = {goal: None}
    queue = deque([goal])
    while queue:
        x, y = queue.popleft()
        if (x, y) == start:
            return came[start]
        for n in ((x+1, y), (x-1, y), (x, y+1), (x, y-1)):
            if n not in came and _walkable(walkable, n):
                came[n] = (x, y)
                queue.append(n)
    return None


def reachable(grid, start, goal):
    if start == goal:
        return grid.is_traversable(*start)
    if not grid.is_traversable(*start) or not grid.is_traversable(*goal):
        return False
    return next_step(start, goal, grid) is not None


def closest_step(start, goal, walkable):
    """First tile toward the reachable tile nearest an unreachable goal."""
    if not _walkable(walkable, start):
        return None
    queue = deque([start])
    first = {start: None}
    best = start
    best_distance = (start[0] - goal[0]) ** 2 + (start[1] - goal[1]) ** 2
    while queue:
        x, y = queue.popleft()
        for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if n in first or not _walkable(walkable, n):
                continue
            first[n] = n if (x, y) == start else first[(x, y)]
            distance = (n[0] - goal[0]) ** 2 + (n[1] - goal[1]) ** 2
            if distance < best_distance:
                best, best_distance = n, distance
            queue.append(n)
    return first[best]


def navigation_goal(grid, enemy, player):
    dx, dy = enemy.x - player.x, enemy.y - player.y
    distance = math.hypot(dx, dy)
    if distance < 0.001:
        dx, dy, distance = 1, 0, 1
    ux, uy = dx / distance, dy / distance
    if enemy.kind == "ranger":
        # Approach or retreat toward a ring around the player.
        x, y = player.x + ux * 4, player.y + uy * 4
    elif enemy.kind == "phantom":
        # Approach from a side. Choose the side from the spawn position.
        side = 1 if (enemy.start_x - player.x) * uy - (enemy.start_y - player.y) * ux >= 0 else -1
        x, y = player.x - uy * 3 * side, player.y + ux * 3 * side
    else:
        x, y = player.x, player.y
    goal = nearest_open(grid, x, y)
    if goal is None:
        return None
    start = nearest_open(grid, enemy.x, enemy.y)
    if start is not None and not reachable(grid, start, goal):
        return nearest_open(grid, player.x, player.y)
    return goal
