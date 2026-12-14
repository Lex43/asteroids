import pygame
from atmosphere import ICE, WHITE, EMBER
from circleshape import CircleShape
from constants import SHOT_RADIUS


class Shot(CircleShape):
    def __init__(self, position, direction, weapon):
        super().__init__(*position, SHOT_RADIUS)
        self.velocity = direction * 710
        self.color = {"LASER": EMBER, "RAPID": ICE, "SPREAD": (200, 150, 255)}[weapon]
        self.life = 1.05

    def draw(self, screen):
        for width, brightness in [(7, 0.22), (3, 1), (1, 1)]:
            color = WHITE if width == 1 else [int(v * brightness) for v in self.color]
            pygame.draw.line(
                screen,
                color,
                self.position,
                self.position - self.velocity * 0.029,
                width,
            )

    def update(self, dt):
        self.position += self.velocity * dt
        self.wrap()
        self.life -= dt
        if self.life <= 0:
            self.kill()


class Bomb(CircleShape):
    def __init__(self, position):
        super().__init__(*position, 7)
        self.fuse = 0.85

    def update(self, dt):
        self.fuse -= dt

    def draw(self, screen):
        pygame.draw.circle(screen, WHITE, self.position, 5)
        pygame.draw.circle(screen, EMBER, self.position, max(7, int(self.fuse * 50)), 2)
