"""Wave rewards and small shop choices."""
import math
import random

from last_echo.constants import (
    COIN_PICKUP_RADIUS, COIN_VALUE, SHOP_PRICES, STEEL_WAVE_START,
    STEEL_WORLD_DROP_RATE, steel_kill_drop_rate,
)

from pathlib import Path
import json
import sys

WEB = sys.platform == "emscripten"

SAVE = Path(__file__).resolve().parents[1] / "saves" / "profile.json"


def score_row(entry):
    """One readable leaderboard row, or None for a damaged entry."""
    if isinstance(entry, list) and entry:
        entry = entry[0]        # Old [score, seed] pairs.
    row = entry if isinstance(entry, dict) else {"score": entry}
    score = row.get("score", 0)
    if type(score) not in (int, float) or type(score) is float and not math.isfinite(score):
        return None
    if "name" not in row:
        return {"name": "---", "score": int(score)}
    row = dict(row, score=score)
    if not isinstance(row["name"], str):
        row["name"] = "---"
    if not isinstance(row.get("level", ""), str):
        del row["level"]
    return row


def read_profile():
    """The stored profile, or None when it is missing or cannot be read. Never writes."""
    try:
        if WEB:
            from platform import window
            data = json.loads(window.localStorage.getItem("last_echo") or "")
        else:
            data = json.loads(SAVE.read_text())
    except (OSError, ValueError):
        return None
    if not isinstance(data, dict) or not isinstance(data.get("scores"), list):
        return None
    data["scores"] = [row for row in map(score_row, data["scores"]) if row]
    for field in ("name", "level"):
        if not isinstance(data.get(field, ""), str):
            del data[field]
    return data


def profile():
    return read_profile() or {"scores":[]}


def save(data):
    """Write the profile. An unreadable one is set aside first, not replaced."""
    try:
        damaged = read_profile() is None
        if WEB:
            from platform import window
            old = window.localStorage.getItem("last_echo")
            if damaged and old:
                window.localStorage.setItem("last_echo_damaged", old)
            window.localStorage.setItem("last_echo", json.dumps(data))
            return
        SAVE.parent.mkdir(exist_ok=True)
        temp = SAVE.with_suffix(".tmp")
        temp.write_text(json.dumps(data))
        if damaged and SAVE.exists():
            SAVE.replace(SAVE.with_suffix(".damaged.json"))
        temp.replace(SAVE)
    except Exception as error:
        print("Save failed", error)


# Attribute, additive change, display text. Three weights give common, rare and legendary.
PERKS = {
    "Edge": ("damage",4,"+4 damage"),
    "Stride": ("speed",.4,"+0.4 speed"),
    "Reach": ("reach",.18,"+1.8 range"),
    "Sweep": ("arc",8,"Wider pulse"),
    "Rhythm": ("window",.2,"+0.2s burst"),
    "Tempo": ("haste",.1,"+10% fire rate"),
    "Heart": ("max_health",20,"+20 max HP and heal"),
    "Mend": ("regen",6,"Heal 6 each clear"),
    "Toll": ("bounty",2,"+2 coins per kill"),
    "Fang": ("leech",1,"Heal 1 per hit"),
    "Crush": ("finish",.5,"+50% finisher damage"),
    "Lunge": ("rush",.6,"+60% dash damage"),
    "Guard": ("armor",2,"Block 2 per hit"),
    "Reflex": ("recovery",.15,"Faster dash reset"),
    "Cull": ("execute",.12,"Execute below +12% HP"),
    "Refrain": ("echo",1,"Finisher repeats"),
    "Afterimage": ("trail",1,"Dash repeats shot"),
    "Phoenix": ("revive",1,"Revive at half HP"),
}
UPGRADES = {name:(name,entry[2]) for name,entry in PERKS.items()}
WEIGHTS = dict(zip(PERKS,[10]*9+[4]*6+[1]*3))
RARITY = {10:"COMMON",4:"RARE",1:"LEGENDARY"}


def shop_choices(seed, wave, exclude=()):
    rng = random.Random(seed + wave*311)
    pool = list(PERKS)
    result = []
    while len(result) < 3:
        choice = rng.choices(pool,[WEIGHTS[k] for k in pool])[0]
        pool.remove(choice)
        if choice not in exclude:
            result.append(choice)
    return result


def boss_upgrade(seed, wave, exclude=()):
    """The rare or legendary upgrade offered after a boss. Never a revive.

    exclude holds the cards already in this shop.
    """
    pool = [k for k in PERKS if WEIGHTS[k] < 10 and k not in ("Phoenix", *exclude)]
    return random.Random(seed + wave*617).choice(pool)


class Rewards:
    def __init__(self):
        self.coins = 0
        self.wave_coins = 0
        self.drops = []
        self.dash_multiplier = 1.0
        self.kill_drop_rate = 1.0
        self.drop_credit = 0.0
        self.world_drop_rate = 1.0
        self.world_drop_credit = 0.0
        self.bonus_multiplier = 1.0
        self.bonus_credit = 0.0

    def configure_wave(self, wave, steel=False):
        if steel and wave >= STEEL_WAVE_START:
            rate = steel_kill_drop_rate(wave)
            self.kill_drop_rate = rate
            self.bonus_multiplier = rate
        else:
            self.kill_drop_rate = 1.0
            self.bonus_multiplier = 1.0
        self.world_drop_rate = STEEL_WORLD_DROP_RATE if steel else 1.0
        self.drop_credit = 0.0
        self.world_drop_credit = 0.0
        self.bonus_credit = 0.0
        self.wave_coins = 0

    def drop(self, x, y):
        self.drops.append((x, y))

    def kill_drop(self, x, y):
        self.drop_credit += self.kill_drop_rate
        count = int(self.drop_credit + 1e-9)
        if count:
            self.drop_credit = max(0.0, self.drop_credit - count)
            for _ in range(count):
                self.drop(x, y)

    def world_drop(self, x, y):
        self.world_drop_credit += self.world_drop_rate
        count = int(self.world_drop_credit + 1e-9)
        if count:
            self.world_drop_credit = max(0.0, self.world_drop_credit - count)
            for _ in range(count):
                self.drop(x, y)

    def bonus_coins(self, amount):
        if amount <= 0:
            return
        total = amount * self.bonus_multiplier + self.bonus_credit
        whole = int(total + 1e-9)
        self.bonus_credit = max(0.0, total - whole)
        self.coins += whole
        self.wave_coins += whole

    def collect(self, player):
        remaining = []
        for x, y in self.drops:
            if math.hypot(x - player.x, y - player.y) <= COIN_PICKUP_RADIUS:
                self.coins += COIN_VALUE
                self.wave_coins += COIN_VALUE
            else:
                remaining.append((x, y))
        self.drops = remaining

    def buy(self, key, player, price=None):
        """Buy a service at its base price, or at the given shop price."""
        if price is None:
            price = SHOP_PRICES.get(key)
        if price is None or self.coins < price:
            return False
        self.coins -= price
        if key == "health":
            player.max_health = int(round(player.max_health)) + 15
            player.health = int(round(player.health)) + 15
        elif key == "heal":
            player.health = min(int(round(player.max_health)),
                                int(round(player.health)) + 30)
        elif key == "speed":
            player.speed *= 1.05
        elif key == "dash":
            self.dash_multiplier = max(0.5, self.dash_multiplier * 0.9)
        return True
