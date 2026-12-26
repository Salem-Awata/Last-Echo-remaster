"""Small navigation state machine. Coordinates are always in world space."""
import math
from last_echo.enemy_navigation import navigation_goal, nearest_open

DETECTION_DISTANCE = 15
MEMORY_SECONDS = 2.5
LEAD_TIME = 0.35
HIT_RADIUS = 0.25


def player_lead(player, dt=0.0):
    """Locked aim offset: moving players are led by their current velocity."""
    motion = getattr(player, "visual_motion", None)
    vel = getattr(player, "vel", (0.0, 0.0))
    if motion is None:
        if math.hypot(vel[0], vel[1]) <= 1e-6:
            return 0.0, 0.0
    else:
        if math.hypot(motion[0], motion[1]) <= 1e-6:
            return 0.0, 0.0
        if math.hypot(vel[0], vel[1]) <= 1e-6 and dt > 0:
            vel = (motion[0] / dt, motion[1] / dt)
    return vel[0] * LEAD_TIME, vel[1] * LEAD_TIME


def distance_to_segment(px, py, x1, y1, x2, y2):
    dx, dy = x2 - x1, y2 - y1
    length_squared = dx * dx + dy * dy
    if length_squared <= 1e-12:
        return math.hypot(px - x1, py - y1)
    t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / length_squared))
    return math.hypot(px - (x1 + dx * t), py - (y1 + dy * t))


def ranger_hit(player, start, end):
    return distance_to_segment(player.x, player.y, start[0], start[1],
                               end[0], end[1]) <= HIT_RADIUS


def ranger_lane_points(start, end, half_width=HIT_RADIUS):
    """World-space warning outline for the exact segment used by damage."""
    dx, dy = end[0] - start[0], end[1] - start[1]
    length = math.hypot(dx, dy)
    if length > 1e-6:
        nx, ny = -dy / length * half_width, dx / length * half_width
    else:
        nx, ny = 0.0, half_width
    return [(start[0] + nx, start[1] + ny),
            (end[0] + nx, end[1] + ny),
            (end[0] - nx, end[1] - ny),
            (start[0] - nx, start[1] - ny)]


def npc_goal(grid, enemy, player, dt):
    """Patrol near home, follow a seen target, then search its last position."""
    if not hasattr(enemy, "nav_state"):
        enemy.nav_state = "patrol"
        enemy.last_seen = None
        enemy.memory_left = 0.0
        enemy.patrol_time = 0.0

    distance = math.hypot(player.x - enemy.x, player.y - enemy.y)
    if distance <= DETECTION_DISTANCE:
        enemy.nav_state = "follow"
        enemy.last_seen = (player.x, player.y)
        enemy.memory_left = MEMORY_SECONDS
    elif enemy.nav_state == "follow":
        enemy.nav_state = "search"
    if enemy.nav_state == "search":
        enemy.memory_left -= dt
        if enemy.memory_left <= 0:
            enemy.nav_state = "patrol"

    if enemy.nav_state == "follow":
        return navigation_goal(grid, enemy, player)
    if enemy.nav_state == "search" and enemy.last_seen:
        return nearest_open(grid, *enemy.last_seen)

    enemy.patrol_time += dt
    # Short, predictable patrol around the spawn point.
    offsets = ((1, 0), (0, 1), (-1, 0), (0, -1))
    dx, dy = offsets[int(enemy.patrol_time / 2) % len(offsets)]
    return nearest_open(grid, enemy.start_x + dx, enemy.start_y + dy)


# Wind-up, active time, recovery, and effective distance in world tiles.
# Each creature has a different rhythm. Damage is applied once per cycle.
ATTACK_PROFILES = {
    "sentinel": (.88,.32,1.15,1.38),
    "drone": (.65,.27,.68,.94),
    "ram": (.88,.43,1.1,3.3),
    "borer": (1.25,.32,.88,2.4),
    "courier": (.38,.28,.45,1.4),  # Flight, never causes contact damage.
    "stalker": (0.32, 0.12, 0.48, 0.70),
    "brute": (0.80, 0.20, 0.85, 1.00),
    "ranger": (0.85, 0.18, 1.20, 4.60),
    "phantom": (0.48, 0.16, 0.65, 1.15),
    "ravager": (0.60, 0.20, 0.95, 1.35),
    "architect": (1.05, 0.25, 1.00, 2.10),
}


