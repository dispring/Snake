from dataclasses import dataclass, field

from food import Food, place_food
from snake import Snake

INITIAL_STEP_MS = 180
MIN_STEP_MS = 80
MAX_STEP_MS = 300
STARTING_LIVES = 3


@dataclass
class Game:
    width: int
    height: int
    snake: Snake
    food: Food | None
    score: int = 0
    step_ms: int = INITIAL_STEP_MS
    lives: int = field(default=STARTING_LIVES, init=False)
    waiting_to_respawn: bool = field(default=False, init=False)
    _spawn_snake: Snake = field(init=False, repr=False)

    def __post_init__(self):
        self._spawn_snake = self.snake

    @property
    def finished(self):
        return self.lives == 0 or self.food is None

    @property
    def can_step(self):
        return not self.finished and not self.waiting_to_respawn

    def step(self, direction=None):
        if not self.can_step:
            return

        food = self.food
        moved = self.snake.step(
            direction or self.snake.direction, self.width, self.height, food
        )
        if moved is None:
            self.lives -= 1
            self.waiting_to_respawn = self.lives > 0
            return

        self.snake = moved
        if moved.body[0] == food.position:
            self._eat(food)

    def resume(self):
        if not self.waiting_to_respawn:
            return

        self.snake = self._spawn_snake
        if self.food.position in self.snake.body:
            self.food = place_food(self.width, self.height, self.snake.body)
        self.waiting_to_respawn = False

    def _eat(self, food):
        effect = food.kind.value
        self.score += effect.points
        self.step_ms = max(
            MIN_STEP_MS, min(self.step_ms + effect.step_ms_change, MAX_STEP_MS)
        )
        self.food = place_food(self.width, self.height, self.snake.body)
