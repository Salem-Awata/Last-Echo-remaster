"""Wave rewards and small shop choices."""
import math
import random

from last_echo.constants import COIN_PICKUP_RADIUS, COIN_VALUE, SHOP_PRICES

UPGRADES = {
    "health": ("Vitality", "Increase maximum health by 15"),
    "heal": ("Repair", "Restore 30 health"),
    "speed": ("Agility", "Increase movement speed by 5%"),
    "dash": ("Recovery", "Reduce dash cooldown by 10%"),
}


def shop_choices(seed, wave):
    rng = random.Random(seed + wave * 311)
    return rng.sample(list(UPGRADES), 3)


class Rewards:
    def __init__(self):
        self.coins = 0
        self.drops = []
        self.dash_multiplier = 1.0

    def drop(self, x, y):
        self.drops.append((x, y))

    def collect(self, player):
        remaining = []
        for x, y in self.drops:
            if math.hypot(x - player.x, y - player.y) <= COIN_PICKUP_RADIUS:
                self.coins += COIN_VALUE
            else:
                remaining.append((x, y))
        self.drops = remaining

    def buy(self, key, player):
        price = SHOP_PRICES.get(key)
        if price is None or self.coins < price:
            return False
        self.coins -= price
        if key == "health":
            player.max_health += 15
            player.health += 15
        elif key == "heal":
            player.health = min(player.max_health, player.health + 30)
        elif key == "speed":
            player.speed *= 1.05
        elif key == "dash":
            self.dash_multiplier = max(0.5, self.dash_multiplier * 0.9)
        return True
