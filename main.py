import pygame

WINDOW_WIDTH = 640
WINDOW_HEIGHT = 480

CELL_SIZE = 40

WIDTH = int(WINDOW_WIDTH / CELL_SIZE)
HEIGHT = int(WINDOW_HEIGHT / CELL_SIZE)

BG_COLOR = (0, 0, 0)
GRID_COLOR = (30, 30, 30)
#APPLE_COLOR = (255, 0, 0)
#APPLE_OUTER_COLOR = (200, 0, 0)
#SNAKE_COLOR = (0, 255, 0)
#SNAKE_OUTER_COLOR = (0, 200, 0)

FPS = 10


def main():
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    clock = pygame.time.Clock()
    running = True
    pygame.display.set_caption('Змейка')

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        screen.fill(BG_COLOR)
        for i in range(WIDTH):
            pygame.draw.line(screen, GRID_COLOR, (i * CELL_SIZE, 0), (i * CELL_SIZE, WINDOW_HEIGHT), 2)
        for i in range(HEIGHT):
            pygame.draw.line(screen, GRID_COLOR, (0, i * CELL_SIZE), (WINDOW_WIDTH, i * CELL_SIZE), 2)

        # keys = pygame.key.get_pressed()

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()


if __name__ == "__main__":
    main()
