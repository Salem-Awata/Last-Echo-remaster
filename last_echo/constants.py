"""Shared constants for LAST ECHO.

PX_PER_TILE is the ONE place that converts legacy pixel units into grid
cells. Enemy speeds stay as ratios of player speed and distances stay in
tiles, so balance can be retuned here later without editing every system.
"""

PX_PER_TILE = 48

# Extra tiles added to the "2 * radius" lane rule during map validation.
# A lane must fit 2*radius + margin for an enemy class to pass through it.
CLEARANCE_MARGIN = 0.2

# Half sizes in grid tiles. Wall cells fill the whole tile.
PROP_HALF_SIZE = {
    "wall": 0.5,
    "pillar": 0.30,
    "cover": 0.40,
    "destructible_crate": 0.35,
    "destructible_barrel": 0.35,
    "rock": 0.20,
}

# Movement timings in seconds and speed in player-speed multiples.
DASH_DURATION = 0.15
DASH_COOLDOWN = 1.0
DASH_SPEED_MULTIPLIER = 3.0
# Reward and upgrade balance.
COIN_VALUE = 10
COIN_PICKUP_RADIUS = 0.65
SHOP_PRICES = {"health": 25, "heal": 15, "speed": 30, "dash": 25, "ability": 20}

# Movement speeds are measured in grid tiles per second.
PLAYER_SPEED = 4.0
ENEMY_BASE_SPEED = 1.5
# Compatibility constants retained for existing imports. wave_scaling() is the
# one source of truth for enemy stats and wave pacing.
ENEMY_SPEED_PER_WAVE = 0.08
ENEMY_MAX_SPEED = 3.0
ENEMY_SPEED_SCALE = {
    "sentinel":.76, "drone":1.1, "ram":.9, "borer":.95, "courier":1.25,
    "stalker": 1.0, "brute": 0.72, "ranger": 0.92,
    "phantom": 1.05, "ravager": 1.0, "architect": 0.75,
}

# Per-wave scaling. Every enemy spawn reads these through wave_scaling().
WAVE_HEALTH_BASE = 32
WAVE_HEALTH_GROWTH = 0.08
WAVE_DAMAGE_BASE = 8
WAVE_DAMAGE_GROWTH = 0.04
WAVE_SPEED_GROWTH = 0.01
WAVE_SPEED_GROWTH_CAP = 0.25
WAVE_COUNT_STEP = 1
WAVE_SPAWN_DELAY_BASE = 0.8
WAVE_SPAWN_DELAY_GROWTH = 0.03
WAVE_SPAWN_DELAY_MIN = 0.25
ENEMY_DAMAGE_SCALE = {"architect": 2.0, "brute": 2.0}
ENEMY_HEALTH_SCALE = {"phantom": 0.5, "brute": 1.35}
ENEMY_PHANTOM_SPEED_BONUS = 1.55
ELITE_SPEED_MULTIPLIER = 1.45
ARCHITECT_HEALTH_SCALE = {5: 2.0, 10: 2.5, 15: 3.2}
ENEMY_COUNT_BASE = 2
LATE_WAVE_START = 16
LATE_COUNT_CAP = 40
LATE_SPEED_CAP = 3.0
LATE_ELITE_CHANCE_BASE = 0.10
LATE_ELITE_CHANCE_PER_WAVE = 0.01
LATE_ELITE_CHANCE_CAP = 0.75
RANGER_SHOT_COUNT = 3
RANGER_SHOT_SPREAD_DEGREES = 6.0
RANGER_LEAD_SECONDS = 0.45
RANGER_LEAD_MAX = 2.0
RANGER_ELITE_VOLLEYS = 2
RANGER_VOLLEY_GAP = 0.45
RANGER_STAGGER_RADIUS = 5.0
RANGER_STAGGER_INTERVAL = 0.5
RAM_ELITE_CHARGES = 2
RAM_CHARGE_GAP = 0.35

