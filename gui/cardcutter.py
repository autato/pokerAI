"""Load and slice card sprite sheets into per-card surfaces."""

import pygame


def get_card_dict(asset_paths, card_width=88, card_height=124):
    cards = {}
    ranks = ["A", "2", "3", "4", "5", "6", "7", "8", "9", "T", "J", "Q", "K"]

    for suit_key, path in asset_paths.items():
        try:
            sheet = pygame.image.load(path).convert_alpha()
            for i, rank in enumerate(ranks):
                col = i % 5
                row = i // 5
                rect = pygame.Rect(col * card_width, row * card_height, card_width, card_height)
                card_surf = sheet.subsurface(rect)
                cards[f"{rank}{suit_key}"] = pygame.transform.scale(card_surf, (100, 145))
        except Exception as e:
            print(f"Error cutting {suit_key}: {e}")

    back_surf = pygame.Surface((100, 145))
    back_surf.fill((50, 50, 150))
    pygame.draw.rect(back_surf, (255, 255, 255), (0, 0, 100, 145), 3)
    cards["back"] = back_surf

    return cards
