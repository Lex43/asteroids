"""Synthesize mono PCM clips once, using only the standard library."""

from array import array
import math
import random
import pygame

RATE = 22050


def synth(start, end, seconds, noise=0, loop=False):
    samples = array("h")
    phase = 0
    count = int(RATE * seconds)
    for i in range(count):
        t = i / count
        phase += math.tau * (start + (end - start) * t) / RATE
        wave = math.sin(phase) + 0.35 * math.sin(phase * 1.5)
        wave += noise * random.uniform(-1, 1)
        envelope = 1 if loop else min(1, i / 70) * (1 - t) ** 2
        samples.append(int(8500 * wave * envelope))
    return pygame.mixer.Sound(buffer=samples)


class Audio:
    def __init__(self):
        self.volume = 6
        self.muted = False
        self.ready = bool(pygame.mixer.get_init())
        if not self.ready:
            return
        pygame.mixer.set_num_channels(24)
        pygame.mixer.set_reserved(2)
        self.clips = {
            "LASER": synth(930, 120, 0.21),
            "RAPID": synth(1350, 380, 0.1),
            "SPREAD": synth(580, 100, 0.32, 0.22),
            "drop": synth(260, 60, 0.6),
            "rock": synth(120, 32, 0.36, 0.8),
            "blast": synth(90, 26, 0.97, 1),
            "pickup": synth(410, 1250, 0.42),
            "shield": synth(170, 900, 0.7),
            "damage": synth(240, 32, 0.88, 0.6),
            "menu": synth(690, 480, 0.12),
        }
        self.engine = pygame.mixer.Channel(0)
        self.ambient = pygame.mixer.Channel(1)
        self.mix(False)
        self.engine.play(synth(72, 72, 1, 0.4, True), -1)
        self.ambient.play(synth(54, 56, 6, 0, True), -1)

    def mix(self, thrust):
        if self.ready:
            gain = 0 if self.muted else self.volume / 10
            self.engine.set_volume(0.27 * gain if thrust else 0)
            self.ambient.set_volume(0.28 * gain)
            for clip in self.clips.values():
                clip.set_volume(gain)

    def play(self, name):
        if self.ready:
            self.clips[name].play()
