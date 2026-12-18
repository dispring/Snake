import pygame
import pytest

from food import Food, FoodKind
from renderer import draw_food


@pytest.mark.parametrize(
    ("kind", "point", "color"),
    [
        (FoodKind.GROW, (26, 26), (255, 0, 0)),
        (FoodKind.SHRINK, (26, 26), (196, 132, 255)),
        (FoodKind.SPEED_UP, (20, 20), (255, 151, 78)),
        (FoodKind.SLOW_DOWN, (20, 20), (75, 195, 247)),
        (FoodKind.BONUS, (20, 20), (255, 224, 77)),
        (FoodKind.EXTRA_LIFE, (20, 20), (255, 105, 160)),
        (FoodKind.OBSTACLE_PASS, (20, 20), (85, 230, 190)),
    ],
)
def test_food_kind_has_a_visible_marker(kind, point, color):
    board = pygame.Surface((40, 40))

    draw_food(board, Food((0, 0), kind))

    assert board.get_at(point)[:3] == color
    assert board.get_at((8, 8))[:3] == (0, 0, 0)


def test_portals_have_matching_markers():
    from renderer import draw_portals

    board = pygame.Surface((80, 40))
    draw_portals(board, ((0, 0), (1, 0)))

    first = board.get_at((20, 8))[:3]
    assert first != (0, 0, 0)
    assert board.get_at((60, 8))[:3] == first
