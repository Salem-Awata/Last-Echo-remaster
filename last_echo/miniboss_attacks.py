"""Steel miniboss special attacks: telegraphed, cooldown-gated, dodgeable."""
import math

from last_echo.collision import can_stand
from last_echo.constants import (
    STEEL_BOSS_MIN_WINDUP, STEEL_MINIBOSS_BURROW_RANGE,
    STEEL_MINIBOSS_ERUPT_RADIUS, STEEL_MINIBOSS_RAM_CHARGE_GAP,
    STEEL_MINIBOSS_RAM_CHARGES, STEEL_MINIBOSS_RING_GAPS,
    STEEL_MINIBOSS_RING_RAYS, STEEL_MINIBOSS_RING_REACH,
    STEEL_MINIBOSS_RING_WIDTH, STEEL_MINIBOSS_SLAM_RADIUS,
    STEEL_MINIBOSS_SPECIAL_ACTIVE, STEEL_MINIBOSS_SPECIAL_COOLDOWN,
    STEEL_MINIBOSS_SPECIAL_RECOVERY, STEEL_MINIBOSS_SPECIAL_RANGES,
    STEEL_MINIBOSS_SPECIAL_WINDUP, STEEL_MINIBOSS_SWEEP_HALF_ANGLE,
    STEEL_MINIBOSS_SWEEP_RADIUS,
)
from last_echo.enemy_navigation import nearest_open
from last_echo.npc_states import (
    ATTACK_PROFILES, attack_contains, attack_outline, clear_view,
    distance_to_segment,
)
from last_echo.steel_tactics import attack_profile


def special_windup(kind, wave):
    return max(STEEL_MINIBOSS_SPECIAL_WINDUP, STEEL_BOSS_MIN_WINDUP,
               attack_profile(kind, wave)[0])


def ready(enemy, now):
    return (getattr(enemy, "miniboss", False)
            and not getattr(enemy, "miniboss_special", None)
            and now >= getattr(enemy, "special_ready_at", 0.0)
            and enemy.kind in STEEL_MINIBOSS_SPECIAL_RANGES)


def trigger_in_range(enemy, player, grid, wave, now):
    if not ready(enemy, now):
        return False
    if math.hypot(player.x - enemy.x, player.y - enemy.y) > STEEL_MINIBOSS_SPECIAL_RANGES[enemy.kind]:
        return False
    if enemy.kind != "borer" and not clear_view(grid, enemy.x, enemy.y, player.x, player.y):
        return False
    return True


def _unit(dx, dy):
    length = math.hypot(dx, dy)
    return (dx / length, dy / length) if length > 1e-6 else (1.0, 0.0)


def _ring_facings(base_angle):
    step = 2 * math.pi / STEEL_MINIBOSS_RING_RAYS
    return tuple((math.cos(base_angle + i * step), math.sin(base_angle + i * step))
                 for i in range(STEEL_MINIBOSS_RING_RAYS)
                 if i not in STEEL_MINIBOSS_RING_GAPS)


def _begin_charge(enemy, player):
    enemy.special_origin = (enemy.x, enemy.y)
    enemy.special_facing = _unit(player.x - enemy.x, player.y - enemy.y)
    enemy.attack_facing = enemy.special_facing
    enemy.special_hit = False
    enemy.phase_time = 0.0
    enemy.attack_phase = "windup"
    enemy.windup_duration = enemy.special_windup


def start(enemy, player, grid, wave, now, warning_time=1.0):
    if not ready(enemy, now):
        return False
    kind = enemy.kind
    windup = special_windup(kind, wave) * warning_time
    dx, dy = player.x - enemy.x, player.y - enemy.y
    angle = math.atan2(dy, dx)
    enemy.miniboss_special = kind
    enemy.special_ready_at = now + STEEL_MINIBOSS_SPECIAL_COOLDOWN
    enemy.special_windup = windup
    enemy.special_origin = (enemy.x, enemy.y)
    enemy.special_center = (enemy.x, enemy.y)
    enemy.special_facing = _unit(dx, dy)
    enemy.special_hit = False
    enemy.attack_phase = "windup"
    enemy.phase_time = 0.0
    enemy.windup_duration = windup
    enemy.target = (player.x, player.y)
    enemy.attack_count = getattr(enemy, "attack_count", 0) + 1
    if kind == "borer":
        dist = math.hypot(dx, dy)
        reach = min(STEEL_MINIBOSS_BURROW_RANGE, dist)
        fx, fy = _unit(dx, dy)
        spot = nearest_open(grid, enemy.x + fx * reach, enemy.y + fy * reach)
        enemy.special_center = spot if spot is not None else (enemy.x + fx * reach, enemy.y + fy * reach)
        enemy.target = enemy.special_center
    elif kind == "ram":
        enemy.late_charges = STEEL_MINIBOSS_RAM_CHARGES
        enemy.late_charge = 1
        _begin_charge(enemy, player)
    elif kind == "ravager":
        enemy.special_facing = _unit(dx, dy)
    elif kind == "sentinel":
        base = angle - math.pi / 2
        enemy.special_facing = (math.cos(base), math.sin(base))
        enemy.special_rays = _ring_facings(base)
    return True


def circle_polygon(center, radius):
    return [(center[0] + math.cos(i * 2 * math.pi / 24) * radius,
             center[1] + math.sin(i * 2 * math.pi / 24) * radius)
            for i in range(25)]


def cone_polygon(center, facing, radius, half_angle):
    angle = math.atan2(facing[1], facing[0])
    return [center] + [
        (center[0] + math.cos(angle - half_angle + 2 * half_angle * i / 16) * radius,
         center[1] + math.sin(angle - half_angle + 2 * half_angle * i / 16) * radius)
        for i in range(17)]


