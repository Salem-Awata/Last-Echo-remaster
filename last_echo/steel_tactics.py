import math

from last_echo.constants import (
    STEEL_MELEE_KINDS, STEEL_MIN_RECOVERY, STEEL_MIN_WINDUP,
    STEEL_PREDICT_LEAD_FACTOR_MAX, STEEL_PREDICT_LEAD_FACTOR_PER_WAVE,
    STEEL_PREDICT_LEAD_FACTOR_START, STEEL_PREDICT_MAX_LEAD,
    STEEL_RECOVERY_SCALE_MIN, STEEL_RECOVERY_SCALE_PER_WAVE, STEEL_RECOVERY_SCALE_START,
    STEEL_SURROUND_AHEAD_SECONDS, STEEL_SURROUND_ENGAGE_DISTANCE,
    STEEL_SURROUND_MIN_RADIUS, STEEL_SURROUND_REACH_FACTOR, STEEL_SURROUND_SLOTS_MAX,
    STEEL_BOSS_KINDS, STEEL_BOSS_MIN_WINDUP,
    STEEL_CHARGER_KINDS, STEEL_CHARGER_MIN_WINDUP,
    STEEL_WAVE_START, STEEL_WINDUP_SCALE_MIN, STEEL_WINDUP_SCALE_PER_WAVE,
    STEEL_WINDUP_SCALE_START, steel_attack_group,
)
from last_echo.collision import can_stand
from last_echo.enemy_navigation import (
    closest_step, navigation_goal, nearest_open, next_step,
)
from last_echo.npc_states import ATTACK_PROFILES, clear_view


def windup_scale(wave):
    wave = max(STEEL_WAVE_START, int(wave))
    return max(STEEL_WINDUP_SCALE_MIN,
               STEEL_WINDUP_SCALE_START - (wave - STEEL_WAVE_START) * STEEL_WINDUP_SCALE_PER_WAVE)


def recovery_scale(wave):
    wave = max(STEEL_WAVE_START, int(wave))
    return max(STEEL_RECOVERY_SCALE_MIN,
               STEEL_RECOVERY_SCALE_START - (wave - STEEL_WAVE_START) * STEEL_RECOVERY_SCALE_PER_WAVE)


def attack_profile(kind, wave):
    base = ATTACK_PROFILES.get(kind, ATTACK_PROFILES["stalker"])
    if wave < STEEL_WAVE_START:
        return base
    windup = max(STEEL_MIN_WINDUP, base[0] * windup_scale(wave))
    if kind in STEEL_CHARGER_KINDS:
        windup = max(STEEL_CHARGER_MIN_WINDUP, windup)
    if kind in STEEL_BOSS_KINDS:
        windup = max(STEEL_BOSS_MIN_WINDUP, windup)
    recovery = max(STEEL_MIN_RECOVERY, base[2] * recovery_scale(wave))
    return windup, base[1], recovery, base[3]


def is_melee(enemy):
    return getattr(enemy, "kind", enemy) in STEEL_MELEE_KINDS


def predict_lead_factor(wave):
    wave = max(STEEL_WAVE_START, int(wave))
    return min(STEEL_PREDICT_LEAD_FACTOR_MAX,
               STEEL_PREDICT_LEAD_FACTOR_START +
               (wave - STEEL_WAVE_START) * STEEL_PREDICT_LEAD_FACTOR_PER_WAVE)


def _lead_vector(player, lead_seconds):
    vx, vy = getattr(player, "vel", (0.0, 0.0))
    speed = math.hypot(vx, vy)
    if speed <= 0.001:
        return 0.0, 0.0, 0.0
    distance = min(STEEL_PREDICT_MAX_LEAD, speed * lead_seconds)
    return vx / speed * distance, vy / speed * distance, distance


def predicted_point(grid, player, lead_seconds):
    lx, ly, _ = _lead_vector(player, lead_seconds)
    for scale in (1.0, 2 / 3, 1 / 3, 0.0):
        x, y = player.x + lx * scale, player.y + ly * scale
        if grid.is_traversable(round(x), round(y)):
            return x, y
    return player.x, player.y


def predicted_target(grid, enemy, player, windup, wave):
    lead_seconds = windup * predict_lead_factor(wave)
    lx, ly, _ = _lead_vector(player, lead_seconds)
    for scale in (1.0, 2 / 3, 1 / 3, 0.0):
        x, y = player.x + lx * scale, player.y + ly * scale
        if (grid.is_traversable(round(x), round(y))
                and clear_view(grid, enemy.x, enemy.y, x, y)):
            return x, y
    return player.x, player.y


def _angle_distance(a, b):
    return abs((a - b + math.pi) % (2 * math.pi) - math.pi)


def surround_radius(kind):
    reach = ATTACK_PROFILES.get(kind, ATTACK_PROFILES["stalker"])[3]
    return max(STEEL_SURROUND_MIN_RADIUS, reach * STEEL_SURROUND_REACH_FACTOR)


def _surround_goal(grid, enemy, player, cx, cy, angle, radius):
    for scale in (1.0, 0.75, 0.5, 0.25):
        x = cx + math.cos(angle) * radius * scale
        y = cy + math.sin(angle) * radius * scale
        if (grid.is_traversable(round(x), round(y))
                and clear_view(grid, enemy.x, enemy.y, x, y)):
            return x, y
    fallback = navigation_goal(grid, enemy, player)
    return fallback if fallback is not None else (round(enemy.x), round(enemy.y))


