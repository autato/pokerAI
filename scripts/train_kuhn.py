"""Train CFR on Kuhn Poker and optionally play a few hands."""

import random
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from game.kuhn import KuhnState, Action, CARDS, RANK_VAL
from core.cfr import KuhnCFR
from bots.kuhn_cfr_bot import KuhnCFRBot


def play_one_hand(cfr: KuhnCFR, human_is_p1: bool = True) -> float:
    """Play one hand: human vs CFR bot. Returns human's profit."""
    c1, c2 = random.sample(CARDS, 2)
    state = KuhnState(cards=(c1, c2), history="")
    bot = KuhnCFRBot(cfr=cfr, player=1 if human_is_p1 else 0)

    while not state.is_terminal:
        player = state.current_player()
        actions = state.legal_actions()

        if (player == 0 and human_is_p1) or (player == 1 and not human_is_p1):
            # Human
            print(f"\nYour card: {state.cards[0] if human_is_p1 else state.cards[1]}")
            print(f"History: {state.history or '(start)'}")
            for i, a in enumerate(actions):
                print(f"  {i}: {a.name}")
            choice = int(input("Action (0/1): "))
            action = actions[choice]
        else:
            # Bot
            action = bot.act(state)
            print(f"\nBot ({state.cards[1] if human_is_p1 else state.cards[0]}): {action.name}")

        state = state.act(action)

    payoff = state.payoff if human_is_p1 else -state.payoff
    print(f"\nResult: {'You' if payoff > 0 else 'Bot'} wins. Your profit: {payoff:+.0f}")
    return payoff


def play_random_hands(cfr: KuhnCFR, n: int = 1000) -> float:
    """Play n hands: random (P1) vs CFR bot (P2). Returns random player's avg profit."""
    bot = KuhnCFRBot(cfr=cfr, player=1)
    total = 0.0
    for _ in range(n):
        c1, c2 = random.sample(CARDS, 2)
        state = KuhnState(cards=(c1, c2), history="")
        while not state.is_terminal:
            player = state.current_player()
            if player == 0:
                action = random.choice(state.legal_actions())
            else:
                action = bot.act(state)
            state = state.act(action)
        total += state.payoff  # P1's profit (random plays P1)
    return total / n


def main():
    iterations = int(os.environ.get("KUHN_CFR_ITERS", "100000"))
    print(f"Training CFR on Kuhn Poker ({iterations} iterations)...")
    cfr = KuhnCFR()
    cfr.train(iterations=iterations)
    print("Done.\n")

    print("Average strategy:")
    for infoset, strat in sorted(cfr.get_average_strategy().items()):
        print(f"  {infoset}: {strat}")

    print("\n--- Random vs CFR (1000 hands) ---")
    avg = play_random_hands(cfr, 1000)
    print(f"Random player avg profit vs CFR: {avg:.4f} (should be ~0 at equilibrium)")

    print("\n--- Play vs CFR (interactive) ---")
    if sys.stdin.isatty():
        while True:
            play_one_hand(cfr)
            if input("Play again? (y/n): ").lower() != "y":
                break
    else:
        print("(Skipping interactive mode - run with terminal for human play)")


if __name__ == "__main__":
    main()
