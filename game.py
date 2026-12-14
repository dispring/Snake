from dataclasses import dataclass, field
from enum import Enum, auto

from food import Food, place_food
from levels import Level
from snake import Snake

INITIAL_STEP_MS = 180
MIN_STEP_MS = 80
MAX_STEP_MS = 300
STARTING_LIVES = 3


class Pause(Enum):
    COLLISION = auto()
    NEW_LEVEL = auto()


@dataclass
class Game:
    width: int
    height: int
    snake: Snake
    food: Food | None
    score: int = 0
    step_ms: int = INITIAL_STEP_MS
    levels: tuple[Level, ...] = ()
    lives: int = field(default=STARTING_LIVES, init=False)
    level_index: int = field(default=0, init=False)
    pause: Pause | None = field(default=None, init=False)
    won: bool = field(default=False, init=False)
    _spawn_snake: Snake = field(init=False, repr=False)

    def __post_init__(self):
        self._spawn_snake = self.snake

    @property
    def level(self):
        return self.levels[self.level_index] if self.levels else None

    @property
    def obstacles(self):
        level = self.level
        return level.obstacles if level is not None else frozenset()

    @property
    def finished(self):
        return self.lives == 0 or self.food is None

    @property
    def can_step(self):
        return not self.finished and self.pause is None

    def step(self, direction=None):
        if not self.can_step:
            return

        food = self.food
        moved = self.snake.step(
            direction or self.snake.direction,
            self.width,
            self.height,
            food,
            obstacles=self.obstacles,
        )
        if moved is None:
            self.lives -= 1
            if self.lives > 0:
                self.pause = Pause.COLLISION
            return

        self.snake = moved
        if moved.body[0] == food.position:
            self._eat(food)

    def resume(self):
        if self.pause is Pause.COLLISION:
            self.snake = self._spawn_snake
            if self.food.position in self.snake.body:
                self._place_food()
        self.pause = None

    def _eat(self, food):
        effect = food.kind.value
        self.score += effect.points
        self.step_ms = max(
            MIN_STEP_MS, min(self.step_ms + effect.step_ms_change, MAX_STEP_MS)
        )

        level = self.level
        if level is not None and self.score >= level.target_score:
            self._advance_level()
        if self.won:
            self.food = None
        else:
            self._place_food()

    def _advance_level(self):
        if self.level_index + 1 == len(self.levels):
            self.won = True
            return

        self.level_index += 1
        self.snake = self.level.spawn(len(self.snake.body))
        self._spawn_snake = self.snake
        self.pause = Pause.NEW_LEVEL

    def _place_food(self):
        occupied = (*self.snake.body, *self.obstacles)
        self.food = place_food(self.width, self.height, occupied)
