import math

from last_echo.constants import (
    RANGER_SHOT_COUNT, RANGER_SHOT_SPREAD_DEGREES, RANGER_LEAD_SECONDS,
    RANGER_LEAD_MAX, RANGER_ELITE_VOLLEYS, RANGER_VOLLEY_GAP,
    RANGER_STAGGER_RADIUS, RANGER_STAGGER_INTERVAL,
    RAM_ELITE_CHARGES, RAM_CHARGE_GAP,
)
from last_echo.npc_states import ATTACK_PROFILES, attack_contains


def is_special(enemy):
    return enemy.kind == "ranger" or (enemy.kind == "ram" and enemy.elite)


def lead_directions(enemy, player):
    vx, vy = getattr(player, "vel", (0.0, 0.0))
    speed = math.hypot(vx, vy)
    lead = min(RANGER_LEAD_MAX, speed * RANGER_LEAD_SECONDS)
    tx, ty = player.x, player.y
    if speed > 0.001:
        tx += vx / speed * lead
        ty += vy / speed * lead
    dx, dy = tx - enemy.x, ty - enemy.y
    angle = math.atan2(dy, dx)
    count = RANGER_SHOT_COUNT
    spread = math.radians(RANGER_SHOT_SPREAD_DEGREES)
    if count == 1:
        offsets = (0.0,)
    else:
        offsets = tuple((i / (count - 1) * 2 - 1) * spread for i in range(count))
    return tuple((math.cos(angle + a), math.sin(angle + a)) for a in offsets)


def start_windup(enemy, player, target=None):
    if enemy.kind == "ranger":
        dirs = lead_directions(enemy, player)
        enemy.late_shot_dirs = dirs
        enemy.attack_facing = dirs[len(dirs) // 2]
        return
    tx, ty = target if target is not None else (player.x, player.y)
    dx, dy = tx - enemy.x, ty - enemy.y
    dist = math.hypot(dx, dy)
    enemy.attack_facing = ((dx / dist, dy / dist) if dist > 0.001 else (1.0, 0.0))


def shot_hits(enemy, player):
    dirs = getattr(enemy, "late_shot_dirs", ())
    dx, dy = player.x - enemy.x, player.y - enemy.y
    return any(attack_contains("ranger", dx, dy, d) for d in dirs)


def nearby_ranger_blocked(enemy, enemies, now):
    for other in enemies:
        if other is enemy or getattr(other, "kind", None) != "ranger":
            continue
        if math.hypot(other.x - enemy.x, other.y - enemy.y) > RANGER_STAGGER_RADIUS:
            continue
        fired = getattr(other, "late_fired_at", None)
        if fired is not None and 0 <= now - fired < RANGER_STAGGER_INTERVAL:
            return True
    return False


def update(enemy, player, distance, visible, dt, now, enemies, profile=None):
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
            if enemy.kind == "ranger":
                enemy.late_volleys = RANGER_ELITE_VOLLEYS if enemy.elite else 1
                enemy.late_volley = 0
            else:
                enemy.late_charges = RAM_ELITE_CHARGES if enemy.elite else 1
                enemy.late_charge = 0
        return False
    enemy.phase_time += dt
    if enemy.attack_phase == "windup":
        if enemy.phase_time >= windup:
            if enemy.kind == "ranger" and nearby_ranger_blocked(enemy, enemies, now):
                enemy.phase_time = windup
                return False
            enemy.attack_phase = "attack"
            enemy.phase_time = 0.0
            enemy.attack_count = getattr(enemy, "attack_count", 0) + 1
            if enemy.kind == "ranger":
                enemy.late_volley = getattr(enemy, "late_volley", 0) + 1
                enemy.late_fired_at = now
            else:
                enemy.late_charge = getattr(enemy, "late_charge", 0) + 1
            return distance <= reach and visible
        return False
    if enemy.attack_phase == "attack":
        if enemy.phase_time >= active:
            enemy.attack_phase = "recover"
            enemy.phase_time = 0.0
        return False
    if enemy.attack_phase == "recover":
        if (enemy.kind == "ranger"
                and getattr(enemy, "late_volley", 0) < getattr(enemy, "late_volleys", 1)):
            if enemy.phase_time >= RANGER_VOLLEY_GAP:
                enemy.attack_phase = "windup"
                enemy.phase_time = 0.0
            return False
        if (enemy.kind == "ram"
                and getattr(enemy, "late_charge", 0) < getattr(enemy, "late_charges", 1)):
            if enemy.phase_time >= RAM_CHARGE_GAP:
                enemy.attack_phase = "windup"
                enemy.phase_time = 0.0
            return False
        if enemy.phase_time >= recovery:
            enemy.attack_phase = "ready"
            enemy.phase_time = 0.0
            if enemy.kind == "ranger":
                enemy.late_shot_dirs = ()
        return False
    return False