def update_attack_state(enemy, distance, dt, visible=True, profile=None):
    """Advance a single attack cycle and return True at its impact moment."""
    windup, active, recovery, reach = (
        profile or ATTACK_PROFILES.get(enemy.kind, ATTACK_PROFILES["stalker"]))
    if not hasattr(enemy, "attack_phase"):
        enemy.attack_phase = "ready"
        enemy.phase_time = 0.0
        enemy.attack_count = 0

    if enemy.attack_phase == "ready":
        if distance <= reach and visible:
            enemy.attack_phase = "windup"
            enemy.phase_time = 0.0
        return False

    enemy.phase_time += dt
    if enemy.attack_phase == "windup" and enemy.phase_time >= windup:
        enemy.attack_phase = "attack"
        enemy.phase_time = 0.0
        enemy.attack_count += 1
        return distance <= reach and visible
    if enemy.attack_phase == "attack" and enemy.phase_time >= active:
        enemy.attack_phase = "recover"
        enemy.phase_time = 0.0
    elif enemy.attack_phase == "recover" and enemy.phase_time >= recovery:
        enemy.attack_phase = "ready"
        enemy.phase_time = 0.0
    return False


def clear_view(grid, x1, y1, x2, y2):
    """Check the cells between two positions before a creature can hit."""
    steps = max(1, math.ceil(math.hypot(x2 - x1, y2 - y1) * 4))
    lookup = getattr(grid, "lookup", None)
    if lookup is not None:
        open_cells, dx, dy = lookup.open, x2 - x1, y2 - y1
        for i in range(1, steps):
            t = i / steps
            if (round(x1 + dx * t), round(y1 + dy * t)) not in open_cells:
                return False
        return True
    for i in range(1, steps):
        t = i / steps
        if not grid.is_traversable(round(x1 + (x2 - x1) * t),
                                   round(y1 + (y2 - y1) * t)):
            return False
    return True


# Body-motion patterns in world coordinates.
ATTACK_SHAPES = {
    "sentinel": ("circle",0), "drone": ("arc",1.1), "ram": ("line",.42),
    "borer": ("circle",0), "courier": ("circle",0),
    "stalker": ("arc", 0.75),
    "brute": ("arc", 1.25),
    "ranger": ("line", 0.25),
    "phantom": ("circle", 0.0),
    "ravager": ("line", 0.38),
    "architect": ("circle", 0.0),
}


def attack_contains(kind, dx, dy, facing, phase=1):
    """Check a point against the same shape shown on the floor."""
    reach = ATTACK_PROFILES.get(kind, ATTACK_PROFILES["stalker"])[3]
    shape, width = ATTACK_SHAPES.get(kind, ATTACK_SHAPES["stalker"])
    if kind == "architect":
        shape, width = [("arc", 1.0), ("line", .55), ("circle", 0)][phase-1]
    distance = math.hypot(dx, dy)
    if distance > reach:
        return False
    if shape == "circle" or distance < 0.001:
        return True
    fx, fy = facing
    forward = dx * fx + dy * fy
    side = abs(dx * fy - dy * fx)
    if shape == "line":
        return forward >= 0 and side <= width
    return forward >= 0 and math.atan2(side, forward) <= width


def attack_outline(kind, facing, phase=1):
    """Return world-space offsets for the warning outline."""
    reach = ATTACK_PROFILES.get(kind, ATTACK_PROFILES["stalker"])[3]
    shape, width = ATTACK_SHAPES.get(kind, ATTACK_SHAPES["stalker"])
    if kind == "architect":
        shape, width = [("arc", 1.0), ("line", .55), ("circle", 0)][phase-1]
    angle = math.atan2(facing[1], facing[0])
    if shape == "line":
        fx, fy = facing
        end = math.sqrt(max(0, reach * reach - width * width))
        return [(-fy * width, fx * width),
                (fx * end - fy * width, fy * end + fx * width),
                (fx * end + fy * width, fy * end - fx * width),
                (fy * width, -fx * width)]
    start, end = (-math.pi, math.pi) if shape == "circle" else (-width, width)
    points = [] if shape == "circle" else [(0, 0)]
    for i in range(25):
        a = angle + start + (end - start) * i / 24
        points.append((math.cos(a) * reach, math.sin(a) * reach))
    return points