# Steel-only difficulty and economy tuning from wave 6 onward.
STEEL_WAVE_START = 6
STEEL_MIN_WINDUP = 0.35
STEEL_MIN_RECOVERY = 0.30
STEEL_WINDUP_SCALE_START = 0.85
STEEL_WINDUP_SCALE_PER_WAVE = 0.015
STEEL_WINDUP_SCALE_MIN = 0.50
STEEL_RECOVERY_SCALE_START = 0.82
STEEL_RECOVERY_SCALE_PER_WAVE = 0.02
STEEL_RECOVERY_SCALE_MIN = 0.35
STEEL_MELEE_KINDS = ("sentinel", "drone", "ram", "borer", "stalker",
                     "brute", "phantom", "ravager")
STEEL_PREDICT_LEAD_FACTOR_START = 0.85
STEEL_PREDICT_LEAD_FACTOR_PER_WAVE = 0.01
STEEL_PREDICT_LEAD_FACTOR_MAX = 1.20
STEEL_PREDICT_MAX_LEAD = 2.0
STEEL_SURROUND_AHEAD_SECONDS = 0.45
STEEL_SURROUND_REACH_FACTOR = 0.78
STEEL_SURROUND_MIN_RADIUS = 0.55
STEEL_SURROUND_SLOTS_MAX = 6
STEEL_SURROUND_ENGAGE_DISTANCE = 12.0
STEEL_BORER_TUNNEL_WINDOW = 0.47
STEEL_ATTACK_GROUP_BASE = 2
STEEL_ATTACK_GROUP_STEP_WAVES = 3
STEEL_ATTACK_GROUP_CAP = 5
STEEL_CHARGER_KINDS = ("ram", "borer")
STEEL_CHARGER_MIN_WINDUP = 0.60
STEEL_BOSS_MIN_WINDUP = 0.60
STEEL_SUPPORT_BUFF_DAMAGE = 1.15
STEEL_SUPPORT_BUFF_SPEED = 1.10
STEEL_SUPPORT_BUFF_DURATION = 2.5
STEEL_MONSTER_ROLES = {
    "drone": "swarm", "stalker": "stalker", "sentinel": "tank",
    "brute": "tank", "ranger": "ranged", "ram": "charger",
    "borer": "charger", "ravager": "support", "courier": "courier",
    "phantom": "phantom", "architect": "boss",
}
STEEL_ROLE_KINDS = {
    "swarm": "drone", "tank": "sentinel", "ranged": "ranger",
    "charger": "ram", "support": "ravager",
}
STEEL_KIND_COLORS = {
    "drone": (255, 204, 91),
    "sentinel": (179, 222, 255),
    "brute": (194, 111, 58),
    "ranger": (106, 236, 255),
    "ram": (231, 66, 74),
    "borer": (255, 134, 45),
    "ravager": (91, 255, 158),
    "courier": (255, 213, 121),
    "stalker": (193, 65, 87),
    "phantom": (145, 105, 223),
    "architect": (205, 48, 79),
}
STEEL_ELITE_COLOR = (184, 120, 255)
STEEL_COIN_DROP_FLOOR = 8
STEEL_COIN_DROP_PER_ENEMY = 0.3125
STEEL_WORLD_DROP_RATE = 0.6
STEEL_SHOP_UPGRADE_BASE = 30
STEEL_SHOP_WAVE_GROWTH = 0.02
STEEL_SHOP_PURCHASE_GROWTH = 0.45
STEEL_SERVICE_WAVE_GROWTH = 0.08
STEEL_OVERCLOCK_BASE = 25
STEEL_REROLL_BASE = 15
STEEL_REROLL_WAVE_GROWTH = 0.08
STEEL_REROLL_REPEAT_GROWTH = 0.35
STEEL_MINIBOSS_START = 3
STEEL_MINIBOSS_CADENCE = 5
STEEL_MINIBOSS_KINDS = ("brute", "ram", "borer", "ravager", "sentinel")
STEEL_BOSS_KINDS = ("architect",) + STEEL_MINIBOSS_KINDS
STEEL_MINIBOSS_HEALTH = 2.0
STEEL_MINIBOSS_DAMAGE = 1.25
STEEL_MINIBOSS_SPEED = 1.1
STEEL_MINIBOSS_SPECIAL_COOLDOWN = 8.0
STEEL_MINIBOSS_SPECIAL_WINDUP = 0.75
STEEL_MINIBOSS_SPECIAL_ACTIVE = 0.30
STEEL_MINIBOSS_SPECIAL_RECOVERY = 0.80
STEEL_MINIBOSS_SLAM_RADIUS = 2.2
STEEL_MINIBOSS_SWEEP_RADIUS = 2.6
STEEL_MINIBOSS_SWEEP_HALF_ANGLE = 0.55
STEEL_MINIBOSS_ERUPT_RADIUS = 1.4
STEEL_MINIBOSS_BURROW_RANGE = 5.0
STEEL_MINIBOSS_RING_REACH = 4.5
STEEL_MINIBOSS_RING_WIDTH = 0.28
STEEL_MINIBOSS_RING_RAYS = 8
STEEL_MINIBOSS_RING_GAPS = (1, 5)
STEEL_MINIBOSS_RAM_CHARGES = 2
STEEL_MINIBOSS_RAM_CHARGE_GAP = 0.35
STEEL_MINIBOSS_SPECIAL_RANGES = {
    "brute": 3.0, "ram": 4.2, "borer": 6.0,
    "ravager": 3.0, "sentinel": 5.0,
}
STEEL_MODIFIER_INTERVAL = 10
STEEL_MODIFIER_ORDER = ("plated", "vicious", "veteran")
STEEL_MODIFIER_LABELS = {
    "plated": "MOD: PLATED",
    "vicious": "MOD: VICIOUS",
    "veteran": "MOD: VETERAN",
}
STEEL_PLATED_HEALTH = 1.25
STEEL_VICIOUS_DAMAGE = 1.2
STEEL_VETERAN_HEALTH = 1.15
STEEL_VETERAN_DAMAGE = 1.15
STEEL_ELITE_BOSS_CADENCE = 20
STEEL_ELITE_BOSS_HEALTH = 1.6
STEEL_ELITE_BOSS_DAMAGE = 1.25
STEEL_ELITE_BOSS_ADDS = 4


