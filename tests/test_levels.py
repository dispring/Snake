import pytest

from direction import Direction
from food import Food, FoodKind
from game import Game, GameEvent
from levels import BOARD_COLUMNS, BOARD_ROWS, LEVELS, STARTING_LENGTH, Level


def test_reaching_target_score_with_bonus_opens_next_level_without_growth():
    first = Level(5, (2, 1), Direction.RIGHT)
    second = Level(10, (4, 3), Direction.RIGHT, frozenset({(4, 1)}))
    game = Game(
        8, 5, first.spawn(3), Food((3, 1), FoodKind.BONUS),
        step_ms=155, levels=(first, second),
    )

    game.step()
    game.step(Direction.UP)

    assert game.level == second
    assert game.snake == second.spawn(3)
    assert game.food.position not in game.snake.body
    assert game.food.position not in second.obstacles
    assert game.score == 5
    assert game.step_ms == 155
    assert game.lives == 3
    assert not game.can_step

    game.resume()
    game.step()

    assert game.snake.body[0] == (5, 3)


def test_growth_does_not_open_next_level_before_target_score():
    first = Level(4, (2, 1), Direction.RIGHT)
    second = Level(9, (4, 3), Direction.RIGHT)
    game = Game(
        8, 5, first.spawn(3), Food((3, 1), FoodKind.GROW), levels=(first, second)
    )

    game.step()

    assert len(game.snake.body) == 4
    assert game.score == 1
    assert game.level == first
    assert game.can_step


def test_hitting_obstacle_costs_life_and_respawns_on_current_level(monkeypatch):
    first = Level(1, (2, 1), Direction.RIGHT)
    second = Level(5, (4, 3), Direction.RIGHT, frozenset({(6, 3)}))
    monkeypatch.setattr("game.place_food", lambda *_: Food((0, 0), FoodKind.BONUS))
    game = Game(8, 5, first.spawn(3), Food((3, 1), FoodKind.GROW), levels=(first, second))

    game.step()
    game.resume()
    game.step()
    game.step()

    assert game.lives == 2
    assert game.snake.body[0] == (5, 3)
    assert not game.can_step

    game.resume()

    assert game.level == second
    assert game.snake == second.spawn(4)


def test_reaching_target_on_last_level_wins():
    last = Level(5, (2, 1), Direction.RIGHT)
    game = Game(
        8, 5, last.spawn(3), Food((3, 1), FoodKind.GROW), score=4, levels=(last,)
    )

    game.step()
    game.resume()
    game.step()

    assert game.won
    assert game.finished
    assert game.lives == 3
    assert game.score == 5
    assert len(game.snake.body) == 4
    assert game.snake.body[0] == (3, 1)


def test_new_food_avoids_obstacles_when_only_one_free_cell_remains():
    level = Level(5, (1, 0), Direction.RIGHT, frozenset({(0, 1), (2, 1)}))
    game = Game(3, 2, level.spawn(2), Food((2, 0), FoodKind.GROW), levels=(level,))

    game.step()

    assert game.food.position == (1, 1)
    assert game.level == level
    assert game.can_step


def test_campaign_finishes_at_fifty_points():
    assert tuple(level.target_score for level in LEVELS) == (15, 30, 50)


def test_game_uses_level_portals_and_excludes_them_from_food_placement(monkeypatch):
    level = Level(10, (0, 0), Direction.RIGHT, portals=((1, 0), (3, 1)))
    level_food = Food((4, 1), FoodKind.GROW)
    game = Game(5, 2, level.spawn(1), level_food, levels=(level,))
    monkeypatch.setattr("food.random.choice", lambda cells: (1, 0) if (1, 0) in cells else cells[0])

    assert game.step() is GameEvent.PORTAL
    assert game.snake.body == ((3, 1),)
    assert game.food == level_food

    game.step()
    assert game.snake.body == ((4, 1), (3, 1))
    assert game.food.position not in level.portals


@pytest.mark.parametrize(
    ("level", "previous_score"),
    tuple(zip(LEVELS, (0, *(level.target_score for level in LEVELS[:-1])))),
)
def test_level_starts_on_clear_connected_board(level, previous_score):
    max_entry_length = STARTING_LENGTH + previous_score
    snake = level.spawn(max_entry_length)
    board = {(x, y) for y in range(BOARD_ROWS) for x in range(BOARD_COLUMNS)}
    free = board - level.obstacles
    start = snake.body[0]
    reachable = {start}
    frontier = [start]

    while frontier:
        x, y = frontier.pop()
        for direction in Direction:
            dx, dy = direction.value
            neighbor = (x + dx, y + dy)
            if neighbor in free and neighbor not in reachable:
                reachable.add(neighbor)
                frontier.append(neighbor)

    assert level.target_score > previous_score
    assert len(set(snake.body)) == max_entry_length
    assert all(
        abs(x - next_x) + abs(y - next_y) == 1
        for (x, y), (next_x, next_y) in zip(snake.body, snake.body[1:])
    )
    assert set(snake.body) <= free
    assert len(set(level.portals)) == 2
    assert set(level.portals) <= free - set(snake.body)
    assert snake.step(
        snake.direction, BOARD_COLUMNS, BOARD_ROWS, obstacles=level.obstacles
    )
    assert reachable == free
