from array import array
import math

import pygame


class SoundHooks:
    def __init__(self):
        self.sounds = {}
        try:
            if pygame.mixer.get_init() is None:
                pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=256)
            self.sounds = {
                "tap": self.make_tone(620, 0.035),
                "success": self.make_tone(880, 0.07),
                "error": self.make_tone(220, 0.07),
            }
        except pygame.error:
            self.sounds = {}

    @staticmethod
    def make_tone(frequency, duration):
        sample_rate = 22050
        samples = array(
            "h",
            (
                int(32767 * 0.12 * math.sin(2 * math.pi * frequency * index / sample_rate))
                for index in range(int(sample_rate * duration))
            ),
        )
        return pygame.mixer.Sound(buffer=samples.tobytes())

    def play(self, name):
        sound = self.sounds.get(name)
        if sound is not None:
            try:
                sound.play()
            except pygame.error:
                return
