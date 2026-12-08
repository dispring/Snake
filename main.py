import pygame
from direction import Direction

WINDOW_WIDTH = 640
WINDOW_HEIGHT = 480

CELL_SIZE = 40

WIDTH = int(WINDOW_WIDTH / CELL_SIZE)
HEIGHT = int(WINDOW_HEIGHT / CELL_SIZE)

BG_COLOR = (0, 0, 0)
GRID_COLOR = (30, 30, 30)
APPLE_COLOR = (255, 0, 0)
SNAKE_COLOR = (0, 255, 0)

FPS = 60


def main():
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    clock = pygame.time.Clock()
    running = True
    pygame.display.set_caption('Змейка')

    apples = [(10, 5)]
    snake = [(10, 3), (10, 2), (10, 1)]
    snake_direction = Direction.RIGHT

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        # keys = pygame.key.get_pressed()

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()

def draw_frame(screen, apples, snake):
    screen.fill(BG_COLOR)
    draw_grid(screen)
    draw_apples(screen, apples)
    draw_snake(screen, snake)

def draw_grid(screen):
    for i in range(WIDTH):
        pygame.draw.line(screen, GRID_COLOR, (i * CELL_SIZE, 0), (i * CELL_SIZE, WINDOW_HEIGHT), 2)
    for i in range(HEIGHT):
        pygame.draw.line(screen, GRID_COLOR, (0, i * CELL_SIZE), (WINDOW_WIDTH, i * CELL_SIZE), 2)


def draw_apples(screen, apples):
    for apple in apples:
        pygame.draw.circle(screen,
                           APPLE_COLOR,
                           (apple[0] * CELL_SIZE + CELL_SIZE * 0.5, apple[1] * CELL_SIZE + CELL_SIZE * 0.5),
                           10)


def draw_snake(screen, snake):
    for segment in snake:
        rect = pygame.Rect((segment[0] * CELL_SIZE, segment[1] * CELL_SIZE), (CELL_SIZE, CELL_SIZE))
        pygame.draw.rect(screen,
                         SNAKE_COLOR,
                         rect)


if __name__ == "__main__":
    main()
