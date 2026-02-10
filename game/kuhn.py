"""Kuhn Poker: 3-card poker game (K, Q, J). Used for CFR training."""

import itertools
from dataclasses import dataclass
from enum import Enum

# Card values: K=3, Q=2, J=1
CARDS = ["K", "Q", "J"]
RANK_VAL = {"K": 3, "Q": 2, "J": 1}


class Action(Enum):
    """Actions in Kuhn Poker."""
    PASS = 0
    BET = 1
    FOLD = 2
    CALL = 3


@dataclass
class KuhnState:
    """Game state: cards, history, whose turn."""
    cards: tuple[str, str]  # (P1 card, P2 card)
    history: str  # "": start, "p": P1 pass, "b": P1 bet, "pb": P1 pass P2 bet, etc.
    is_terminal: bool = False
    payoff: float = 0.0  # P1's utility (only valid at terminal)

    def __post_init__(self):
        if self.is_terminal:
            return
        self._compute_terminal()

    def _compute_terminal(self):
        """Check if state is terminal and set payoff."""
        h = self.history
        c1, c2 = RANK_VAL[self.cards[0]], RANK_VAL[self.cards[1]]
        p1_wins = c1 > c2

        if h == "pp":  # Both pass, showdown
            self.is_terminal = True
            self.payoff = 1.0 if p1_wins else -1.0
        elif h == "pb":  # P1 pass, P2 bet - P1 must act
            pass
        elif h == "pbf":  # P1 pass, P2 bet, P1 fold
            self.is_terminal = True
            self.payoff = -1.0
        elif h == "pbc":  # P1 pass, P2 bet, P1 call - showdown
            self.is_terminal = True
            self.payoff = 2.0 if p1_wins else -2.0
        elif h == "b":  # P1 bet - P2 must act
            pass
        elif h == "bf":  # P1 bet, P2 fold
            self.is_terminal = True
            self.payoff = 1.0
        elif h == "bc":  # P1 bet, P2 call - showdown
            self.is_terminal = True
            self.payoff = 2.0 if p1_wins else -2.0

    def current_player(self) -> int | None:
        """0 = P1, 1 = P2, None = terminal."""
        if self.is_terminal:
            return None
        h = self.history
        if h == "":
            return 0
        if h == "p":
            return 1
        if h == "pb":
            return 0
        if h == "b":
            return 1
        return None

    def legal_actions(self) -> list[Action]:
        """Legal actions at this state."""
        if self.is_terminal:
            return []
        h = self.history
        if h == "":
            return [Action.PASS, Action.BET]
        if h == "p":
            return [Action.PASS, Action.BET]
        if h == "pb":
            return [Action.FOLD, Action.CALL]
        if h == "b":
            return [Action.FOLD, Action.CALL]
        return []

    def info_set(self, player: int) -> str:
        """Information set for player: encodes card + history."""
        card = self.cards[player]
        return f"{player + 1}:{card}:{self.history}"

    def act(self, action: Action) -> "KuhnState":
        """Apply action, return new state."""
        h = self.history
        a = "p" if action == Action.PASS else "b" if action == Action.BET else "f" if action == Action.FOLD else "c"
        new_history = h + a
        return KuhnState(cards=self.cards, history=new_history)


def all_kuhn_states() -> list[KuhnState]:
    """All possible Kuhn states (all 6 card deals)."""
    states = []
    for c1, c2 in itertools.permutations(CARDS, 2):
        for hist in ["", "p", "pb", "pbf", "pbc", "b", "bf", "bc", "pp"]:
            s = KuhnState(cards=(c1, c2), history=hist)
            states.append(s)
    return states


def get_info_sets() -> dict[str, list[tuple[str, list[Action]]]]:
    """Map info_set -> [(full_state_key, legal_actions), ...]."""
    from collections import defaultdict
    info = defaultdict(list)
    for c1, c2 in itertools.permutations(CARDS, 2):
        for hist in ["", "p", "pb", "b"]:
            s = KuhnState(cards=(c1, c2), history=hist)
            if s.is_terminal:
                continue
            player = s.current_player()
            if player is not None:
                inf = s.info_set(player)
                info[inf].append((f"{c1}{c2}:{hist}", s.legal_actions()))
    return dict(info)
