import pygame


# Base class for game objects
class CircleShape(pygame.sprite.Sprite):
    containers: tuple[pygame.sprite.Group, ...]

    def __init__(self, x: float, y: float, radius: float) -> None:
        # we will be using this later
        if hasattr(self, "containers"):
            super().__init__(*self.containers)
        else:
            super().__init__()

        self.position: pygame.Vector2 = pygame.Vector2(x, y)
        self.velocity = pygame.Vector2(0, 0)
        self.radius = radius

    def draw(self, screen: pygame.Surface) -> None:
        # must override
        pass

    def update(self, dt: float) -> None:
        # must override
        pass

    def collides_with(self, other):
        distance = self.offset_to(other).length()
        return distance <= self.radius + other.radius

    def wrap(self):
        from constants import SCREEN_WIDTH, SCREEN_HEIGHT

        self.position.x %= SCREEN_WIDTH
        self.position.y %= SCREEN_HEIGHT

    def offset_to(self, other):
        """Shortest displacement across a repeating playfield."""
        from constants import SCREEN_WIDTH as W, SCREEN_HEIGHT as H

        x, y = other.position - self.position
        return pygame.Vector2((x + W / 2) % W - W / 2, (y + H / 2) % H - H / 2)