def wave_scaling(wave):
    """Return every per-wave enemy stat and multiplier from one formula."""
    wave = max(1, int(wave))
    steps = wave - 1
    health_multiplier = (1 + WAVE_HEALTH_GROWTH) ** steps
    damage_multiplier = (1 + WAVE_DAMAGE_GROWTH) ** steps
    speed_multiplier = min(1 + WAVE_SPEED_GROWTH_CAP,
                           1 + WAVE_SPEED_GROWTH * steps)
    spawn_delay_multiplier = max(WAVE_SPAWN_DELAY_MIN,
                                 1 - WAVE_SPAWN_DELAY_GROWTH * steps)
    return {
        "wave": wave,
        "health": WAVE_HEALTH_BASE * health_multiplier,
        "damage": WAVE_DAMAGE_BASE * damage_multiplier,
        "speed": ENEMY_BASE_SPEED * speed_multiplier,
        "count": min(LATE_COUNT_CAP,
                     ENEMY_COUNT_BASE + wave * WAVE_COUNT_STEP),
        "spawn_delay": WAVE_SPAWN_DELAY_BASE * spawn_delay_multiplier,
        "health_multiplier": health_multiplier,
        "damage_multiplier": damage_multiplier,
        "speed_multiplier": speed_multiplier,
        "spawn_delay_multiplier": spawn_delay_multiplier,
    }


def late_wave_count(wave):
    return wave_scaling(wave)["count"]


def steel_attack_group(wave):
    wave = max(1, int(wave))
    extra = max(0, wave - STEEL_WAVE_START) // STEEL_ATTACK_GROUP_STEP_WAVES
    return min(STEEL_ATTACK_GROUP_CAP, STEEL_ATTACK_GROUP_BASE + extra)


def steel_kill_coin_drops(wave):
    wave = max(1, int(wave))
    count = late_wave_count(wave)
    if wave < STEEL_WAVE_START:
        return count
    return max(STEEL_COIN_DROP_FLOOR, round(count * STEEL_COIN_DROP_PER_ENEMY))


