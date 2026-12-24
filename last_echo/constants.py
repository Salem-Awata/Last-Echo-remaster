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
ENEMY_SPEED_PER_WAVE = 0.08
ENEMY_MAX_SPEED = 3.0
ENEMY_SPEED_SCALE = {
    "sentinel":.76, "drone":1.1, "ram":.9, "borer":.95, "courier":1.25,
    "stalker": 1.0, "brute": 0.72, "ranger": 0.92,
    "phantom": 1.05, "ravager": 1.0, "architect": 0.75,
}

# Early-wave health tuning. Later waves continue the same ramp.
ENEMY_HEALTH_BY_WAVE = {
    1: 32, 2: 40, 3: 48, 4: 57, 5: 66,
    6: 75, 7: 84, 8: 93, 9: 102, 10: 111,
    11: 120, 12: 129, 13: 138, 14: 147, 15: 156,
}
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
STEEL_COIN_DROP_PEAK = 8
STEEL_COIN_DROP_FALLOFF = 0.25
STEEL_COIN_DROP_MIN = 2
STEEL_SHOP_UPGRADE_BASE = 30
STEEL_SHOP_WAVE_GROWTH = 0.12
STEEL_SHOP_PURCHASE_GROWTH = 0.20
STEEL_SERVICE_WAVE_GROWTH = 0.08
STEEL_OVERCLOCK_BASE = 25
STEEL_REROLL_BASE = 15
STEEL_REROLL_WAVE_GROWTH = 0.08
STEEL_REROLL_REPEAT_GROWTH = 0.35


def late_wave_count(wave):
    wave = max(1, int(wave))
    if wave < LATE_WAVE_START:
        return ENEMY_COUNT_BASE + wave
    return min(LATE_COUNT_CAP, ENEMY_COUNT_BASE + wave)


def steel_attack_group(wave):
    wave = max(1, int(wave))
    extra = max(0, wave - STEEL_WAVE_START) // STEEL_ATTACK_GROUP_STEP_WAVES
    return min(STEEL_ATTACK_GROUP_CAP, STEEL_ATTACK_GROUP_BASE + extra)


def steel_kill_coin_drops(wave):
    wave = max(1, int(wave))
    count = late_wave_count(wave)
    if wave < STEEL_WAVE_START:
        return count
    raw = STEEL_COIN_DROP_PEAK - (wave - STEEL_WAVE_START) * STEEL_COIN_DROP_FALLOFF
    return max(STEEL_COIN_DROP_MIN, min(count, int(raw + 0.5)))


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


def late_elite_chance(wave):
    wave = max(1, int(wave))
    if wave < LATE_WAVE_START:
        return 0.0
    return min(LATE_ELITE_CHANCE_CAP,
               LATE_ELITE_CHANCE_BASE + (wave - LATE_WAVE_START) * LATE_ELITE_CHANCE_PER_WAVE)


def enemy_health_for_wave(wave):
    wave = max(1, int(wave))
    if wave in ENEMY_HEALTH_BY_WAVE:
        return ENEMY_HEALTH_BY_WAVE[wave]
    return ENEMY_HEALTH_BY_WAVE[15] + (wave - 15) * 12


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

