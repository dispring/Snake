import pytest

from direction import Direction
from food import Food, FoodKind
from snake import Snake


@pytest.mark.parametrize(
    ("direction", "head"),
    [
        (Direction.UP, (2, 1)),
        (Direction.DOWN, (2, 3)),
        (Direction.RIGHT, (3, 2)),
        (Direction.LEFT, (3, 2)),
    ],
)
def test_moves_one_cell_and_ignores_reverse_direction(direction, head):
    snake = Snake(((2, 2), (1, 2), (0, 2)), Direction.RIGHT)

    moved = snake.step(direction, 5, 5)

    assert moved.body == (head, (2, 2), (1, 2))
    assert snake.body == ((2, 2), (1, 2), (0, 2))


def test_grows_by_one_when_eating_an_apple():
    snake = Snake(((2, 2), (1, 2), (0, 2)), Direction.RIGHT)

    moved = snake.step(Direction.RIGHT, 5, 5, Food((3, 2), FoodKind.GROW))

    assert moved.body == ((3, 2), (2, 2), (1, 2), (0, 2))


def test_collides_at_board_edge():
    snake = Snake(((4, 2), (3, 2), (2, 2)), Direction.RIGHT)

    assert snake.step(Direction.RIGHT, 5, 5) is None


def test_collides_with_body():
    snake = Snake(((2, 2), (2, 3), (3, 3), (3, 2), (3, 1)), Direction.UP)

    assert snake.step(Direction.RIGHT, 5, 5) is None


def test_can_move_into_cell_vacated_by_tail():
    snake = Snake(((2, 2), (2, 3), (3, 3), (3, 2)), Direction.UP)

    moved = snake.step(Direction.RIGHT, 5, 5)

    assert moved.body == ((3, 2), (2, 2), (2, 3), (3, 3))
