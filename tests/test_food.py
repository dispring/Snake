from food import FoodKind, place_food


def test_food_uses_free_cell():
    food = place_food(2, 2, ((0, 0), (0, 1), (1, 0)))

    assert food.position == (1, 1)
    assert isinstance(food.kind, FoodKind)


def test_full_board_has_no_food():
    assert place_food(1, 1, ((0, 0),)) is None
