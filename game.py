import random
from pathlib import Path

import pygame
from asteroid import Asteroid
from asteroidfield import spawn_wave
from atmosphere import EMBER, ICE, Sparks
from circleshape import CircleShape
from constants import SCREEN_WIDTH as W, SCREEN_HEIGHT as H, BOMB_RADIUS
from logger import log_event
from player import Player
from shot import Shot, Bomb

from scores import DATA

RECORD = DATA / "best"


def best_score():
    try:
        if not RECORD.exists() and RECORD.parent == DATA:
            return int(Path(__file__).with_name(".void-best").read_text())
        return int(RECORD.read_text())
    except (OSError, ValueError):
        return 0


class Pickup(CircleShape):
    def __init__(self, position, name):
        super().__init__(*position, 16)
        self.name = name
        self.life = 10

    def update(self, dt):
        self.life -= dt
        if self.life <= 0:
            self.kill()

    def draw(self, screen):
        x, y = self.position
        pygame.draw.lines(
            screen, ICE, True, [(x, y - 15), (x + 15, y), (x, y + 15), (x - 15, y)], 2
        )


class Game:
    def __init__(self, sound):
        self.sound = sound
        self.all = pygame.sprite.Group()
        self.rocks = pygame.sprite.Group()
        self.shots = pygame.sprite.Group()
        self.bombs = pygame.sprite.Group()
        self.items = pygame.sprite.Group()
        Asteroid.containers = self.all, self.rocks
        Shot.containers = self.all, self.shots
        Bomb.containers = self.all, self.bombs
        Pickup.containers = self.all, self.items
        Player.containers = (self.all,)
        self.player = Player(W / 2, H / 2)
        self.lives = 3
        self.score = self.wave = self.shake = 0
        self.best = best_score()
        self.sparks = Sparks()
        self.rings = []
        self.next_wave()

    def next_wave(self):
        self.wave += 1
        self.banner = 2
        if self.wave > 1:
            self.player.bombs = min(3, self.player.bombs + 1)
        spawn_wave(self.wave, self.player)

    def destroy(self, rock):
        log_event("asteroid_shot")
        self.score += {60: 50, 40: 100, 20: 150}[rock.radius]
        self.sparks.burst(rock.position, rock.radius)
        self.sound.play("rock")
        self.shake = max(self.shake, 2)
        if random.random() < 0.16 and len(self.items) < 3:
            name = random.choice(["RAPID", "SPREAD", "SHIELD", "BOOST"])
            if self.lives < 3 and random.random() < 0.18:
                name = "LIFE"
            Pickup(rock.position, name)
        rock.split()

    def impact(self, rock):
        ship = self.player
        if "SHIELD" in ship.effects:
            self.sparks.burst(rock.position, 30, ICE)
            self.sound.play("shield")
            self.destroy(rock)
            return
        log_event("player_hit")
        self.lives -= 1
        self.shake = 6
        self.sparks.burst(ship.position, 100)
        self.sound.play("damage")
        ship.kill()
        if self.lives:
            self.player = Player(W / 2, H / 2)
            self.player.bombs = ship.bombs

    def update(self, dt):
        self.shake = max(0, self.shake - dt * 18)
        self.rings = [(pos, t - dt) for pos, t in self.rings if t > dt]
        if not self.lives:
            return
        self.banner -= dt
        self.all.update(dt)
        ship = self.player
        if ship.throttle:
            self.sparks.exhaust(ship)
        if pygame.key.get_pressed()[pygame.K_SPACE]:
            weapon = ship.shoot()
            if weapon:
                self.sound.play(weapon)
        for item in self.items:
            if ship.collides_with(item):
                if item.name == "LIFE":
                    self.lives = min(3, self.lives + 1)
                else:
                    ship.collect(item.name)
                self.sound.play("shield" if item.name == "SHIELD" else "pickup")
                self.sparks.burst(ship.position, 22, ICE)
                item.kill()
        for bomb in self.bombs:
            if bomb.fuse <= 0:
                bomb.kill()
                self.rings.append((bomb.position, 0.36))
                self.sound.play("blast")
                self.shake = 5
                for rock in self.rocks:
                    if bomb.offset_to(rock).length() <= BOMB_RADIUS + rock.radius:
                        self.destroy(rock)
        for rock in self.rocks:
            for shot in self.shots:
                if rock.collides_with(shot):
                    shot.kill()
                    self.destroy(rock)
                    break
            if rock.alive() and not ship.grace and ship.hits(rock):
                self.impact(rock)
                break
        if self.score > self.best:
            self.best = self.score
            try:
                RECORD.parent.mkdir(parents=True, exist_ok=True)
                RECORD.write_text(str(self.best))
            except OSError:
                pass
        if not self.rocks and self.lives:
            self.next_wave()
