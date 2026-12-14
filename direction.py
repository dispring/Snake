from enum import Enum


class Direction(Enum):
    UP = (0, -1)
    DOWN = (0, 1)
    LEFT = (-1, 0)
    RIGHT = (1, 0)

    def can_turn_to(self, direction):
        dx, dy = self.value
        next_dx, next_dy = direction.value
        return dx * next_dx + dy * next_dy == 0
