"""Paint the eclipse once. Only the foreground stars move each frame."""

import math
import random

import pygame

from constants import SCREEN_WIDTH as W, SCREEN_HEIGHT as H

ICE = (169, 246, 255)
EMBER = (255, 139, 78)
WHITE = (255, 245, 226)


def eclipse():
    rng = random.Random(83)
    sky = pygame.Surface((W, H))
    sky.fill((4, 7, 15))
    center = (640, 328)
    for r in range(620, 165, -1):
        heat = math.exp(-(r - 166) / 93)
        color = (4 + 163 * heat, 7 + 43 * heat, 15 + 9 * heat)
        pygame.draw.circle(sky, color, center, r)
    for _ in range(2400):
        x, y = rng.randrange(W), rng.randrange(H)
        light = rng.randrange(20, 130)
        sky.set_at((x, y), (light, light, light + 18))

    # Dust follows flattened orbits inclined toward the upper right.
    dust = pygame.Surface((W, H))
    for _ in range(78000):
        angle = rng.random() * math.tau
        radius = 175 + rng.expovariate(1 / 195)
        x = math.cos(angle) * radius
        y = math.sin(angle) * radius * 0.09 - x * 0.19
        y += rng.gauss(0, 2 + rng.random() ** 4 * 42)
        intensity = int(rng.uniform(20, 230) * 185 / radius)
        dust.set_at(
            (int(640 + x), int(328 + y)), (intensity, intensity // 2, intensity // 5)
        )
    sky.blit(dust, (0, 0), special_flags=pygame.BLEND_ADD)
    for radius, color in [(170, (249, 101, 42)), (168, WHITE), (165, (6, 7, 14))]:
        pygame.draw.circle(sky, color, center, radius)
    # Sparse grain is baked into the sky instead of recomputed per frame.
    for _ in range(65000):
        point = rng.randrange(W), rng.randrange(H)
        grain = rng.randrange(1, 9)
        sky.set_at(point, [min(255, c + grain) for c in sky.get_at(point)[:3]])
    return sky


class Sky:
    def __init__(self):
        self.poster = eclipse()
        self.field = self.poster.copy()
        self.field.fill((64, 75, 100), special_flags=pygame.BLEND_MULT)
        self.stars = [
            (random.randrange(W), random.randrange(H), i % 3 + 1) for i in range(150)
        ]
        self.time = 0

    def draw(self, screen, dt, title):
        self.time += dt
        screen.blit(self.poster if title else self.field, (0, 0))
        for x, y, depth in self.stars:
            point = (int((x - self.time * depth * 6) % W), y)
            pygame.draw.circle(screen, (55 * depth, 63 * depth, 74 * depth), point, 1)


def logo(screen):
    ink = (255, 248, 231)
    x, y, height = 407, 265, 126
    # A hand-lettered wordmark with a hollow orbital O.
    pygame.draw.polygon(
        screen,
        ink,
        [
            (x, y),
            (x + 26, y),
            (x + 65, y + 94),
            (x + 104, y),
            (x + 130, y),
            (x + 78, y + height),
            (x + 52, y + height),
        ],
    )
    pygame.draw.circle(screen, ink, (619, 328), 65, 23)
    pygame.draw.rect(screen, ink, (712, y, 23, height))
    pygame.draw.rect(
        screen,
        ink,
        (772, y, 101, height),
        border_top_right_radius=51,
        border_bottom_right_radius=51,
        width=22,
    )


class Sparks:
    def __init__(self):
        self.pieces = []

    def exhaust(self, ship):
        direction = ship.forward * -ship.throttle
        velocity = direction.rotate(random.uniform(-9, 9)) * random.uniform(60, 150)
        origin = ship.point(-15 * ship.throttle)
        color = ICE if "BOOST" in ship.effects else EMBER
        self.pieces.append((origin, velocity, 0.26, color))

    def burst(self, position, count, color=EMBER):
        for _ in range(count):
            speed = pygame.Vector2(random.uniform(40, 290), 0).rotate(
                random.randrange(360)
            )
            self.pieces.append(
                (position.copy(), speed, random.uniform(0.15, 0.75), color)
            )

    def draw(self, screen, dt):
        remaining = []
        for pos, speed, life, color in self.pieces:
            life -= dt
            if life > 0:
                pos += speed * dt
                speed *= 0.04**dt
                tint = [int(c * min(1, life * 4)) for c in color]
                pygame.draw.line(screen, tint, pos, pos + speed * 0.04, 2)
                remaining.append((pos, speed, life, color))
        self.pieces = remaining
