import pygame
from atmosphere import WHITE, EMBER, ICE, logo
from constants import VERSION, SCREEN_WIDTH as W, SCREEN_HEIGHT as H, BOMB_RADIUS


class Interface:
    def __init__(self):
        self.pilot = ""
        self.save_error = False
        self.fonts = {}
        self.veil = pygame.Surface((W, H))
        self.veil.fill((3, 4, 8))
        self.veil.set_alpha(192)

    def text(self, screen, message, y, size=24, color=WHITE, x=640):
        if size not in self.fonts:
            self.fonts[size] = pygame.font.Font(None, size)
        label = self.fonts[size].render(message, True, color)
        screen.blit(label, label.get_rect(center=(x, y)))

    def field(self, screen, game, dt):
        for sprite in game.all:
            # Mirror objects touching a seam so wrapped collisions are visible.
            x, y = sprite.position
            for dx in (0, W if x < 80 else -W):
                for dy in (0, H if y < 80 else -H):
                    if dx and 80 <= x <= W - 80 or dy and 80 <= y <= H - 80:
                        continue
                    sprite.position.update(x + dx, y + dy)
                    sprite.draw(screen)
            sprite.position.update(x, y)
        for pos, time in game.rings:
            radius = int(BOMB_RADIUS * (1 - time / 0.36))
            for dx in (-W, 0, W):
                for dy in (-H, 0, H):
                    pygame.draw.circle(screen, EMBER, pos + (dx, dy), radius, 2)
        game.sparks.draw(screen, dt)
        for item in game.items:
            self.text(screen, item.name, item.position.y - 23, 18, ICE, item.position.x)
        if game.banner > 0 and game.lives:
            self.text(screen, f"S E C T O R    /    {game.wave:02}", 106, 30, EMBER)
        ship = game.player
        self.text(
            screen, f"{game.score:07}    /    BEST  {game.best:07}", 32, 26, WHITE, 163
        )
        self.text(screen, f"WAVE   {game.wave:02}", 32, 23, EMBER)
        self.text(
            screen, f"HULL   {game.lives}     BOMBS   {ship.bombs}", 32, 24, WHITE, 1140
        )
        self.text(screen, ship.weapon, 685, 24, EMBER, 88)
        effects = [f"{key}  {value:.0f}s" for key, value in ship.effects.items()]
        if ship.grace:
            effects.append(f"SAFE  {ship.grace:.1f}s")
        elif "SHIELD" not in ship.effects:
            effects.append("SHIELD  OFF")
        self.text(screen, "      ".join(effects), 685, 22, ICE)

    def menu(self, screen, state, audio, game, reduced):
        if state == "title":
            logo(screen)
            self.text(screen, f"v{VERSION}", 686, 18, EMBER)
            self.text(
                screen,
                "D E E P    S P A C E      /      S U R V I V A L",
                98,
                20,
                EMBER,
            )
            self.text(screen, "[ ENTER ]     LAUNCH", 574, 31)
            self.text(
                screen,
                "H    HIGH SCORES        C    CONTROLS        O    SETTINGS        ESC    QUIT",
                636,
                21,
                EMBER,
            )
            return
        screen.blit(self.veil, (0, 0))
        if state == "over":
            heading = "SIGNAL LOST"
            lines = [
                f"SCORE    {game.score:07}     /     BEST    {game.best:07}",
                f"SECTOR    {game.wave:02}",
                (
                    "SAVE FAILED  /  SESSION ONLY"
                    if self.save_error
                    else f"PILOT    {self.pilot}"
                )
                if self.pilot
                else "ENTER    SAVE YOUR SCORE",
                "H    HIGH SCORES       R    RESTART       ESC    TITLE",
            ]
        elif state == "pause":
            heading = "SUSPENDED"
            lines = ["P    RESUME", "C    CONTROLS       O    SETTINGS", "T    TITLE"]
        elif state == "controls":
            heading = "FLIGHT MANUAL"
            lines = [
                "A / D    TURN      W / S    THRUST & REVERSE      OR USE ARROWS",
                "SPACE    FIRE        B    DROP BOMB    /    0.85 SEC FUSE",
                "CLEAR ALL ROCKS TO ADVANCE AND REPLENISH ONE BOMB",
                "FLY THROUGH BLUE DIAMONDS FOR UPGRADES",
                "P    PAUSE        M    MUTE        F    FULLSCREEN",
                "ESC    BACK",
            ]
        else:
            heading = "SETTINGS"
            level = str(audio.volume) if audio.ready else "NO AUDIO DEVICE"
            lines = [
                f"-  /  +     VOLUME    {level}",
                "M    " + ("UNMUTE" if audio.muted else "MUTE"),
                "F    TOGGLE FULLSCREEN",
                "X    CAMERA SHAKE    " + ("OFF" if reduced else "ON"),
                "ESC    BACK",
            ]
        self.text(screen, heading, 184, 70)
        for i, line in enumerate(lines):
            self.text(
                screen, line, 285 + i * 52, 25, EMBER if i == len(lines) - 1 else WHITE
            )

    def leaderboard(self, screen, board, draft, pending):
        screen.blit(self.veil, (0, 0))
        if draft is not None:
            self.text(screen, "PILOT NAME", 190, 62)
            self.text(screen, draft + "_", 325, 50, ICE)
            self.text(
                screen,
                "12 CHARACTERS    /    ENTER TO SAVE    /    ESC TO CANCEL",
                430,
                22,
                EMBER,
            )
            if pending:
                self.text(screen, f"SCORE   {pending[0]:07}", 510)
            return
        self.text(screen, "HIGH SCORES", 81, 62)
        self.text(screen, "LOCAL    /    TOP TEN", 130, 21, EMBER)
        for x, title in zip((356, 520, 740, 912), ("RANK", "PILOT", "SECTOR", "SCORE")):
            self.text(screen, title, 183, 22, EMBER, x)
        for rank, (name, (score, wave)) in enumerate(board.leaders(), 1):
            color = ICE if name == board.name else WHITE
            for x, value in zip(
                (356, 520, 740, 912), (f"{rank:02}", name, f"{wave:02}", f"{score:07}")
            ):
                self.text(screen, value, 186 + rank * 36, 26, color, x)
        if not board.records:
            self.text(screen, "FINISH A FLIGHT TO SET THE FIRST RECORD", 335, 24)
        status = (
            f"ACTIVE PILOT    /    {board.name}"
            if board.name
            else "N    SET YOUR PILOT NAME"
        )
        if board.error:
            status = "STORAGE ERROR    /    SESSION ONLY"
        self.text(screen, status, 603, 25, ICE)
        self.text(screen, "N    CHANGE PILOT          ESC    BACK", 660, 22, EMBER)
