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

