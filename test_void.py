import os

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

from collections import defaultdict
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import pygame
import main
import game
from asteroid import Asteroid
from game import Game, Pickup
from sound import Audio


class FlightTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.mixer.pre_init(22050, -16, 1)
        pygame.init()
        pygame.display.set_mode(main.SIZE)
        cls.audio = Audio()

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.enterContext(patch.object(game, "RECORD", Path(folder.name) / "best"))
        self.enterContext(patch("scores.DATA", Path(folder.name)))
        self.enterContext(patch("game.log_event"))
        self.enterContext(patch("asteroid.log_event"))
        self.run_game = Game(self.audio)
        self.ship = self.run_game.player
        for rock in self.run_game.rocks:
            rock.kill()

    def test_controls_and_wrap(self):
        keys = defaultdict(int, {pygame.K_w: 1, pygame.K_d: 1})
        with patch("pygame.key.get_pressed", return_value=keys):
            self.ship.update(0.04)
        self.assertGreater(self.ship.rotation, 180)
        self.assertLess(self.ship.velocity.y, 0)
        self.ship.position.update(-1, 721)
        self.ship.wrap()
        self.assertEqual(tuple(self.ship.position), (1279, 1))
        rock = Asteroid(2, 1, 20)
        self.assertTrue(self.ship.hits(rock))
        rock.velocity.x = -100
        rock.update(0.1)
        self.assertEqual(rock.position.x, 1272)

    def test_weapons(self):
        for name, count in [("LASER", 1), ("RAPID", 1), ("SPREAD", 3)]:
            if name != "LASER":
                self.ship.collect(name)
            self.ship.cooldown = 0
            self.assertEqual(self.ship.shoot(), name)
            self.assertIsNone(self.ship.shoot())
            self.assertEqual(len(self.run_game.shots), count)
            self.run_game.shots.update(1.1)
        self.assertTrue(self.ship.drop())
        rock = Asteroid(700, 360, 20)
        self.run_game.update(0.86)
        self.assertFalse(rock.alive())
        self.assertEqual(self.run_game.wave, 2)
        self.assertEqual(game.best_score(), 150)

    def test_splits(self):
        rock = Asteroid(300, 100, 60)
        rock.velocity.x = 100
        for expected in ([40, 40], [20] * 4, []):
            for target in self.run_game.rocks:
                target.split()
            self.assertEqual([r.radius for r in self.run_game.rocks], expected)
            for child in self.run_game.rocks:
                self.assertGreater(child.velocity.length(), 100)

    def test_pickups_damage(self):
        # Prevent a random replacement shield during the damage check.
        self.enterContext(patch("game.random.random", return_value=1.0))
        g = self.run_game
        self.ship.grace = 0
        for name in ["SHIELD", "BOOST", "SPREAD"]:
            Pickup(self.ship.position, name)
        Asteroid(640, 360, 20)
        g.update(0.01)
        self.assertEqual(len(self.ship.effects), 3)
        self.assertEqual(g.lives, 3)
        self.ship.update(13)
        self.assertFalse(self.ship.effects)
        for lives in (2, 1, 0):
            g.player.grace = 0
            Asteroid(640, 360, 20)
            g.update(0.01)
            self.assertEqual(g.lives, lives)
            if lives:
                g.update(0.01)
                self.assertEqual(g.lives, lives)
                self.assertGreater(g.player.grace, 0)

    def test_mixer(self):
        self.audio.muted = True
        self.audio.mix(True)
        self.assertEqual(self.audio.ambient.get_volume(), 0)
        self.audio.muted = False
        self.audio.mix(True)
        self.assertGreater(self.audio.engine.get_volume(), 0)

    def test_loop(self):
        states = []
        keys = iter(
            ["c", "escape", "o", "m", "-", "escape", "return", "p", "p", "b", "a", "r"]
        )

        def events():
            key = next(keys, None)
            if key is None:
                return [pygame.event.Event(pygame.QUIT)]
            return [pygame.event.Event(pygame.KEYDOWN, key=pygame.key.key_code(key))]

        def menu(ui, screen, state, *args):
            states.append(state)

        def field(ui, screen, g, dt):
            if g.bombs:
                g.lives = 0
            states.append("field")

        with (
            patch("pygame.event.get", events),
            patch.object(main.Interface, "menu", menu),
            patch.object(main.Interface, "field", field),
            patch("main.log_state"),
        ):
            main.main()
        self.assertIn("controls", states)
        self.assertIn("settings", states)
        self.assertIn("pause", states)
        self.assertIn("over", states)
        self.assertEqual(states[-1], "field")

    def test_scores(self):
        from scores import Scores

        path = game.RECORD.with_name("test.json")
        board = Scores(path)
        board.save("Lex", (500, 2))
        board.save("lex", (250, 1))
        self.assertEqual(Scores(path).leaders(), [("Lex", (500, 2))])
        for i in range(12):
            board.save(str(i), (i, 1))
        self.assertEqual(len(Scores(path).leaders()), 10)
        self.assertEqual(Scores(path).name, "11")

    def test_pilot_entry(self):
        from scores import Scores

        path = game.RECORD.with_name("test.json")
        keys = iter(
            ["h", "n", "f", "m", "x", "backspace", "return", "escape", "return"]
        )

        def events():
            key = next(keys, None)
            if not key:
                return [pygame.event.Event(pygame.QUIT)]
            return [
                pygame.event.Event(
                    pygame.KEYDOWN,
                    key=pygame.key.key_code(key),
                    unicode=key if len(key) == 1 else "",
                )
            ]

        with (
            patch("main.Scores", lambda: Scores(path)),
            patch("pygame.event.get", events),
            patch("main.log_state"),
        ):
            main.main()
        self.assertEqual(Scores(path).name, "fm")
