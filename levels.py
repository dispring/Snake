from dataclasses import dataclass

from direction import Direction
from snake import Snake

STARTING_LENGTH = 3


@dataclass(frozen=True)
class Level:
    target_score: int
    spawn_head: tuple[int, int]
    spawn_direction: Direction
    obstacles: frozenset[tuple[int, int]] = frozenset()

    def spawn(self, length):
        x, y = self.spawn_head
        dx, dy = self.spawn_direction.value
        body = tuple((x - dx * index, y - dy * index) for index in range(length))
        return Snake(body, self.spawn_direction)


LEVELS = (
    Level(
        target_score=5,
        spawn_head=(10, 3),
        spawn_direction=Direction.DOWN,
        obstacles=frozenset((5, y) for y in range(4, 8)),
    ),
    Level(
        target_score=10,
        spawn_head=(7, 2),
        spawn_direction=Direction.RIGHT,
        obstacles=frozenset(
            {(5, y) for y in range(4, 9)}
            | {(11, y) for y in range(3, 8)}
            | {(x, 9) for x in range(7, 11)}
        ),
    ),
    Level(
        target_score=15,
        spawn_head=(12, 1),
        spawn_direction=Direction.RIGHT,
        obstacles=frozenset(
            {(x, 4) for x in range(3, 8)}
            | {(x, 7) for x in range(9, 14)}
            | {(x, 9) for x in range(5, 10)}
            | {(13, y) for y in range(2, 5)}
        ),
    ),
)
