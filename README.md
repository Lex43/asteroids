# VOID · v0.3.0

A lone ship crosses an eclipse. Clear each sector before the fragments close in.

VOID started as my Boot.dev Asteroids project. The original lives on the
`bootdev-original` branch at `1db797e`. The enhanced game lives on `void-enhanced`.

## How I built VOID

I built the original Asteroids game while learning Python through Boot.dev.
For VOID, I wanted the player to feel alone in the shadow of an eclipse.
I set the visual direction, chose the flight mechanics and weapons, and
worked with OpenAI Codex to turn that brief into a playable game.

Codex wrote much of the enhanced Python code, including the procedural
art and sound, and wrote and ran automated tests. I’m using this version
to study how the code shapes what you see, hear and feel in flight.

## Run

Install [uv](https://docs.astral.sh/uv/getting-started/installation/), open a terminal
in this directory and run the following commands. The first run may download Python
3.13 and Pygame 2.6.1.

```sh
uv sync --locked
uv run main.py
```

Start in a 1280 × 720 window. Headphones at low volume are a good starting point.
The game also works without a sound device.

## Flight manual

| Keys | Action |
| --- | --- |
| Enter | Launch from title |
| W/S or up/down | Thrust or reverse. Release to coast |
| A/D or left/right | Rotate |
| Space | Hold to fire |
| B | Drop a stationary bomb. Detonates after 0.85 seconds, safe for the ship |
| P or Esc | Pause or resume |
| C / O | Controls / settings from title or pause |
| X | Toggle camera shake in settings |
| M / minus / plus or equals | Mute / quieter / louder |
| F | Toggle fullscreen |
| T | Return to title from pause, ending the run |
| R | Restart after signal loss |
| Esc | Back from submenus or game over, quit from title |

Start with three lives, three seconds of protection and two bombs. Clear a wave
to recover one bomb, up to three. Space wraps around both axes. Shots last
1.05 seconds. Large, medium and small rocks award 50, 100 and 150 points.
A hit breaks a large or medium rock into two faster fragments. A bomb breaks
one generation within 210 pixels, so watch for incoming debris.

Collect cyan diamonds before they vanish after ten seconds. Shield breaks rocks
on contact. Boost raises thrust and top speed. Rapid and spread replace one
another. Each lasts twelve seconds. Life repairs one lost hull. Dying clears
temporary effects. New waves increase the number and speed of rocks up to a cap.

Press **H** on the title screen, then **N** to set a pilot name before playing.
You can also press **Enter** after your first game to claim that score.
Each completed run automatically updates your personal best. Switch pilots
before handing the keyboard to a friend. Ties favor the higher sector.
The top ten are local to your computer account. No scores are uploaded.

Records live in `~/Library/Application Support/VOID` on macOS and
`~/.void` elsewhere. Earlier unnamed records remain separate from the board. Changes last only for
the session if saving fails. Settings reset at launch. Boot.dev logs are written
in the working directory. The program creates its own graphics and audio.

## Read the code

1. Start in `main.py` for events, state transitions and small physics steps.
2. Follow `Game.update` in `game.py` for sprite groups, pickups, scoring and collisions.
3. Compare `circleshape.py` with `player.py`. The shortest displacement across a
   seam makes a target just beyond the opposite edge reachable. Projecting the
   rock center onto a hull edge finds the nearest point on that edge.
4. Trace the wave budget in `asteroidfield.py`, splitting in `asteroid.py`,
   and projectile and bomb lifetimes in `shot.py`. Tune movement in `constants.py`.
5. Explore `atmosphere.py` for cached scenery and particles, `interface.py` for
   drawing and menus, `sound.py` for synthesized PCM, and `logger.py` for course logs.

Run `uv run python -m unittest -v` for the headless checks in `test_void.py`.

## Coursework

[![Boot.dev Learn Object Oriented Programming in Python certificate](https://api.boot.dev/v1/static/certificate/90992e86-e738-423b-9547-4bdebbddbb9b)](https://www.boot.dev/certificates/90992e86-e738-423b-9547-4bdebbddbb9b)
