import pytest

from direction import Direction
from food import Food, FoodKind
from game import Game
from snake import Snake


@pytest.mark.parametrize(
    ("kind", "length", "step_ms", "score"),
    [
        (FoodKind.GROW, 4, 180, 1),
        (FoodKind.SHRINK, 2, 180, 0),
        (FoodKind.SPEED_UP, 3, 155, 0),
        (FoodKind.SLOW_DOWN, 3, 205, 0),
        (FoodKind.BONUS, 3, 180, 5),
    ],
)
def test_eating_food_applies_its_effect_and_replaces_it(kind, length, step_ms, score):
    snake = Snake(((2, 2), (1, 2), (0, 2)), Direction.RIGHT)
    food = Food((3, 2), kind)
    game = Game(5, 5, snake, food)

    game.step()

    assert game.snake.body[0] == food.position
    assert len(game.snake.body) == length
    assert game.step_ms == step_ms
    assert game.score == score
    assert game.food.position not in game.snake.body


def test_shrink_food_keeps_the_head():
    snake = Snake(((2, 2),), Direction.RIGHT)
    game = Game(5, 5, snake, Food((3, 2), FoodKind.SHRINK))

    game.step()

    assert game.snake.body == ((3, 2),)


@pytest.mark.parametrize(
    ("kind", "initial_step_ms", "expected_step_ms"),
    [(FoodKind.SPEED_UP, 85, 80), (FoodKind.SLOW_DOWN, 295, 300)],
)
def test_speed_effect_stays_within_playable_limits(kind, initial_step_ms, expected_step_ms):
    snake = Snake(((2, 2), (1, 2), (0, 2)), Direction.RIGHT)
    game = Game(5, 5, snake, Food((3, 2), kind), step_ms=initial_step_ms)

    game.step()

    assert game.step_ms == expected_step_ms


def test_score_accumulates_and_food_stays_until_eaten():
    snake = Snake(((2, 2), (1, 2), (0, 2)), Direction.RIGHT)
    food = Food((4, 2), FoodKind.BONUS)
    game = Game(5, 5, snake, food, score=1)

    game.step()
    assert game.score == 1
    assert game.food == food

    game.step()
    assert game.score == 6


def test_filling_the_board_finishes_the_game():
    snake = Snake(((0, 0),), Direction.RIGHT)
    game = Game(2, 1, snake, Food((1, 0), FoodKind.GROW))

    game.step()
    game.step(Direction.LEFT)

    assert game.finished
    assert game.food is None
    assert game.snake.body == ((1, 0), (0, 0))
