import pygame

from direction import Direction
from food import place_apple
from renderer import HEIGHT, WIDTH, WINDOW_HEIGHT, WINDOW_WIDTH, draw_frame
from snake import Snake

FPS = 60
STEP_MS = 180
ARROW_KEYS = {
    pygame.K_UP: Direction.UP,
    pygame.K_DOWN: Direction.DOWN,
    pygame.K_LEFT: Direction.LEFT,
    pygame.K_RIGHT: Direction.RIGHT,
}


def main():
    pygame.init()
    try:
        screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Змейка")
        play(screen)
    finally:
        pygame.quit()


def play(screen):
    clock = pygame.time.Clock()
    apple = (10, 5)
    snake = Snake(((10, 3), (10, 2), (10, 1)), Direction.DOWN)
    turn = None
    elapsed = 0
    playing = True

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return
            if turn is None:
                turn = read_turn(event, snake.direction)

        if playing and elapsed >= STEP_MS:
            elapsed %= STEP_MS
            moved = snake.step(turn or snake.direction, WIDTH, HEIGHT, apple)
            turn = None
            if moved is None:
                playing = False
            else:
                snake = moved
                if snake.body[0] == apple:
                    apple = place_apple(WIDTH, HEIGHT, snake.body)
                    playing = apple is not None

        draw_frame(screen, apple, snake.body)
        pygame.display.flip()
        elapsed += clock.tick(FPS)


def read_turn(event, direction):
    if event.type != pygame.KEYDOWN:
        return None
    requested = ARROW_KEYS.get(event.key)
    if requested is not None and direction.can_turn_to(requested):
        return requested
    return None


if __name__ == "__main__":
    main()
