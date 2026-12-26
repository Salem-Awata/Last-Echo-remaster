import colorsys
import itertools
import unittest

import pygame

from last_echo.asset_visuals import warning
from last_echo.assets_config import BORDER, CUES, DANGER, GUARD


def brightness(color):
    return pygame.Color(*color).hsla[2]


class CueTests(unittest.TestCase):
    def test_hue_separation(self):
        # The first color identifies each cue. Later ones are borders and materials,
        # and ART_BIBLE.md shares frost between protection and the danger border.
        for a,b in itertools.combinations(CUES,2):
            x,y = CUES[a][0],CUES[b][0]
            h,s,_ = colorsys.rgb_to_hsv(*x)
            k,t,_ = colorsys.rgb_to_hsv(*y)
            hue = min(abs(h-k),1-abs(h-k))*360
            self.assertTrue(hue > 9 or abs(s-t) > .3,(a,b,x,y))

    def test_damage_and_protection_differ_in_color_and_brightness(self):
        self.assertNotEqual(DANGER,GUARD)
        self.assertGreater(brightness(GUARD)-brightness(DANGER),20)

    def test_warning_fills_with_danger_inside_its_border(self):
        points = [(50,5),(95,50),(50,95),(5,50)]
        filled = []
        for progress in (0,.5,1):
            surface = pygame.Surface((100,100))
            warning(surface,points,progress)
            colors = [tuple(surface.get_at((x,y)))[:3] for x in range(100) for y in range(100)]
            filled.append(colors.count(DANGER))
            self.assertIn(BORDER,colors)
        self.assertLess(filled[0],filled[1])
        self.assertLess(filled[1],filled[2])


if __name__=="__main__":
    for key,colors in CUES.items():
        print(key,colors)
    unittest.main()
