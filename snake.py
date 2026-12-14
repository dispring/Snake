from dataclasses import dataclass

from direction import Direction


@dataclass(frozen=True)
class Snake:
    body: tuple[tuple[int, int], ...]
    direction: Direction

    def step(self, direction, width, height, apple=None):
        if not self.direction.can_turn_to(direction):
            direction = self.direction

        x, y = self.body[0]
        dx, dy = direction.value
        head = (x + dx, y + dy)
        body = self.body if head == apple else self.body[:-1]

        if not inside_board(head, width, height) or head in body:
            return None
        return Snake((head, *body), direction)


def inside_board(position, width, height):
    x, y = position
    return x in range(width) and y in range(height)
