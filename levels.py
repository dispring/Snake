from dataclasses import dataclass

from direction import Direction
from snake import Snake

BOARD_COLUMNS = 16
BOARD_ROWS = 12
STARTING_LENGTH = 3


@dataclass(frozen=True)
class Level:
    target_score: int
    spawn_head: tuple[int, int]
    spawn_direction: Direction
    obstacles: frozenset[tuple[int, int]] = frozenset()
    spawn_tail: tuple[tuple[int, int], ...] = ()
    portals: tuple[tuple[int, int], tuple[int, int]] | tuple[()] = ()

    def spawn(self, length):
        if self.spawn_tail:
            if length > len(self.spawn_tail) + 1:
                raise ValueError("Snake exceeds the level's spawn path")
            body = (self.spawn_head, *self.spawn_tail[: length - 1])
            return Snake(body, self.spawn_direction)

        x, y = self.spawn_head
        dx, dy = self.spawn_direction.value
        body = tuple((x - dx * index, y - dy * index) for index in range(length))
        return Snake(body, self.spawn_direction)


def _right_facing_level(target_score, spawn_head, obstacles, portals):
    x, y = spawn_head
    bottom = BOARD_ROWS - 1
    spawn_tail = (
        *((column, y) for column in range(x - 1, -1, -1)),
        *((0, row) for row in range(y + 1, BOARD_ROWS)),
        *((column, bottom) for column in range(1, BOARD_COLUMNS)),
    )
    return Level(target_score, spawn_head, Direction.RIGHT, obstacles, spawn_tail, portals)


LEVELS = (
    Level(
        target_score=15,
        spawn_head=(10, 3),
        spawn_direction=Direction.DOWN,
        obstacles=frozenset((5, y) for y in range(4, 8)),
        portals=((2, 2), (13, 8)),
    ),
    _right_facing_level(
        target_score=30,
        spawn_head=(7, 2),
        obstacles=frozenset(
            {(5, y) for y in range(4, 9)}
            | {(11, y) for y in range(3, 8)}
            | {(x, 9) for x in range(7, 11)}
        ),
        portals=((2, 5), (13, 9)),
    ),
    _right_facing_level(
        target_score=50,
        spawn_head=(12, 1),
        obstacles=frozenset(
            {(x, 4) for x in range(3, 8)}
            | {(x, 7) for x in range(9, 14)}
            | {(x, 9) for x in range(5, 10)}
            | {(13, y) for y in range(2, 5)}
        ),
        portals=((2, 6), (14, 10)),
    ),
)
