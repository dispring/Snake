from food import place_apple


def test_apple_uses_free_cell():
    assert place_apple(2, 2, ((0, 0), (0, 1), (1, 0))) == (1, 1)


def test_full_board_has_no_apple():
    assert place_apple(1, 1, ((0, 0),)) is None
