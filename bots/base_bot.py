"""Abstract base class for poker bots."""

from abc import ABC, abstractmethod


class BaseBot(ABC):
    """Base class for all poker AI agents. Subclass to implement custom strategies."""

    def __init__(self, name: str = "Bot"):
        self.name = name

    @abstractmethod
    def act(self, game_state: dict) -> dict:
        """
        Decide an action given the current game state.

        Args:
            game_state: Dict with keys like:
                - hand: list of card codes
                - community_cards: list of card codes
                - pot: int
                - stack: int (bot's stack)
                - opponent_bet: int (amount to call)
                - can_check: bool

        Returns:
            Dict with 'action' ('CALL'|'CHECK'|'BET'|'FOLD'|'RAISE') and optionally 'amount' (int)
        """
        pass
