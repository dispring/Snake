from dataclasses import dataclass, field

from food import Food, place_food
from snake import Snake

INITIAL_STEP_MS = 180
MIN_STEP_MS = 80
MAX_STEP_MS = 300


@dataclass
class Game:
    width: int
    height: int
    snake: Snake
    food: Food | None
    score: int = 0
    step_ms: int = INITIAL_STEP_MS
    crashed: bool = field(default=False, init=False)

    @property
    def finished(self):
        return self.crashed or self.food is None

    def step(self, direction=None):
        food = self.food
        if self.crashed or food is None:
            return

        moved = self.snake.step(
            direction or self.snake.direction, self.width, self.height, food
        )
        if moved is None:
            self.crashed = True
            return

        self.snake = moved
        if moved.body[0] == food.position:
            self._eat(food)

    def _eat(self, food):
        effect = food.kind.value
        self.score += effect.points
        self.step_ms = max(
            MIN_STEP_MS, min(self.step_ms + effect.step_ms_change, MAX_STEP_MS)
        )
        self.food = place_food(self.width, self.height, self.snake.body)
