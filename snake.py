from dataclasses import dataclass

from direction import Direction


@dataclass(frozen=True)
class Snake:
    body: tuple[tuple[int, int], ...]
    direction: Direction

    def step(self, direction, width, height, food=None, *, obstacles=()):
        if not self.direction.can_turn_to(direction):
            direction = self.direction

        x, y = self.body[0]
        dx, dy = direction.value
        head = (x + dx, y + dy)
        length_change = 0
        if food is not None and head == food.position:
            length_change = food.kind.value.length_change
        retained_segments = max(0, len(self.body) - 1 + length_change)
        body = self.body[:retained_segments]

        if not inside_board(head, width, height) or head in body or head in obstacles:
            return None
        return Snake((head, *body), direction)


def inside_board(position, width, height):
    x, y = position
    return x in range(width) and y in range(height)
