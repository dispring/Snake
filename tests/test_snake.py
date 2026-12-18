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


@pytest.mark.parametrize("start, exit_cell", [((1, 2), (3, 4)), ((2, 4), (2, 2))])
def test_portal_teleports_in_either_direction_and_preserves_heading(start, exit_cell):
    x, y = start
    snake = Snake((start, (x - 1, y)), Direction.RIGHT)
    portals = ((2, 2), (3, 4))

    moved = snake.step(Direction.RIGHT, 5, 5, portals=portals)

    assert moved.body == (exit_cell, start)
    assert moved.direction is Direction.RIGHT
    assert moved.step(Direction.RIGHT, 5, 5, portals=portals).body[0] == (exit_cell[0] + 1, exit_cell[1])


@pytest.mark.parametrize("body", [((2, 2), (3, 2), (3, 1)), ((2, 2), (0, 4), (1, 4))])
def test_portals_do_not_teleport_through_the_snakes_body(body):
    snake = Snake(body, Direction.RIGHT)

    assert snake.step(Direction.RIGHT, 5, 5, portals=((3, 2), (0, 4))) is None