def steel_kill_drop_rate(wave):
    wave = max(1, int(wave))
    if wave < STEEL_WAVE_START:
        return 1.0
    return min(1.0, steel_kill_coin_drops(wave) / max(1, late_wave_count(wave)))


def steel_shop_price(index, wave, purchases=0):
    wave = max(1, int(wave))
    purchases = max(0, int(purchases))
    wave_mult = 1 + STEEL_SHOP_WAVE_GROWTH * (wave - 1)
    buy_mult = 1 + STEEL_SHOP_PURCHASE_GROWTH * purchases
    if index < 3:
        return max(1, round(STEEL_SHOP_UPGRADE_BASE * wave_mult * buy_mult))
    if index == 3:
        return max(1, round(SHOP_PRICES["heal"] * (1 + STEEL_SERVICE_WAVE_GROWTH * (wave - 1))))
    if index == 4:
        return max(1, round(STEEL_OVERCLOCK_BASE * wave_mult * buy_mult))
    return 0


def steel_reroll_price(wave, rerolls=0):
    wave = max(1, int(wave))
    rerolls = max(0, int(rerolls))
    wave_mult = 1 + STEEL_REROLL_WAVE_GROWTH * (wave - 1)
    repeat_mult = 1 + STEEL_REROLL_REPEAT_GROWTH * rerolls
    return max(1, round(STEEL_REROLL_BASE * wave_mult * repeat_mult))


def steel_miniboss_wave(wave):
    wave = max(1, int(wave))
    return (wave >= STEEL_MINIBOSS_START
            and (wave - STEEL_MINIBOSS_START) % STEEL_MINIBOSS_CADENCE == 0)


def steel_miniboss_kind(wave):
    wave = max(1, int(wave))
    cycle = max(0, (wave - STEEL_MINIBOSS_START) // STEEL_MINIBOSS_CADENCE)
    return STEEL_MINIBOSS_KINDS[cycle % len(STEEL_MINIBOSS_KINDS)]


def steel_wave_modifier(wave):
    wave = max(1, int(wave))
    if wave % STEEL_MODIFIER_INTERVAL:
        return None
    decade = max(0, wave // STEEL_MODIFIER_INTERVAL - 1)
    return STEEL_MODIFIER_ORDER[decade % len(STEEL_MODIFIER_ORDER)]


def steel_modifier_multipliers(modifier):
    if modifier == "plated":
        return STEEL_PLATED_HEALTH, 1.0
    if modifier == "vicious":
        return 1.0, STEEL_VICIOUS_DAMAGE
    if modifier == "veteran":
        return STEEL_VETERAN_HEALTH, STEEL_VETERAN_DAMAGE
    return 1.0, 1.0


def steel_elite_boss_wave(wave):
    wave = max(1, int(wave))
    return wave % STEEL_ELITE_BOSS_CADENCE == 0


def steel_warning_color(kind, elite=False):
    return STEEL_ELITE_COLOR if elite else STEEL_KIND_COLORS.get(kind, (231, 66, 74))


def late_elite_chance(wave):
    wave = max(1, int(wave))
    if wave < LATE_WAVE_START:
        return 0.0
    return min(LATE_ELITE_CHANCE_CAP,
               LATE_ELITE_CHANCE_BASE + (wave - LATE_WAVE_START) * LATE_ELITE_CHANCE_PER_WAVE)


def enemy_health_for_wave(wave):
    return wave_scaling(wave)["health"]


def architect_health_scale(wave):
    wave = max(1, int(wave))
    return ARCHITECT_HEALTH_SCALE.get(wave, 3.2 + max(0, wave - 15) * 0.12)


def architect_phase(health, max_health):
    if max_health <= 0:
        return 3
    return min(3, 1 + int((1 - max(0, health) / max_health) * 3))

# Runs are endless. Kept as a named compatibility constant for older imports.
FINAL_WAVE = None

PLAYER_DAMAGE = 18
SLASH_RANGE = 0.95
SLASH_ARC_HALF_DEGREES = 42.0
SLASH_DURATION = 0.30
SLASH_DAMAGE_START = 0.34
SLASH_DAMAGE_END = 0.62
PLAYER_ATTACK_COOLDOWN = 0.35
COMBO_WINDOW = 0.52

