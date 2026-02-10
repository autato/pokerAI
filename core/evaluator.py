"""Poker hand evaluator. Compares best 5-card hands from 7 cards."""

import itertools
from collections import Counter

# Rank values: 2=2 ... A=14
RANK_VALUES = {r: i + 2 for i, r in enumerate("23456789TJQKA")}

# Hand type base scores (higher = better)
BASE_HIGH_CARD = 0
BASE_PAIR = 1_000_000
BASE_TWO_PAIR = 2_000_000
BASE_THREE_KIND = 3_000_000
BASE_STRAIGHT = 4_000_000
BASE_FLUSH = 5_000_000
BASE_FULL_HOUSE = 6_000_000
BASE_FOUR_KIND = 7_000_000
BASE_STRAIGHT_FLUSH = 8_000_000


def rank_value(card: str) -> int:
    """Get numeric value of card rank (2-14)."""
    return RANK_VALUES.get(card[0], 0)


def suit_value(card: str) -> str:
    """Get suit of card."""
    return card[1] if len(card) >= 2 else ""


def _ranks_sorted(hand: list[str], reverse: bool = True) -> list[int]:
    """Return sorted rank values (high to low by default)."""
    return sorted((rank_value(c) for c in hand), reverse=reverse)


def _is_flush(hand: list[str]) -> bool:
    """Check if all 5 cards share same suit."""
    suits = [suit_value(c) for c in hand]
    return len(set(suits)) == 1


def _is_straight(ranks: list[int]) -> bool:
    """Check if 5 ranks form a straight. ranks must be sorted high to low, no dupes."""
    if len(set(ranks)) != 5:
        return False
    lo, hi = min(ranks), max(ranks)
    if hi - lo == 4:
        return True  # Normal straight (e.g. 6-7-8-9-10)
    if lo == 2 and hi == 14:
        return set(ranks) == {2, 3, 4, 5, 14}  # Wheel (A-2-3-4-5) only
    return False


def _straight_high_card(ranks: list[int]) -> int:
    """High card of straight. Wheel (A-5) returns 5."""
    if 14 in ranks and 2 in ranks:
        return 5
    return max(ranks)


def _eval_five(hand: list[str]) -> tuple[int, str]:
    """
    Evaluate a 5-card hand. Returns (score, hand_name).
    Score = base + tie-breaker (encoded ranks).
    """
    ranks = _ranks_sorted(hand)
    rank_counts = Counter(ranks)
    most_common = rank_counts.most_common()

    is_flush = _is_flush(hand)
    is_straight_bool = _is_straight(ranks)
    straight_high = _straight_high_card(ranks) if _is_straight(ranks) else 0

    # Tie-breaker: encode ranks so higher values win
    # Format: primary ranks then kickers, each as 2-digit (2-14)
    def tie_breaker(*values: int) -> int:
        return sum(v * (16 ** (4 - i)) for i, v in enumerate(values[:5]))

    # Straight Flush
    if is_flush and is_straight_bool:
        return BASE_STRAIGHT_FLUSH + tie_breaker(straight_high), "Straight Flush"

    # Four of a Kind
    if most_common[0][1] == 4:
        quad = most_common[0][0]
        kicker = most_common[1][0]
        return BASE_FOUR_KIND + tie_breaker(quad, kicker), "Four of a Kind"

    # Full House
    if most_common[0][1] == 3 and most_common[1][1] == 2:
        trip = most_common[0][0]
        pair = most_common[1][0]
        return BASE_FULL_HOUSE + tie_breaker(trip, pair), "Full House"

    # Flush
    if is_flush:
        return BASE_FLUSH + tie_breaker(*ranks), "Flush"

    # Straight
    if is_straight_bool:
        return BASE_STRAIGHT + tie_breaker(straight_high), "Straight"

    # Three of a Kind
    if most_common[0][1] == 3:
        trip = most_common[0][0]
        kickers = sorted([r for r in ranks if r != trip], reverse=True)[:2]
        return BASE_THREE_KIND + tie_breaker(trip, *kickers), "Three of a Kind"

    # Two Pair
    if most_common[0][1] == 2 and most_common[1][1] == 2:
        high_pair = max(most_common[0][0], most_common[1][0])
        low_pair = min(most_common[0][0], most_common[1][0])
        kicker = [r for r in ranks if r not in (high_pair, low_pair)][0]
        return BASE_TWO_PAIR + tie_breaker(high_pair, low_pair, kicker), "Two Pair"

    # Pair
    if most_common[0][1] == 2:
        pair = most_common[0][0]
        kickers = sorted([r for r in ranks if r != pair], reverse=True)[:3]
        return BASE_PAIR + tie_breaker(pair, *kickers), "Pair"

    # High Card
    return BASE_HIGH_CARD + tie_breaker(*ranks), "High Card"


def evaluate_hand(hole_cards: list[str], community: list[str]) -> tuple[int, str]:
    """
    Evaluate best 5-card hand from 2 hole + 5 community cards.
    Returns (score, hand_name).
    """
    all_cards = hole_cards + community
    best_score = -1
    best_name = ""

    for five in itertools.combinations(all_cards, 5):
        score, name = _eval_five(list(five))
        if score > best_score:
            best_score = score
            best_name = name

    return best_score, best_name


def compare_hands(
    player_hole: list[str],
    bot_hole: list[str],
    community: list[str],
) -> int:
    """
    Compare player vs bot hands. Returns:
      1 if player wins
     -1 if bot wins
      0 if tie
    """
    p_score, _ = evaluate_hand(player_hole, community)
    b_score, _ = evaluate_hand(bot_hole, community)
    if p_score > b_score:
        return 1
    if b_score > p_score:
        return -1
    return 0
