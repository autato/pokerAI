"""Simple bot that always calls to match the player's bet."""

from .base_bot import BaseBot


class CallBot(BaseBot):
    """Bot that always calls (or checks if possible). No aggression."""

    def __init__(self, name: str = "CallBot"):
        super().__init__(name=name)

    def act(self, game_state: dict) -> dict:
        if game_state.get("can_check", False) and game_state.get("opponent_bet", 0) == 0:
            return {"action": "CHECK"}
        return {"action": "CALL"}
