"""Kuhn Poker GUI - play against CFR-trained bot."""

import random
import pygame
import sys

from game.kuhn import KuhnState, Action, CARDS, RANK_VAL
from core.cfr import KuhnCFR
from bots.kuhn_cfr_bot import KuhnCFRBot

# Constants
WIDTH, HEIGHT = 800, 600
FPS = 60
TABLE_GREEN = (34, 139, 34)
WHITE, GOLD, BLACK = (255, 255, 255), (255, 215, 0), (0, 0, 0)


def _kuhn_pot(history: str) -> int:
    """Pot size from history: 2 (antes) + bets."""
    return 2 + history.count("b") + history.count("c")


def _kuhn_player_contribution(history: str) -> int:
    """P1's total contribution (ante + bets) from history."""
    contrib = 1  # ante
    if history.startswith("b"):
        contrib += 1  # P1 bet first
    if history == "pbc":
        contrib += 1  # P1 called P2's bet
    return contrib


class KuhnPokerGUI:
    """Kuhn Poker GUI. Human is P1 (acts first), Bot is P2 (CFR)."""

    def __init__(self, cfr_iterations: int = 50000):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("Arial", 28, bold=True)
        self.title_font = pygame.font.SysFont("Arial", 36, bold=True)

        # Train CFR
        print("Training Kuhn CFR...")
        self.cfr = KuhnCFR()
        self.cfr.train(iterations=cfr_iterations)
        print("Done.")
        self.bot = KuhnCFRBot(cfr=self.cfr, player=1)
        self.reset_game()

    def reset_game(self):
        self.player_stack = 100
        self.bot_stack = 100
        self._deal_new_hand()

    def _deal_new_hand(self):
        c1, c2 = random.sample(CARDS, 2)
        self.state = KuhnState(cards=(c1, c2), history="")
        self.message = "Your turn. Pass or Bet?"
        self.pot = 2
        self.player_stack -= 1
        self.bot_stack -= 1

    def _pot_from_state(self) -> int:
        return _kuhn_pot(self.state.history)

    def _handle_player_action(self, action: Action):
        if self.state.is_terminal:
            return
        player = self.state.current_player()
        if player != 0:
            return
        if action not in self.state.legal_actions():
            return

        self.state = self.state.act(action)
        if action == Action.BET:
            self.player_stack -= 1
            self.message = "You bet. Bot thinking..."
        elif action == Action.CALL:
            self.player_stack -= 1
        elif action == Action.PASS:
            self.message = "You pass. Bot thinking..."
        elif action == Action.FOLD:
            self.message = "You fold. Bot wins."

        self._maybe_bot_act()

    def _maybe_bot_act(self):
        """If bot's turn, get action and update state."""
        if self.state.is_terminal:
            self._resolve_hand()
            return
        player = self.state.current_player()
        if player != 1:
            return
        pygame.time.delay(400)
        action = self.bot.act(self.state)
        self.state = self.state.act(action)
        if action == Action.BET:
            self.bot_stack -= 1
            self.message = "Bot bets. Your turn: Fold or Call?"
        elif action == Action.CALL:
            self.bot_stack -= 1
            self.message = "Bot calls. Showdown!"
        elif action == Action.PASS:
            self.message = "Bot passes. Showdown!"
        elif action == Action.FOLD:
            self.message = "Bot folds. You win!"
        if self.state.is_terminal:
            self._resolve_hand()

    def _resolve_hand(self):
        """Transfer pot based on payoff. Show net profit/loss, not full pot."""
        payoff = self.state.payoff
        pot = self._pot_from_state()
        player_contrib = _kuhn_player_contribution(self.state.history)
        if payoff > 0:
            self.player_stack += pot
            self.message = f"You win! +${pot}"
        elif payoff < 0:
            self.bot_stack += pot
            self.message = f"Bot wins. -${player_contrib}"
        else:
            half = pot // 2
            self.player_stack += half
            self.bot_stack += pot - half
            net_profit = half - player_contrib
            self.message = f"Split pot. {'+' if net_profit >= 0 else ''}${net_profit}"

    def draw_button(self, text, x, y, w, h, color, action):
        mouse = pygame.mouse.get_pos()
        click = pygame.mouse.get_pressed()
        if x < mouse[0] < x + w and y < mouse[1] < y + h:
            pygame.draw.rect(self.screen, (200, 200, 200), (x, y, w, h))
            if click[0] == 1:
                pygame.time.delay(150)
                action()
        else:
            pygame.draw.rect(self.screen, color, (x, y, w, h))
        self.screen.blit(self.font.render(text, True, BLACK), (x + 15, y + 12))

    def _draw_card(self, rank: str, x: int, y: int, face_up: bool = True):
        """Draw a Kuhn card (K, Q, J) as a simple rect with text."""
        color = (255, 255, 255) if face_up else (50, 50, 150)
        pygame.draw.rect(self.screen, color, (x, y, 80, 120))
        pygame.draw.rect(self.screen, BLACK, (x, y, 80, 120), 2)
        if face_up:
            text = self.font.render(rank, True, BLACK)
            self.screen.blit(text, (x + 25, y + 45))
        else:
            text = self.font.render("?", True, WHITE)
            self.screen.blit(text, (x + 30, y + 45))

    def run(self):
        while True:
            self.screen.fill(TABLE_GREEN)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

            # Title
            self.screen.blit(self.title_font.render("Kuhn Poker (K>Q>J)", True, GOLD), (280, 30))

            # Stats
            pot = self._pot_from_state()
            self.screen.blit(self.font.render(f"Pot: ${pot}", True, GOLD), (50, 100))
            self.screen.blit(self.font.render(f"You: ${self.player_stack}", True, WHITE), (50, 520))
            self.screen.blit(self.font.render(f"Bot: ${self.bot_stack}", True, WHITE), (650, 100))

            # Bot card (top center)
            bot_face_up = self.state.is_terminal
            self._draw_card(self.state.cards[1], 360, 140, face_up=bot_face_up)
            self.screen.blit(self.font.render("Bot", True, WHITE), (380, 265))

            # Player card (bottom center)
            self._draw_card(self.state.cards[0], 360, 380, face_up=True)
            self.screen.blit(self.font.render("You", True, WHITE), (380, 505))

            # Message
            self.screen.blit(self.font.render(self.message, True, WHITE), (200, 300))

            # Buttons
            if self.state.is_terminal:
                self.draw_button("NEW HAND", 320, 450, 160, 50, GOLD, self._deal_new_hand)
            else:
                player = self.state.current_player()
                if player == 0:
                    actions = self.state.legal_actions()
                    if Action.PASS in actions and Action.BET in actions:
                        self.draw_button("PASS", 220, 450, 120, 50, WHITE, lambda: self._handle_player_action(Action.PASS))
                        self.draw_button("BET", 460, 450, 120, 50, WHITE, lambda: self._handle_player_action(Action.BET))
                    else:
                        self.draw_button("FOLD", 220, 450, 120, 50, WHITE, lambda: self._handle_player_action(Action.FOLD))
                        self.draw_button("CALL", 460, 450, 120, 50, WHITE, lambda: self._handle_player_action(Action.CALL))

            pygame.display.flip()
            self.clock.tick(FPS)
