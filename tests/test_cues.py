import colorsys
import itertools
import unittest
from last_echo.assets_config import CUES


class CueTests(unittest.TestCase):
    def test_hue_separation(self):
        for a,b in itertools.combinations(CUES,2):
            for x,y in itertools.product(CUES[a],CUES[b]):
                h,s,_ = colorsys.rgb_to_hsv(*x)
                k,t,_ = colorsys.rgb_to_hsv(*y)
                if min(s,t) > .05:
                    self.assertGreater(min(abs(h-k),1-abs(h-k))*360,9,(a,b,x,y))


if __name__=="__main__":
    for key,colors in CUES.items():
        print(key,colors)
    unittest.main()
