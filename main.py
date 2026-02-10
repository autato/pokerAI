"""Poker game entry point. Run with: python main.py"""

import sys
import pygame
from gui.poker_gui import PokerGUI
from gui.kuhn_gui import KuhnPokerGUI
from gui.menu import GameMenu
from bots import CallBot

if __name__ == "__main__":
    menu = GameMenu()
    try:
        while True:
            choice = menu.run()
            if choice == "holdem":
                game = PokerGUI(bot=CallBot())
                game.run()
            elif choice == "kuhn":
                game = KuhnPokerGUI(cfr_iterations=100000)
                game.run()
    except KeyboardInterrupt:
        pygame.quit()
        sys.exit(0)
