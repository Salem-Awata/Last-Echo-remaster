"""Data-driven weapon interface. PROTOTYPE: the game does not import this module.

Only the capacitor row describes live behaviour. Every other row is a draft that
Salem has not approved, see docs/review/C02/weapon_contract.md. Times are whole
milliseconds at base speed, distances are grid cells, angles are world degrees.
"""
from dataclasses import dataclass
import math

from last_echo.constants import (
    COMBO_WINDOW, PLAYER_ATTACK_COOLDOWN, SLASH_ARC_HALF_DEGREES, SLASH_DAMAGE_END,
    SLASH_DAMAGE_START, SLASH_DURATION, SLASH_RANGE,
)

# Extra lane half-width per degree of the Sweep upgrade.
LANE_SWEEP_CELLS_PER_DEGREE = .006


@dataclass(frozen=True)
class Weapon:
    id: str
    key: str                    # Manifest key of the ready sheet.
    shape: str                  # "arc" or "lane"
    anticipation_ms: int
    active_ms: int
    recovery_ms: int
    cooldown_ms: int            # From swing start to the next possible swing.
    combo_ms: int               # From swing start to the last chained press.
    reach: float                # To the target's edge.
    arc_half: float = 0.0       # Half angle in degrees, for arcs.
    lane_half: float = 0.0      # Half width in cells, for lanes.
    dash_reach: float = 1.4     # Reach multiplier of a dash attack.
    damage: float = 1.0         # Multiplier on the player's damage.
    knockback: float = .16
    echo_ms: int = 280          # Swing start to the first Refrain/Afterimage hit.
    effects: tuple = ("weapons/cut_1", "weapons/cut_2", "weapons/dash")
    approved: bool = False

    @property
    def total_ms(self):
        return self.anticipation_ms+self.active_ms+self.recovery_ms

    @property
    def duration(self):
        return self.total_ms/1000

    @property
    def cooldown(self):
        return self.cooldown_ms/1000

    @property
    def combo_window(self):
        return self.combo_ms/1000

    @property
    def active_start(self):
        """Contact start as a fraction of the swing, unaffected by haste."""
        return self.anticipation_ms/self.total_ms

    @property
    def active_end(self):
        return (self.anticipation_ms+self.active_ms)/self.total_ms


WEAPONS = {w.id: w for w in (
    Weapon("capacitor", "weapons/capacitor_blade", "arc", 102, 84, 114, 350, 520,
           reach=.95, arc_half=42.0, approved=True),
    Weapon("stackbreaker", "weapons/stackbreaker", "arc", 220, 110, 190, 620, 790,
           reach=1.15, arc_half=65.0, dash_reach=1.2, damage=1.75, knockback=.30, echo_ms=424,
           effects=tuple("weapons/stackbreaker_"+n for n in ("cut_1", "cut_2", "dash"))),
    Weapon("rail_lance", "weapons/rail_lance", "lane", 150, 80, 150, 440, 610,
           reach=1.40, lane_half=.20, dash_reach=1.25, damage=1.25, knockback=.20, echo_ms=324,
           effects=tuple("weapons/rail_lance_"+n for n in ("thrust", "thrust", "dash"))),
    Weapon("arc_baton", "weapons/arc_baton", "arc", 70, 80, 90, 280, 450,
           reach=.85, arc_half=45.0, damage=.8, knockback=.08, echo_ms=244,
           effects=tuple("weapons/arc_baton_"+n for n in ("snap", "snap", "dash"))),
)}
DEFAULT_WEAPON = "capacitor"


def weapon(key):
    """Unknown or unapproved saved values must never break a run."""
    return WEAPONS.get(key if isinstance(key, str) else None, WEAPONS[DEFAULT_WEAPON])


def equip(player, key):
    """Switch weapon and carry Reach, Sweep and Rhythm bonuses over unchanged."""
    old = getattr(player, "weapon", WEAPONS[DEFAULT_WEAPON])
    new = weapon(key)
    if new is not old:
        player.reach = new.reach+(player.reach-old.reach)
        player.arc = new.arc_half+(player.arc-old.arc_half)
        player.window = new.combo_window+(player.window-old.combo_window)
        player.attack_time = player.combo_timer = player.buffer = 0
        player.combo_step = 0
    player.weapon = new
    return new


def lane_half_width(player):
    """Lanes have no angle, so player.arc only holds the Sweep bonus."""
    return player.weapon.lane_half+max(0, player.arc)*LANE_SWEEP_CELLS_PER_DEGREE


def lane_contains(origin_x, origin_y, direction_x, direction_y, target_x, target_y,
                  target_radius, reach, half_width):
    """True when the target circle touches the forward rectangle."""
    dx, dy = target_x-origin_x, target_y-origin_y
    forward = dx*direction_x+dy*direction_y
    lateral = abs(dx*direction_y-dy*direction_x)
    along = min(reach, max(0, forward))
    return math.hypot(forward-along, max(0, lateral-half_width)) <= target_radius


def outline(player):
    """World points of the exact hit shape, before the target's radius."""
    dx, dy = player.attack_direction if player.attack_time else (player.aim_x, player.aim_y)
    reach = player.swing_reach if player.attack_time else player.reach
    if player.weapon.shape == "lane":
        w = lane_half_width(player)
        return [(player.x+dx*a-dy*b, player.y+dy*a+dx*b)
                for a, b in ((0, -w), (reach, -w), (reach, w), (0, w))]
    middle, half = math.atan2(dy, dx), math.radians(player.arc)
    return [(player.x, player.y)]+[
        (player.x+math.cos(middle+half*(i/8-1))*reach,
         player.y+math.sin(middle+half*(i/8-1))*reach) for i in range(17)]


def contact_step(spec, before, now, contacted):
    """Whether this frame applies contact, given swing progress before and now.

    A frame inside the active phase always does, as in the live sword. A long
    frame that jumps over the whole phase still applies it once.
    """
    if spec.active_start <= now <= spec.active_end:
        return True
    return not contacted and before < spec.active_start and now > spec.active_end


def art_progress(spec, progress):
    """Map swing progress onto the sword's body sheets, so that fallback art
    shows its contact frames exactly while this weapon can hit."""
    start, end = spec.active_start, spec.active_end
    if progress < start:
        return progress/start*SLASH_DAMAGE_START
    if progress <= end:
        return SLASH_DAMAGE_START+(progress-start)/(end-start)*(SLASH_DAMAGE_END-SLASH_DAMAGE_START)
    return SLASH_DAMAGE_END+(progress-end)/(1-end)*(1-SLASH_DAMAGE_END)


def sheet(entries, key, fallback):
    """Use a sheet only once it is exported, listed and wired."""
    entry = entries.get(key)
    return key if entry and entry.get("wired", True) and not entry.get("preview_only") else fallback


# The live constants stay the source of truth for the default row.
_sword = WEAPONS[DEFAULT_WEAPON]
if (_sword.duration, _sword.active_start, _sword.active_end, _sword.cooldown, _sword.combo_window,
        _sword.reach, _sword.arc_half) != (SLASH_DURATION, SLASH_DAMAGE_START, SLASH_DAMAGE_END,
        PLAYER_ATTACK_COOLDOWN, COMBO_WINDOW, SLASH_RANGE, SLASH_ARC_HALF_DEGREES):
    raise ValueError("The capacitor row no longer matches constants.py")
