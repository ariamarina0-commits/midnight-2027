import pygame

from enum import Enum, auto

from config import WINDOW_WIDTH, WINDOW_HEIGHT


class WebState(Enum):

    WELCOME = auto()
    PLAYING = auto()
    COMPLETE = auto()


class WebUI:

    GOLD = (234, 196, 119)
    SILVER = (224, 230, 242)
    LAVENDER = (187, 160, 223)
    MUTED = (140, 150, 175)
    DARK = (5, 5, 15)

    def __init__(self, screen: pygame.Surface):

        self.screen = screen
        self.state = WebState.WELCOME

        self.title_font = pygame.font.Font(None, 88)
        self.subtitle_font = pygame.font.Font(None, 30)
        self.button_font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 24)

        self.overlay = pygame.Surface(
            (WINDOW_WIDTH, WINDOW_HEIGHT),
            pygame.SRCALPHA,
        )

        self.overlay.fill((5, 5, 15, 155))

        self.button_rect = pygame.Rect(
            0, 0, 300, 64
        )

        self.button_rect.center = (
            WINDOW_WIDTH // 2,
            int(WINDOW_HEIGHT * 0.53),
        )

    def start(self):

        self.state = WebState.PLAYING

    def complete(self):

        self.state = WebState.COMPLETE

    def handle_event(self, event) -> bool:

        if self.state == WebState.PLAYING:
            return False

        if event.type == pygame.MOUSEBUTTONDOWN:

            if event.button == 1:

                if self.button_rect.collidepoint(event.pos):
                    return True

        elif event.type == pygame.FINGERDOWN:

            position = (
                int(event.x * WINDOW_WIDTH),
                int(event.y * WINDOW_HEIGHT),
            )

            if self.button_rect.collidepoint(position):
                return True

        elif event.type == pygame.KEYDOWN:

            if event.key in (
                pygame.K_RETURN,
                pygame.K_SPACE,
            ):
                return True

        return False

    def draw_centered_text(
        self,
        text,
        font,
        color,
        y,
    ):

        surface = font.render(
            text,
            True,
            color,
        )

        rect = surface.get_rect(
            center=(WINDOW_WIDTH // 2, int(y))
        )

        self.screen.blit(surface, rect)

    def draw_button(self, label):

        hovered = self.button_rect.collidepoint(
            pygame.mouse.get_pos()
        )

        background = (
            (45, 39, 38)
            if hovered
            else (15, 15, 28)
        )

        pygame.draw.rect(
            self.screen,
            background,
            self.button_rect,
            border_radius=8,
        )

        pygame.draw.rect(
            self.screen,
            self.GOLD,
            self.button_rect,
            width=2,
            border_radius=8,
        )

        self.draw_centered_text(
            label,
            self.button_font,
            self.GOLD,
            self.button_rect.centery,
        )

    def render(self):

        if self.state == WebState.PLAYING:
            return

        self.screen.blit(self.overlay, (0, 0))

        if self.state == WebState.WELCOME:

            self.draw_centered_text(
                "A GOTHAM CITY EXPERIENCE",
                self.subtitle_font,
                self.LAVENDER,
                WINDOW_HEIGHT * 0.22,
            )

            self.draw_centered_text(
                "MIDNIGHT 2027",
                self.title_font,
                self.GOLD,
                WINDOW_HEIGHT * 0.34,
            )

            self.draw_centered_text(
                "An ASCII fireworks show",
                self.subtitle_font,
                self.SILVER,
                WINDOW_HEIGHT * 0.42,
            )

            self.draw_button("START SHOW")

            self.draw_centered_text(
                "Best experienced in landscape mode",
                self.small_font,
                self.MUTED,
                WINDOW_HEIGHT * 0.65,
            )

            self.draw_centered_text(
                "Built from love and excitement with Python",
                self.small_font,
                self.MUTED,
                WINDOW_HEIGHT * 0.90,
            )

        elif self.state == WebState.COMPLETE:

            self.draw_centered_text(
                "WELCOME TO",
                self.subtitle_font,
                self.LAVENDER,
                WINDOW_HEIGHT * 0.22,
            )

            self.draw_centered_text(
                "2027",
                self.title_font,
                self.GOLD,
                WINDOW_HEIGHT * 0.34,
            )

            self.draw_centered_text(
                "Happy New Year!",
                self.subtitle_font,
                self.SILVER,
                WINDOW_HEIGHT * 0.42,
            )

            self.draw_button("REPLAY SHOW")

            self.draw_centered_text(
                "Thank you for watching",
                self.small_font,
                self.MUTED,
                WINDOW_HEIGHT * 0.65,
            )

            self.draw_centered_text(
                "MIDNIGHT 2027 | ASCII Fireworks Engine",
                self.small_font,
                self.MUTED,
                WINDOW_HEIGHT * 0.90,
            )
