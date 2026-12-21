"""Original synthesized PCM tones. No audio files required."""
from array import array
import math
import pygame


class Audio:
    def __init__(self):
        self.volume = .35
        self.loop = None
        self.bank = {}
        info = pygame.mixer.get_init()
        if not info or info[1] != -16:
            return
        rate, _, channels = info
        for key, hz in dict(hit=105, slash=390, dash=220, pickup=880, level=660,
                            cold=110, ash=82, dusk=147).items():
            ambient = key in ("cold","ash","dusk")
            length = rate*2 if ambient else int(rate*(.35 if key=="level" else .13))
            pcm = array("h")
            for i in range(length):
                u = i/length
                phase = math.tau*hz*i/rate
                if ambient:
                    sample = 950*(math.sin(phase)+.6*math.sin(phase*1.5))*(.7+.3*math.cos(math.tau*u))
                else:
                    bend = .4 if key in ("level","pickup") else -.4
                    sample = 10500*(1-u)**2*math.sin(phase*(1+bend*u))
                pcm.extend([int(sample)]*channels)
            self.bank[key] = pygame.mixer.Sound(buffer=pcm.tobytes())

    def play(self,key,loop=False):
        if key not in self.bank:
            return
        sound = self.bank[key]
        sound.set_volume(self.volume)
        if loop:
            if self.loop == sound:
                return
            if self.loop:
                self.loop.stop()
            self.loop = sound
        sound.play(-1 if loop else 0)
