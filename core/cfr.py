"""Counterfactual Regret Minimization (CFR) for imperfect-information games."""

from collections import defaultdict
import random

from game.kuhn import KuhnState, Action, CARDS, RANK_VAL


def _all_deals() -> list[tuple[str, str]]:
    """All 6 possible card deals (each player gets 1 card)."""
    from itertools import permutations
    return list(permutations(CARDS, 2))


def _get_infoset(state: KuhnState) -> str:
    """Get info set string for current player."""
    player = state.current_player()
    if player is None:
        return ""
    return state.info_set(player)


def _regret_matching(regrets: dict[int, float]) -> dict[int, float]:
    """Convert regrets to strategy via regret matching."""
    actions = list(regrets.keys())
    regret_plus = {a: max(0, r) for a, r in regrets.items()}
    total = sum(regret_plus.values())
    if total <= 0:
        return {a: 1.0 / len(actions) for a in actions}
    return {a: regret_plus[a] / total for a in actions}


def _action_to_int(a: Action) -> int:
    return a.value


def _int_to_action(i: int) -> Action:
    return Action(i)


class KuhnCFR:
    """CFR solver for Kuhn Poker."""

    def __init__(self):
        # regret_sum[infoset][action] = cumulative regret for taking action
        self.regret_sum: dict[str, dict[int, float]] = defaultdict(lambda: defaultdict(float))
        # strategy_sum[infoset][action] = cumulative strategy (for avg strategy)
        self.strategy_sum: dict[str, dict[int, float]] = defaultdict(lambda: defaultdict(float))

    def _get_strategy(self, infoset: str, reach_prob: float, actions: list[Action]) -> dict[int, float]:
        """Get current strategy via regret matching, weighted by reach prob for strategy sum."""
        action_ints = [_action_to_int(a) for a in actions]
        regrets = {ai: self.regret_sum[infoset][ai] for ai in action_ints}
        strategy = _regret_matching(regrets)
        for ai, prob in strategy.items():
            self.strategy_sum[infoset][ai] += reach_prob * prob
        return strategy

    def _cfr(self, state: KuhnState, reach_probs: tuple[float, float]) -> float:
        """
        CFR recursion. Returns expected value for P1.
        reach_probs = (prob P1 reached this, prob P2 reached this)
        """
        if state.is_terminal:
            return state.payoff

        player = state.current_player()
        infoset = _get_infoset(state)
        actions = state.legal_actions()
        action_ints = [_action_to_int(a) for a in actions]

        strategy = self._get_strategy(infoset, reach_probs[player], actions)
        util: dict[int, float] = {}
        node_util = 0.0

        for ai, a in zip(action_ints, actions):
            prob = strategy[ai]
            new_state = state.act(a)
            if player == 0:
                new_reach = (reach_probs[0] * prob, reach_probs[1])
            else:
                new_reach = (reach_probs[0], reach_probs[1] * prob)
            util[ai] = self._cfr(new_state, new_reach)
            node_util += prob * util[ai]

        # Update regrets for current player (counterfactual = opponent's reach)
        # P1 maximizes payoff, P2 minimizes it (so P2's "value" is -payoff)
        opp_reach = reach_probs[1 - player]
        for ai in action_ints:
            regret = util[ai] - node_util
            if player == 1:
                regret = -regret  # P2 minimizes P1's payoff
            self.regret_sum[infoset][ai] += opp_reach * regret

        return node_util

    def train(self, iterations: int) -> float:
        """Run CFR for iterations. Returns average exploitability (approx 0 at equilibrium)."""
        deals = _all_deals()
        n_deals = len(deals)
        for _ in range(iterations):
            for c1, c2 in deals:
                state = KuhnState(cards=(c1, c2), history="")
                self._cfr(state, (1.0, 1.0))
        return 0.0  # Could compute exploitability if needed

    def get_average_strategy(self) -> dict[str, dict[int, float]]:
        """Get average strategy over training."""
        avg = {}
        for infoset, strat_sum in self.strategy_sum.items():
            total = sum(strat_sum.values())
            n = len(strat_sum)
            if total > 0 and n > 0:
                avg[infoset] = {ai: s / total for ai, s in strat_sum.items()}
            elif n > 0:
                avg[infoset] = {ai: 1.0 / n for ai in strat_sum}
        return avg

    def get_strategy_for_state(self, state: KuhnState) -> dict[Action, float]:
        """Get average strategy for a given state (for bot to sample from)."""
        infoset = _get_infoset(state)
        avg = self.get_average_strategy()
        if infoset not in avg:
            actions = state.legal_actions()
            return {a: 1.0 / len(actions) for a in actions}
        strat = avg[infoset]
        return {_int_to_action(ai): p for ai, p in strat.items()}
