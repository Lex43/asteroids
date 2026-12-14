import pygame
from atmosphere import ICE, EMBER, WHITE
from circleshape import CircleShape
from constants import PLAYER_RADIUS, PLAYER_TURN_SPEED, THRUST, MAX_SPEED, POWER_SECONDS
from shot import Shot, Bomb

Vector = pygame.Vector2


class Player(CircleShape):
    def __init__(self, x, y):
        super().__init__(x, y, PLAYER_RADIUS)
        self.rotation = 180
        self.turn = self.throttle = self.cooldown = 0
        self.grace = 3
        self.bombs = 2
        self.effects = {}

    @property
    def forward(self):
        return Vector(0, 1).rotate(self.rotation)

    def point(self, front, side=0):
        return self.position + self.forward * front + self.forward.rotate(90) * side

    def triangle(self):
        return [self.point(21), self.point(-14, 14), self.point(-14, -14)]

    def hits(self, rock):
        # Test the nearest copy of the rock against each hull edge.
        center = self.position + self.offset_to(rock)
        if center.distance_to(self.position) <= rock.radius:
            return True
        vertices = self.triangle()
        for index, start in enumerate(vertices):
            edge = vertices[index - 1] - start
            fraction = (center - start).dot(edge) / edge.length_squared()
            closest = start + edge * max(0, min(1, fraction))
            if closest.distance_to(center) <= rock.radius:
                return True
        return False

    def collect(self, name):
        if name in ("RAPID", "SPREAD"):
            self.effects.pop("RAPID", None)
            self.effects.pop("SPREAD", None)
        self.effects[name] = POWER_SECONDS

    @property
    def weapon(self):
        for name in ("RAPID", "SPREAD"):
            if name in self.effects:
                return name
        return "LASER"

    def update(self, dt):
        self.grace = max(0, self.grace - dt)
        self.cooldown -= dt
        self.effects = {name: t - dt for name, t in self.effects.items() if t > dt}
        keys = pygame.key.get_pressed()
        left = keys[pygame.K_a] or keys[pygame.K_LEFT]
        right = keys[pygame.K_d] or keys[pygame.K_RIGHT]
        self.turn += (right - left - self.turn) * min(1, 22 * dt)
        self.rotation += PLAYER_TURN_SPEED * self.turn * dt
        self.throttle = (keys[pygame.K_w] or keys[pygame.K_UP]) - (
            keys[pygame.K_s] or keys[pygame.K_DOWN]
        )
        boost = 1.55 if "BOOST" in self.effects else 1
        self.velocity += self.forward * self.throttle * THRUST * boost * dt
        self.velocity *= 0.44**dt
        if self.velocity.length() > MAX_SPEED * boost:
            self.velocity.scale_to_length(MAX_SPEED * boost)
        self.position += self.velocity * dt
        self.wrap()

    def shoot(self):
        if self.cooldown > 0:
            return
        self.cooldown = {"LASER": 0.21, "RAPID": 0.086, "SPREAD": 0.31}[self.weapon]
        for angle in [-15, 0, 15] if self.weapon == "SPREAD" else [0]:
            Shot(self.point(21), self.forward.rotate(angle), self.weapon)
        return self.weapon

    def drop(self):
        if self.bombs:
            self.bombs -= 1
            Bomb(self.position)
            return True

    def draw(self, screen):
        hull = [
            self.point(24),
            self.point(-17, 17),
            self.point(-10, 0),
            self.point(-17, -17),
        ]
        pygame.draw.polygon(screen, (28, 15, 9), hull)
        pygame.draw.polygon(screen, (154, 63, 16), hull, 4)
        pygame.draw.aalines(screen, WHITE, True, hull)
        for side in (-1, 1):
            pygame.draw.line(
                screen, EMBER, self.point(10), self.point(-14, side * 8), 2
            )
        pygame.draw.line(screen, WHITE, self.point(5), self.point(-4), 3)
        if self.throttle:
            length = 22 + pygame.time.get_ticks() // 15 % 12
            pygame.draw.polygon(
                screen,
                ICE if "BOOST" in self.effects else EMBER,
                [self.point(-12, 4), self.point(-length), self.point(-12, -4)],
            )
        if self.grace or "SHIELD" in self.effects:
            pygame.draw.circle(screen, ICE, self.position, 31, 1)
