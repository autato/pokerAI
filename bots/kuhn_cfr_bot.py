"""Kuhn Poker bot that uses CFR-learned strategy."""

import random
from game.kuhn import KuhnState, Action
from core.cfr import KuhnCFR


class KuhnCFRBot:
    """Bot that plays Kuhn Poker using a trained CFR strategy."""

    def __init__(self, cfr: KuhnCFR | None = None, player: int = 1):
        """
        player: 0 = P1, 1 = P2 (bot plays as this player)
        """
        self.cfr = cfr or KuhnCFR()
        self.player = player

    def act(self, state: KuhnState) -> Action:
        """Sample action from average strategy."""
        strategy = self.cfr.get_strategy_for_state(state)
        actions = list(strategy.keys())
        probs = [strategy[a] for a in actions]
        return random.choices(actions, weights=probs, k=1)[0]
