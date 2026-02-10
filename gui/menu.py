"""Main menu to choose between Hold'em and Kuhn Poker."""

import pygame
import sys

# Constants
WIDTH, HEIGHT = 600, 400
FPS = 60
TABLE_GREEN = (34, 139, 34)
WHITE, GOLD, BLACK = (255, 255, 255), (255, 215, 0), (0, 0, 0)


class GameMenu:
    """Menu to select game type."""

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("Arial", 28, bold=True)
        self.title_font = pygame.font.SysFont("Arial", 42, bold=True)

    def draw_button(self, text, x, y, w, h, color) -> bool:
        """Draw button. Returns True if clicked."""
        mouse = pygame.mouse.get_pos()
        click = pygame.mouse.get_pressed()
        hovered = x < mouse[0] < x + w and y < mouse[1] < y + h
        fill = (200, 200, 200) if hovered else color
        pygame.draw.rect(self.screen, fill, (x, y, w, h))
        pygame.draw.rect(self.screen, BLACK, (x, y, w, h), 2)
        self.screen.blit(self.font.render(text, True, BLACK), (x + 20, y + 15))
        return hovered and click[0] == 1

    def run(self) -> str | None:
        """Run menu. Returns 'holdem', 'kuhn', or None if quit."""
        while True:
            self.screen.fill(TABLE_GREEN)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit(0)

            self.screen.blit(
                self.title_font.render("Poker", True, GOLD),
                (220, 60),
            )
            self.screen.blit(
                self.font.render("Select game:", True, WHITE),
                (220, 140),
            )

            if self.draw_button("No Limit Hold'em", 150, 200, 300, 55, WHITE):
                pygame.time.delay(200)
                return "holdem"
            if self.draw_button("Kuhn Poker (vs CFR)", 150, 270, 300, 55, WHITE):
                pygame.time.delay(200)
                return "kuhn"

            pygame.display.flip()
            self.clock.tick(FPS)
