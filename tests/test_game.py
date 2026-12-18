import pytest

from direction import Direction
from food import Food, FoodKind
from game import Game, GameEvent
from levels import Level
from snake import Snake


@pytest.mark.parametrize(
    ("kind", "length", "step_ms", "score"),
    [
        (FoodKind.GROW, 4, 180, 1),
        (FoodKind.SHRINK, 2, 180, 1),
        (FoodKind.SPEED_UP, 3, 155, 1),
        (FoodKind.SLOW_DOWN, 3, 205, 1),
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


def test_collision_pauses_game_and_resume_restores_snake():
    spawn = Snake(((3, 2), (2, 2), (1, 2)), Direction.RIGHT)
    food = Food((0, 0), FoodKind.BONUS)
    game = Game(5, 5, spawn, food, score=7, step_ms=155)

    game.step()
    game.step()
    game.step()

    assert game.lives == 2
    assert not game.can_step
    assert game.snake.body[0] == (4, 2)

    game.resume()

    assert game.can_step
    assert game.snake == spawn
    assert game.food == food
    assert game.score == 7
    assert game.step_ms == 155


def test_third_collision_ends_game():
    spawn = Snake(((2, 1), (1, 1), (0, 1)), Direction.RIGHT)
    game = Game(3, 3, spawn, Food((0, 0), FoodKind.GROW))

    assert game.lives == 3
    for remaining_lives in (2, 1):
        game.step()
        assert game.lives == remaining_lives
        assert not game.finished
        game.resume()

    game.step()
    game.resume()
    game.step(Direction.UP)

    assert game.finished
    assert game.lives == 0
    assert game.snake == spawn


def test_respawn_relocates_food_if_it_blocks_the_starting_snake(monkeypatch):
    spawn = Snake(((2, 1), (1, 1), (0, 1)), Direction.RIGHT)
    food_locations = iter([Food((0, 1), FoodKind.BONUS), Food((0, 0), FoodKind.BONUS)])
    monkeypatch.setattr("game.place_food", lambda *_: next(food_locations))
    game = Game(5, 3, spawn, Food((4, 1), FoodKind.BONUS))

    game.step()
    game.step()
    game.step()
    game.resume()

    assert game.food.position not in game.snake.body


def test_extra_life_food_adds_a_life():
    snake = Snake(((1, 1),), Direction.RIGHT)
    game = Game(5, 5, snake, Food((2, 1), FoodKind.EXTRA_LIFE))

    assert game.step() is GameEvent.POWER_UP

    assert game.lives == 4
    assert game.score == 1
    assert game.snake.body == ((2, 1),)


def test_obstacle_food_protects_exactly_one_obstacle():
    level = Level(10, (1, 1), Direction.RIGHT, frozenset({(3, 1), (4, 1)}))
    game = Game(6, 4, level.spawn(1), Food((2, 1), FoodKind.OBSTACLE_PASS), levels=(level,))

    assert game.step() is GameEvent.POWER_UP
    assert game.step() is GameEvent.SHIELD

    assert game.snake.body[0] == (3, 1)
    assert game.lives == 3

    game.step()

    assert game.lives == 2
    assert not game.can_step


def test_obstacle_passes_stack_and_are_consumed_individually(monkeypatch):
    level = Level(10, (0, 1), Direction.RIGHT, frozenset({(3, 1), (4, 1)}))
    food = Food((1, 1), FoodKind.OBSTACLE_PASS)
    foods = iter([Food((2, 1), FoodKind.OBSTACLE_PASS), Food((0, 0), FoodKind.GROW)])
    monkeypatch.setattr("game.place_food", lambda *_: next(foods))
    game = Game(6, 4, level.spawn(1), food, levels=(level,))

    game.step()
    game.step()
    assert game.obstacle_passes == 2

    game.step()
    assert game.obstacle_passes == 1
    game.step()
    assert game.obstacle_passes == 0
    assert game.lives == 3


def test_obstacle_pass_does_not_protect_against_the_body(monkeypatch):
    snake = Snake(((2, 2), (2, 3), (3, 3), (4, 3), (4, 2)), Direction.UP)
    monkeypatch.setattr("game.place_food", lambda *_: Food((0, 0), FoodKind.GROW))
    game = Game(5, 5, snake, Food((2, 1), FoodKind.OBSTACLE_PASS))

    game.step()
    game.step(Direction.RIGHT)
    game.step(Direction.DOWN)

    assert game.step(Direction.LEFT) is GameEvent.COLLISION
    assert game.lives == 2
    assert game.obstacle_passes == 1


def test_obstacle_food_does_not_protect_board_edge():
    snake = Snake(((2, 1),), Direction.RIGHT)
    game = Game(4, 4, snake, Food((3, 1), FoodKind.OBSTACLE_PASS))

    game.step()
    game.step()

    assert game.lives == 2


def test_manual_pause_preserves_current_snake_and_food():
    snake = Snake(((1, 1),), Direction.RIGHT)
    food = Food((4, 4), FoodKind.GROW)
    game = Game(5, 5, snake, food)
    game.step()
    game.toggle_pause()

    game.step(Direction.DOWN)

    assert not game.can_step
    assert game.snake.body == ((2, 1),)
    assert game.food == food
    assert game.lives == 3

    game.toggle_pause()
    game.step(Direction.DOWN)

    assert game.snake.body == ((2, 2),)
