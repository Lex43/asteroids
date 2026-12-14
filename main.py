import random
import pygame
from atmosphere import Sky
from constants import SCREEN_WIDTH, SCREEN_HEIGHT, VERSION
from game import Game
from interface import Interface
from logger import log_state
from sound import Audio
from scores import Scores

SIZE = SCREEN_WIDTH, SCREEN_HEIGHT


def display(fullscreen):
    try:
        if fullscreen:
            return pygame.display.set_mode(SIZE, pygame.SCALED | pygame.FULLSCREEN)
    except pygame.error:
        pass
    return pygame.display.set_mode(SIZE)


def main():
    pygame.mixer.pre_init(22050, -16, 1, 512, allowedchanges=0)
    pygame.init()
    pygame.display.set_caption(f"VOID  v{VERSION}")
    window = display(False)
    screen = pygame.Surface(SIZE)
    clock = pygame.time.Clock()
    sky = Sky()
    ui = Interface()
    audio = Audio()
    board = Scores()
    draft = ""
    origin = "title"
    pending = None
    game = None
    state = previous = "title"
    fullscreen = reduced = False
    fade = 255
    while True:
        dt = min(clock.tick(60) / 1000, 0.05)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return
            if event.type == pygame.WINDOWFOCUSLOST and state == "play":
                state = "pause"
            if event.type != pygame.KEYDOWN:
                continue
            key = event.key
            if state == "name":
                if key == pygame.K_ESCAPE:
                    state = previous
                elif key == pygame.K_BACKSPACE:
                    draft = draft[:-1]
                elif key in (pygame.K_RETURN, pygame.K_KP_ENTER) and draft.strip():
                    board.save(draft, pending)
                    pending = None
                    state = "scores"
                    audio.play("pickup")
                else:
                    char = getattr(event, "unicode", "")
                    if char and (char.isalnum() or char in " .-_"):
                        draft = (draft + char)[:12]
                continue
            if state in ("title", "over") and key == pygame.K_h:
                origin = state
                state = "scores"
            elif (state == "scores" and key == pygame.K_n) or (
                state == "over" and pending is not None and key == pygame.K_RETURN
            ):
                previous = state
                if state == "over":
                    origin = "over"
                draft = ""
                state = "name"
            elif state == "scores" and key == pygame.K_ESCAPE:
                state = origin
            elif key == pygame.K_f:
                fullscreen = not fullscreen
                window = display(fullscreen)
            elif key == pygame.K_m:
                audio.muted = not audio.muted
            elif key in (pygame.K_MINUS, pygame.K_EQUALS, pygame.K_PLUS):
                change = -1 if key == pygame.K_MINUS else 1
                audio.volume = max(0, min(10, audio.volume + change))
            elif state == "settings" and key == pygame.K_x:
                reduced = not reduced
            elif state in ("controls", "settings"):
                if key == pygame.K_ESCAPE:
                    state = previous
            elif state in ("title", "pause") and key in (pygame.K_c, pygame.K_o):
                previous = state
                state = "controls" if key == pygame.K_c else "settings"
            elif (state == "title" and key == pygame.K_RETURN) or (
                state == "over" and key == pygame.K_r
            ):
                pending = None
                game = Game(audio)
                # Boot.dev inspects the calling function for local groups.
                updatable, shots, asteroids = game.all, game.shots, game.rocks
                state = "play"
                fade = 190
            elif state == "play":
                if key in (pygame.K_ESCAPE, pygame.K_p):
                    state = "pause"
                elif key == pygame.K_b and game.player.drop():
                    audio.play("drop")
                continue
            elif state == "pause" and key in (pygame.K_ESCAPE, pygame.K_p):
                state = "play"
            elif (state == "pause" and key == pygame.K_t) or (
                state == "over" and key == pygame.K_ESCAPE
            ):
                pending = None
                state = "title"
                game = None
            elif state == "title" and key == pygame.K_ESCAPE:
                return
            audio.play("menu")

        if state == "play":
            # Small physics steps keep fast shots from skipping through rocks.
            remaining = dt
            while remaining > 0:
                step = min(remaining, 1 / 60)
                game.update(step)
                remaining -= step
            log_state()
            if not game.lives:
                state = "over"
                pending = (game.score, game.wave)
                if board.name:
                    board.save(board.name, pending)
                    pending = None
        elif state == "over":
            game.update(dt)
        audio.mix(state == "play" and game.player.throttle)
        sky.draw(screen, dt, game is None)
        if game:
            ui.field(screen, game, dt if state in ("play", "over") else 0)
        if state in ("scores", "name"):
            ui.leaderboard(screen, board, draft if state == "name" else None, pending)
        elif state != "play":
            ui.pilot = board.name
            ui.save_error = board.error
            ui.menu(screen, state, audio, game, reduced)
        shake = (
            int(game.shake) if game and not reduced and state in ("play", "over") else 0
        )
        offset = (random.randint(-shake, shake), random.randint(-shake, shake))
        window.fill("black")
        fade = max(0, fade - 420 * dt)
        screen.set_alpha(int(255 - fade) if fade else None)
        window.blit(screen, offset)
        pygame.display.flip()


if __name__ == "__main__":
    try:
        main()
    finally:
        pygame.quit()
