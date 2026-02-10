"""Card representation utilities for display and AI."""

SUIT_SYMBOLS = {"h": "♥", "d": "♦", "c": "♣", "s": "♠"}
RANK_DISPLAY = {"T": "10"}


def card_to_display(card: str) -> str:
    """Convert card code (e.g. 'As', 'Kh') to readable display (e.g. 'A♠', 'K♥')."""
    if not card or len(card) < 2:
        return ""
    rank, suit = card[0], card[1]
    rank_str = RANK_DISPLAY.get(rank, rank)
    suit_str = SUIT_SYMBOLS.get(suit, suit)
    return f"{rank_str}{suit_str}"


def parse_card(card: str) -> tuple[str, str]:
    """Parse card code into (rank, suit)."""
    if not card or len(card) < 2:
        return ("", "")
    return (card[0], card[1])
