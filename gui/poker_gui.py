"""Poker GUI with scalable bot integration."""

import os
import pygame
import sys

from core import PokerDeck, card_to_display, evaluate_hand, compare_hands
from bots import CallBot
from gui.cardcutter import get_card_dict

# Constants
WIDTH, HEIGHT = 1100, 800
FPS = 60
TABLE_GREEN = (34, 139, 34)
WHITE, GOLD, BLACK = (255, 255, 255), (255, 215, 0), (0, 0, 0)

# Asset paths relative to project root
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSET_PATHS = {
    "c": os.path.join(PROJECT_ROOT, "assets", "Clubs-88x124.png"),
    "d": os.path.join(PROJECT_ROOT, "assets", "Diamonds-88x124.png"),
    "h": os.path.join(PROJECT_ROOT, "assets", "Hearts-88x124.png"),
    "s": os.path.join(PROJECT_ROOT, "assets", "Spades-88x124.png"),
}


class PokerGUI:
    def __init__(self, bot=None):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("Arial", 24, bold=True)
        self.small_font = pygame.font.SysFont("Arial", 18, bold=True)

        self.card_images = get_card_dict(ASSET_PATHS)
        self.deck = PokerDeck()
        self.bot = bot or CallBot()
        self.reset_game()

    def reset_game(self):
        self.deck.reset()
        self.player_hand = self.deck.draw(2)
        self.bot_hand = self.deck.draw(2)
        self.community_cards = []
        self.pot = 0
        self.player_stack, self.bot_stack = 1000, 1000
        self.player_bet, self.bot_bet = 0, 0
        self.street = "PREFLOP"
        self.turn = "PLAYER"
        self.street_finished = False
        self.message = "Your turn. Bet or Check?"
        self.showdown_result = None  # Set at showdown: ("PLAYER"|"BOT"|"TIE", player_hand_name, bot_hand_name)

    def _get_bot_game_state(self):
        """Build game state dict for bot.act()."""
        return {
            "hand": self.bot_hand,
            "community_cards": self.community_cards,
            "pot": self.pot,
            "stack": self.bot_stack,
            "opponent_bet": self.player_bet - self.bot_bet,
            "can_check": self.player_bet == 0,
        }

    def _execute_bot_action(self):
        """Get bot decision and apply it."""
        game_state = self._get_bot_game_state()
        decision = self.bot.act(game_state)
        action = decision.get("action", "CHECK").upper()

        pygame.time.delay(400)
        diff = self.player_bet - self.bot_bet

        if action == "CALL" and diff > 0:
            self.bot_stack -= diff
            self.bot_bet += diff
            self.pot += diff
        elif action == "CHECK" and diff == 0:
            pass
        # FOLD/RAISE could be extended here

        self.street_finished = True
        self.turn = "PLAYER"

    def handle_player_action(self, action, amount=0):
        if self.turn != "PLAYER" or self.street_finished:
            return

        if action == "BET":
            self.player_stack -= amount
            self.player_bet += amount
            self.pot += amount
            self.message = f"You bet ${amount}. {self.bot.name} matches."
            self._execute_bot_action()
        elif action == "CHECK":
            self.message = f"You check. {self.bot.name} checks."
            self._execute_bot_action()

    def advance_street(self):
        if not self.street_finished:
            return
        # Save player bet for showdown message before reset
        player_bet_snapshot = self.player_bet
        self.player_bet, self.bot_bet = 0, 0
        self.street_finished = False

        if self.street == "PREFLOP":
            self.community_cards = self.deck.draw(3)
            self.street = "FLOP"
        elif self.street == "FLOP":
            self.community_cards.extend(self.deck.draw(1))
            self.street = "TURN"
        elif self.street == "TURN":
            self.community_cards.extend(self.deck.draw(1))
            self.street = "RIVER"
        else:
            self._do_showdown(player_bet_snapshot)

    def _do_showdown(self, player_bet_snapshot: int = 0):
        """Evaluate hands, transfer pot to winner, set result."""
        self.street = "SHOWDOWN"
        p_score, p_name = evaluate_hand(self.player_hand, self.community_cards)
        b_score, b_name = evaluate_hand(self.bot_hand, self.community_cards)
        winner = compare_hands(self.player_hand, self.bot_hand, self.community_cards)

        if winner == 1:
            self.player_stack += self.pot
            self.message = (
                f"You win! Same {p_name} - your kicker wins. +${self.pot}"
                if p_name == b_name
                else f"You win! {p_name} beats {b_name}. +${self.pot}"
            )
        elif winner == -1:
            self.bot_stack += self.pot
            self.message = (
                f"Bot wins! Same {b_name} - kicker wins. -${player_bet_snapshot}"
                if p_name == b_name
                else f"Bot wins! {b_name} beats {p_name}. -${player_bet_snapshot}"
            )
        else:
            half = self.pot // 2
            self.player_stack += half
            self.bot_stack += self.pot - half
            net_profit = half - player_bet_snapshot
            self.message = f"Split pot! Both have {p_name}. {'+' if net_profit >= 0 else ''}${net_profit}"

        self.pot = 0
        self.showdown_result = ("PLAYER" if winner == 1 else "BOT" if winner == -1 else "TIE", p_name, b_name)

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
        self.screen.blit(self.font.render(text, True, BLACK), (x + 10, y + 10))

    def _draw_player_card_labels(self, x_start, y):
        """Draw rank and suit labels below player cards for verification."""
        labels = [card_to_display(c) for c in self.player_hand]
        for i, label in enumerate(labels):
            text = self.small_font.render(label, True, WHITE)
            tx = x_start + i * 110 + (100 - text.get_width()) // 2
            self.screen.blit(text, (tx, y))

    def run(self):
        while True:
            self.screen.fill(TABLE_GREEN)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

            # Stats (above opponent cards to avoid overlap)
            self.screen.blit(self.font.render(f"Pot: ${self.pot}", True, GOLD), (50, 20))
            self.screen.blit(self.font.render(f"Your Stack: ${self.player_stack}", True, WHITE), (50, 700))
            self.screen.blit(self.font.render(f"Bot Stack: ${self.bot_stack}", True, WHITE), (850, 20))

            # Bot cards (face down until showdown)
            for i, c in enumerate(self.bot_hand):
                img = self.card_images[c] if self.street == "SHOWDOWN" else self.card_images["back"]
                self.screen.blit(img, (450 + i * 110, 50))

            # Message below opponent cards so it's never covered
            self.screen.blit(self.font.render(self.message, True, WHITE), (350, 210))

            # Community cards
            for i, c in enumerate(self.community_cards):
                self.screen.blit(self.card_images[c], (300 + i * 110, 300))

            # Player cards + rank/suit labels
            player_card_x = 450
            player_card_y = 550
            for i, c in enumerate(self.player_hand):
                self.screen.blit(self.card_images[c], (player_card_x + i * 110, player_card_y))
            self._draw_player_card_labels(player_card_x, player_card_y + 150)

            # Buttons
            if self.street == "SHOWDOWN":
                self.draw_button("NEW GAME", 850, 600, 180, 50, GOLD, self.reset_game)
            elif not self.street_finished:
                self.draw_button("BET $10", 50, 600, 120, 50, WHITE, lambda: self.handle_player_action("BET", 10))
                self.draw_button("CHECK", 180, 600, 120, 50, WHITE, lambda: self.handle_player_action("CHECK"))
            else:
                self.draw_button("NEXT ROUND", 850, 600, 180, 50, GOLD, self.advance_street)

            pygame.display.flip()
            self.clock.tick(FPS)
