from dataclasses import dataclass, field
from enum import Enum, auto

from food import Food, place_food
from levels import Level
from snake import Snake

INITIAL_STEP_MS = 180
MIN_STEP_MS = 80
MAX_STEP_MS = 300
STARTING_LIVES = 3
SECRET_CODE = "snake"


class Pause(Enum):
    COLLISION = auto()
    NEW_LEVEL = auto()
    MANUAL = auto()


class GameEvent(Enum):
    FOOD = auto()
    POWER_UP = auto()
    SHIELD = auto()
    PORTAL = auto()
    COLLISION = auto()
    NEW_LEVEL = auto()
    WIN = auto()
    GAME_OVER = auto()
    PAUSE = auto()
    RESUME = auto()
    SECRET = auto()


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
    obstacle_passes: int = field(default=0, init=False)
    level_index: int = field(default=0, init=False)
    pause: Pause | None = field(default=None, init=False)
    won: bool = field(default=False, init=False)
    rainbow: bool = field(default=False, init=False)
    _secret_input: str = field(default="", init=False, repr=False)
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
    def portals(self):
        level = self.level
        return level.portals if level is not None else ()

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
            obstacles=self.obstacles if self.obstacle_passes == 0 else (),
            portals=self.portals,
        )
        if moved is None:
            self.lives -= 1
            if self.lives > 0:
                self.pause = Pause.COLLISION
                return GameEvent.COLLISION
            return GameEvent.GAME_OVER

        self.snake = moved
        if moved.body[0] in self.obstacles:
            self.obstacle_passes -= 1
            return GameEvent.SHIELD
        if moved.body[0] == food.position:
            return self._eat(food)
        if moved.body[0] in self.portals:
            return GameEvent.PORTAL

    def toggle_pause(self):
        if self.can_step:
            self.pause = Pause.MANUAL
            return GameEvent.PAUSE
        elif self.pause is Pause.MANUAL:
            return self.resume()

    def resume(self):
        if self.pause is None:
            return
        if self.pause is Pause.COLLISION:
            self.snake = self._spawn_snake
            if self.food.position in self.snake.body:
                self._place_food()
        self.pause = None
        return GameEvent.RESUME

    def enter_secret(self, letter):
        self._secret_input = (self._secret_input + letter)[-len(SECRET_CODE):]
        if self._secret_input == SECRET_CODE:
            self.rainbow = not self.rainbow
            self._secret_input = ""
            return GameEvent.SECRET

    def _eat(self, food):
        effect = food.kind.value
        self.score += effect.points
        self.lives += effect.extra_lives
        self.obstacle_passes += effect.obstacle_passes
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

        if self.finished:
            return GameEvent.WIN
        if self.pause is Pause.NEW_LEVEL:
            return GameEvent.NEW_LEVEL
        if effect.extra_lives or effect.obstacle_passes:
            return GameEvent.POWER_UP
        return GameEvent.FOOD

    def _advance_level(self):
        if self.level_index + 1 == len(self.levels):
            self.won = True
            return

        self.level_index += 1
        self.snake = self.level.spawn(len(self.snake.body))
        self._spawn_snake = self.snake
        self.pause = Pause.NEW_LEVEL

    def _place_food(self):
        occupied = (*self.snake.body, *self.obstacles, *self.portals)
        self.food = place_food(self.width, self.height, occupied)
