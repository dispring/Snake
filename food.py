import random


def place_apple(width, height, body):
    occupied = set(body)
    free_cells = [
        (x, y)
        for y in range(height)
        for x in range(width)
        if (x, y) not in occupied
    ]
    return random.choice(free_cells) if free_cells else None
