import random
import pygame
from asteroid import Asteroid
from constants import SCREEN_WIDTH as W, SCREEN_HEIGHT as H, ASTEROID_MIN_RADIUS


def spawn_wave(number, player):
    # Leave a safe corridor around the ship, including across seams.
    for i in range(min(11, 2 + number)):
        rock = Asteroid(0, 0, ASTEROID_MIN_RADIUS * random.choice([2, 3]))
        while player.offset_to(rock).length() < 280 or rock.position == (0, 0):
            rock.position.update(random.randrange(W), random.randrange(H))
        speed = random.uniform(46, 85) + min(90, number * 5)
        rock.velocity = pygame.Vector2(speed, 0).rotate(random.randrange(360))
