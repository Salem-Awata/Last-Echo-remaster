"""Small cached color adjustments for environment sprites."""
from functools import lru_cache

import pygame

from last_echo.assets_config import PALETTES, BIOMES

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
