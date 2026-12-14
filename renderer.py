import pygame

WINDOW_WIDTH = 640
WINDOW_HEIGHT = 480
CELL_SIZE = 40
WIDTH = WINDOW_WIDTH // CELL_SIZE
HEIGHT = WINDOW_HEIGHT // CELL_SIZE

BG_COLOR = (0, 0, 0)
GRID_COLOR = (30, 30, 30)
APPLE_COLOR = (255, 0, 0)
SNAKE_COLOR = (0, 255, 0)


def draw_frame(screen, apple, snake):
    screen.fill(BG_COLOR)
    draw_grid(screen)
    if apple is not None:
        draw_apple(screen, apple)
    draw_snake(screen, snake)


def draw_grid(screen):
    for column in range(WIDTH):
        x = column * CELL_SIZE
        pygame.draw.line(screen, GRID_COLOR, (x, 0), (x, WINDOW_HEIGHT), 2)
    for row in range(HEIGHT):
        y = row * CELL_SIZE
        pygame.draw.line(screen, GRID_COLOR, (0, y), (WINDOW_WIDTH, y), 2)


def draw_apple(screen, apple):
    x, y = apple
    center = (x * CELL_SIZE + CELL_SIZE // 2, y * CELL_SIZE + CELL_SIZE // 2)
    pygame.draw.circle(screen, APPLE_COLOR, center, 10)


def draw_snake(screen, snake):
    for x, y in snake:
        rect = pygame.Rect(x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
        pygame.draw.rect(screen, SNAKE_COLOR, rect)