def _lane_polygon(start, facing, reach, width):
    end = (start[0] + facing[0] * reach, start[1] + facing[1] * reach)
    dx, dy = end[0] - start[0], end[1] - start[1]
    nx, ny = -dy / reach * width, dx / reach * width
    return [(start[0] + nx, start[1] + ny), (end[0] + nx, end[1] + ny),
            (end[0] - nx, end[1] - ny), (start[0] - nx, start[1] - ny)]


def warning_polygons(enemy):
    kind = getattr(enemy, "miniboss_special", None)
    if kind == "brute":
        return [circle_polygon(enemy.special_center, STEEL_MINIBOSS_SLAM_RADIUS)]
    if kind == "borer":
        return [circle_polygon(enemy.special_center, STEEL_MINIBOSS_ERUPT_RADIUS)]
    if kind == "ravager":
        return [cone_polygon(enemy.special_center, enemy.special_facing,
                             STEEL_MINIBOSS_SWEEP_RADIUS, STEEL_MINIBOSS_SWEEP_HALF_ANGLE)]
    if kind == "sentinel":
        return [_lane_polygon(enemy.special_center, facing,
                              STEEL_MINIBOSS_RING_REACH, STEEL_MINIBOSS_RING_WIDTH)
                for facing in enemy.special_rays]
    if kind == "ram":
        origin = enemy.special_origin
        return [[(origin[0] + dx, origin[1] + dy)
                 for dx, dy in attack_outline("ram", enemy.special_facing)]]
    return []


def hits(enemy, player, grid):
    kind = getattr(enemy, "miniboss_special", None)
    center = enemy.special_center
    if not clear_view(grid, center[0], center[1], player.x, player.y):
        return False
    dx, dy = player.x - center[0], player.y - center[1]
    dist = math.hypot(dx, dy)
    if kind == "brute":
        return dist <= STEEL_MINIBOSS_SLAM_RADIUS
    if kind == "borer":
        return dist <= STEEL_MINIBOSS_ERUPT_RADIUS
    if kind == "ravager":
        facing = enemy.special_facing
        if dist > STEEL_MINIBOSS_SWEEP_RADIUS or dist < 1e-6:
            return False
        forward = (dx * facing[0] + dy * facing[1]) / dist
        return forward >= math.cos(STEEL_MINIBOSS_SWEEP_HALF_ANGLE)
    if kind == "sentinel":
        return any(distance_to_segment(player.x, player.y, center[0], center[1],
                                       center[0] + fx * STEEL_MINIBOSS_RING_REACH,
                                       center[1] + fy * STEEL_MINIBOSS_RING_REACH)
                   <= STEEL_MINIBOSS_RING_WIDTH for fx, fy in enemy.special_rays)
    if kind == "ram":
        origin = enemy.special_origin
        fx, fy = enemy.special_facing
        return (math.hypot(player.x - enemy.x, player.y - enemy.y) < 0.42
                and attack_contains("ram", player.x - origin[0], player.y - origin[1],
                                    (fx, fy)))
    return False


def _slide(grid, enemy, dx, dy):
    x, y = enemy.x, enemy.y
    if can_stand(grid, x + dx, y, enemy.radius):
        x += dx
    if can_stand(grid, x, y + dy, enemy.radius):
        y += dy
    enemy.x, enemy.y = x, y


def update(enemy, player, dt, now, grid, take_hit):
    kind = getattr(enemy, "miniboss_special", None)
    if not kind:
        return
    active = STEEL_MINIBOSS_SPECIAL_ACTIVE if kind != "ram" else ATTACK_PROFILES["ram"][1]
    if enemy.attack_phase == "windup":
        enemy.phase_time += dt
        if kind == "borer":
            progress = min(1.0, enemy.phase_time / enemy.special_windup)
            ox, oy = enemy.special_origin
            cx, cy = enemy.special_center
            enemy.x, enemy.y = ox + (cx - ox) * progress, oy + (cy - oy) * progress
        if enemy.phase_time >= enemy.special_windup:
            enemy.attack_phase = "attack"
            enemy.phase_time = 0.0
            enemy.special_hit = False
        return
    if enemy.attack_phase == "attack":
        enemy.phase_time += dt
        if kind == "ram":
            reach = ATTACK_PROFILES["ram"][3]
            vx, vy = enemy.special_facing
            step = min(7.6 * dt, max(0.0, reach - math.dist(
                enemy.special_origin, (enemy.x, enemy.y))))
            _slide(grid, enemy, vx * step, vy * step)
            if (not enemy.special_hit
                    and math.hypot(player.x - enemy.x, player.y - enemy.y) < 0.42
                    and attack_contains("ram", player.x - enemy.special_origin[0],
                                        player.y - enemy.special_origin[1], (vx, vy))):
                enemy.special_hit = True
                take_hit("ram", enemy.damage)
        elif not enemy.special_hit:
            enemy.special_hit = True
            if hits(enemy, player, grid):
                take_hit(kind, enemy.damage)
        if enemy.phase_time >= active:
            enemy.attack_phase = "recover"
            enemy.phase_time = 0.0
        return
    if enemy.attack_phase == "recover":
        enemy.phase_time += dt
        if (kind == "ram"
                and getattr(enemy, "late_charge", 0) < STEEL_MINIBOSS_RAM_CHARGES
                and enemy.phase_time >= STEEL_MINIBOSS_RAM_CHARGE_GAP):
            enemy.late_charge += 1
            _begin_charge(enemy, player)
            return
        if enemy.phase_time >= STEEL_MINIBOSS_SPECIAL_RECOVERY:
            enemy.miniboss_special = None
            enemy.attack_phase = "ready"
            enemy.phase_time = 0.0
