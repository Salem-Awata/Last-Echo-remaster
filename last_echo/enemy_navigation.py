"""Choose nearby walkable navigation goals for different enemy silhouettes."""
import math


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
    return nearest_open(grid, x, y)
