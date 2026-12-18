import random
from dataclasses import dataclass
from enum import Enum


@dataclass(frozen=True)
class FoodEffect:
    length_change: int = 0
    step_ms_change: int = 0
    points: int = 1
    extra_lives: int = 0
    obstacle_passes: int = 0


class FoodKind(Enum):
    GROW = FoodEffect(length_change=1)
    SHRINK = FoodEffect(length_change=-1)
    SPEED_UP = FoodEffect(step_ms_change=-25)
    SLOW_DOWN = FoodEffect(step_ms_change=25)
    BONUS = FoodEffect(points=5)
    EXTRA_LIFE = FoodEffect(extra_lives=1)
    OBSTACLE_PASS = FoodEffect(obstacle_passes=1)


@dataclass(frozen=True)
class Food:
    position: tuple[int, int]
    kind: FoodKind


FOOD_WEIGHTS = {
    FoodKind.GROW: 4,
    FoodKind.SHRINK: 1,
    FoodKind.SPEED_UP: 1,
    FoodKind.SLOW_DOWN: 1,
    FoodKind.BONUS: 1,
    FoodKind.EXTRA_LIFE: 1,
    FoodKind.OBSTACLE_PASS: 1,
}


def place_food(width, height, occupied_cells):
    occupied = set(occupied_cells)
    free_cells = [
        (x, y)
        for y in range(height)
        for x in range(width)
        if (x, y) not in occupied
    ]
    if not free_cells:
        return None

    (kind,) = random.choices(tuple(FOOD_WEIGHTS), weights=tuple(FOOD_WEIGHTS.values()))
    return Food(random.choice(free_cells), kind)
