import pygame
from circleshape import CircleShape
import random
from logger import log_event
from constants import ASTEROID_MIN_RADIUS


class Asteroid(CircleShape):
    def __init__(self, x, y, radius):
        super().__init__(x, y, radius)

        self.spin = random.uniform(-55, 55)
        self.angle = random.randrange(360)
        self.points = [
            pygame.Vector2(radius * random.uniform(0.76, 1.14), 0).rotate(i * 24)
            for i in range(15)
        ]

    def draw(self, screen):
        rim = [self.position + p.rotate(self.angle) for p in self.points]
        pygame.draw.polygon(screen, (23, 20, 23), rim)
        for i in (2, 6, 11):
            facet = [rim[i - 1], rim[i], self.position.lerp(rim[i + 2], 0.52)]
            pygame.draw.polygon(screen, (58, 43, 38), facet)
        pygame.draw.aalines(screen, (225, 176, 128), True, rim)
        pygame.draw.lines(screen, (255, 214, 162), False, rim[:4], 2)

    def update(self, dt):
        self.position += self.velocity * dt
        self.wrap()
        self.angle += self.spin * dt

    def split(self):
        self.kill()

        if self.radius <= ASTEROID_MIN_RADIUS:
            return

        log_event("asteroid_split")

        angle = random.uniform(20, 50)

        velocity1 = self.velocity.rotate(angle)
        velocity2 = self.velocity.rotate(-angle)

        new_radius = self.radius - ASTEROID_MIN_RADIUS

        asteroid1 = Asteroid(self.position.x, self.position.y, new_radius)
        asteroid2 = Asteroid(self.position.x, self.position.y, new_radius)

        asteroid1.velocity = velocity1 * 1.2
        asteroid2.velocity = velocity2 * 1.2
