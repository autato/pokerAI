"""Standard 52-card poker deck."""

import random


class PokerDeck:
    RANKS = "23456789TJQKA"
    SUITS = "hdcs"

    def __init__(self):
        self.cards = [r + s for r in self.RANKS for s in self.SUITS]
        self.reset()

    def reset(self):
        self.current_deck = self.cards.copy()
        random.shuffle(self.current_deck)

    def draw(self, n=1):
        if n > len(self.current_deck):
            self.reset()
        return [self.current_deck.pop() for _ in range(n)]