def assign_surround(grid, enemies, player, selected=()):
    ready = [enemy for enemy in enemies
             if is_melee(enemy) and getattr(enemy, "attack_phase", "ready") == "ready"
             and enemy not in selected
             and math.hypot(enemy.x - player.x, enemy.y - player.y) <= STEEL_SURROUND_ENGAGE_DISTANCE]
    if not ready:
        return {}
    cx, cy = predicted_point(grid, player, STEEL_SURROUND_AHEAD_SECONDS)
    vx, vy = getattr(player, "vel", (0.0, 0.0))
    base = math.atan2(vy, vx) if math.hypot(vx, vy) > 0.001 else 0.0
    slot_count = min(STEEL_SURROUND_SLOTS_MAX, max(1, len(ready)))
    angles = [base + i * 2 * math.pi / slot_count for i in range(slot_count)]
    usage = [0] * slot_count
    goals = {}
    for enemy in ready:
        current = math.atan2(enemy.y - cy, enemy.x - cx)
        slot = min(range(slot_count),
                   key=lambda i: (usage[i], _angle_distance(current, angles[i])))
        usage[slot] += 1
        goals[enemy] = _surround_goal(grid, enemy, player, cx, cy,
                                      angles[slot], surround_radius(enemy.kind))
    return goals


def select_attackers(enemies, player, grid, wave, extra=0):
    group = max(1, steel_attack_group(wave) + extra)
    active = 0
    candidates = []
    for index, enemy in enumerate(enemies):
        kind = getattr(enemy, "kind", "")
        if kind in ("architect", "courier"):
            continue
        phase = getattr(enemy, "attack_phase", "ready")
        if phase in ("windup", "attack"):
            active += 1
            continue
        if phase != "ready":
            continue
        reach = ATTACK_PROFILES.get(kind, ATTACK_PROFILES["stalker"])[3]
        distance = math.hypot(player.x - enemy.x, player.y - enemy.y)
        if distance <= reach and clear_view(grid, enemy.x, enemy.y, player.x, player.y):
            candidates.append((getattr(enemy, "attack_count", 0), distance, index, enemy))
    free = max(0, group - active)
    candidates.sort(key=lambda row: (row[0], row[1], row[2]))
    return {row[3] for row in candidates[:free]}


def _clear_route(grid, enemy, goal):
    if not clear_view(grid, enemy.x, enemy.y, goal[0], goal[1]):
        return False
    radius = getattr(enemy, "radius", 0.0)
    if radius <= 0:
        return True
    dx, dy = goal[0] - enemy.x, goal[1] - enemy.y
    distance = math.hypot(dx, dy)
    if distance <= 1e-6:
        return can_stand(grid, enemy.x, enemy.y, radius)
    steps = max(1, math.ceil(distance / 0.1))
    ex, ey, floor = enemy.x, enemy.y, math.floor
    lookup = getattr(grid, "lookup", None)
    roomy = lookup.roomy if lookup is not None and radius < 0.5 else ()
    for i in range(1, steps + 1):
        t = i / steps
        x, y = ex + dx * t, ey + dy * t
        if (floor(x + 0.5), floor(y + 0.5)) in roomy:
            continue  # The same shortcut as in can_stand, without the call.
        if not can_stand(grid, x, y, radius):
            return False
    return True


def route_goal(grid, enemy, goal):
    if goal is None:
        return None
    if _clear_route(grid, enemy, goal):
        return goal
    start = nearest_open(grid, enemy.x, enemy.y)
    if start is None:
        return goal
    target = nearest_open(grid, goal[0], goal[1])
    if target is None:
        target = (round(goal[0]), round(goal[1]))
    if start == target:
        return start
    step = next_step(start, target, grid)
    if step is None:
        step = closest_step(start, target, grid)
    return step if step is not None else start


def coordinate(enemy, player, grid, selected, surround, reach):
    if getattr(enemy, "attack_phase", "ready") != "ready":
        return None
    kind = getattr(enemy, "kind", "")
    if kind in ("architect", "courier"):
        return None
    if enemy in selected:
        return "attack", (round(enemy.x), round(enemy.y))
    distance = math.hypot(player.x - enemy.x, player.y - enemy.y)
    visible = distance <= reach and clear_view(grid, enemy.x, enemy.y, player.x, player.y)
    if visible:
        if kind == "ranger":
            goal = navigation_goal(grid, enemy, player)
            goal = goal if goal is not None else (round(enemy.x), round(enemy.y))
            return "cutoff", route_goal(grid, enemy, goal)
        goal = surround.get(enemy)
        if goal is None:
            goal = navigation_goal(grid, enemy, player)
        goal = goal if goal is not None else (round(enemy.x), round(enemy.y))
        return "cutoff", route_goal(grid, enemy, goal)
    if enemy in surround:
        goal = route_goal(grid, enemy, surround[enemy])
        return "cutoff", goal if goal is not None else (round(enemy.x), round(enemy.y))
    return None


def begin_windup(enemy, player, grid, wave, profile):
    enemy.windup_duration = profile[0]
    if not is_melee(enemy):
        return
    target = predicted_target(grid, enemy, player, profile[0], wave)
    enemy.target = target
    dx, dy = target[0] - enemy.x, target[1] - enemy.y
    distance = math.hypot(dx, dy)
    enemy.attack_facing = ((dx / distance, dy / distance)
                           if distance > 0.001 else getattr(enemy, "attack_facing", (1.0, 0.0)))
