"""Small cached color adjustments for environment sprites."""
from functools import lru_cache

import pygame

# Target hue in degrees, saturation in percent, brightness multiplier.
PALETTES = {
    "cold": (205, 32, 0.85),
    "crimson": (350, 58, 0.90),
    "gold": (42, 52, 0.96),
    "ash": (350, 48, 0.77),
    "dusk": (270, 38, 0.92),
}


# One environment palette for the whole map.
BIOMES = {
    "cold": {"name": "Steel Archive", "floor": (26, 50, 68), "corridor": (42, 67, 87)},
    "ash": {"name": "Ash Citadel", "floor": (59, 39, 49), "corridor": (72, 48, 57)},
    "dusk": {"name": "Violet Vault", "floor": (48, 37, 76), "corridor": (61, 48, 92)},
}


def biome_for_wave(wave):
    if wave <= 5:
        return "cold"
    if wave <= 10:
        return "ash"
    return "dusk"


def room_palette(room):
    if room is not None and room.room_type == "boss":
        return "crimson"
    if room is not None and room.room_type == "treasure":
        return "gold"
    return "cold"


@lru_cache(maxsize=512)
def recolor_sprite(sprite, hue_shift, saturation, brightness):
    """Shift hue and blend saturation while keeping the original shading and alpha."""
    result = sprite.copy()
    target_hue = (sprite_hue(sprite) + hue_shift) % 360
    for y in range(sprite.get_height()):
        for x in range(sprite.get_width()):
            color = sprite.get_at((x, y))
            if color.a == 0:
                continue
            h, s, v, a = color.hsva
            # Pull each color toward the palette so warm caps and blue sides
            # stay in the same color family.
            hue_delta = (target_hue - h + 180) % 360 - 180
            color.hsva = ((h + hue_delta * 0.9) % 360, s * 0.4 + saturation * 0.6,
                          min(100, v * brightness), a)
            result.set_at((x, y), color)
    return result


@lru_cache(maxsize=256)
def sprite_hue(sprite):
    # The average hue lets blue walls and warm floors share a palette.
    return pygame.Color(*pygame.transform.average_color(sprite, consider_alpha=True)).hsva[0]


def palette_sprite(sprite, palette):
    hue, saturation, brightness = PALETTES[palette]
    shift = (hue - sprite_hue(sprite) + 180) % 360 - 180
    return recolor_sprite(sprite, shift, saturation, brightness)
