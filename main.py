import pygame

from direction import Direction
from food import Food, FoodKind
from game import Game
from levels import BOARD_COLUMNS, BOARD_ROWS, LEVELS, STARTING_LENGTH
from renderer import WINDOW_HEIGHT, WINDOW_WIDTH, draw_frame

FPS = 60
HUD_FONT_SIZE = 24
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
    hud_font = pygame.font.Font(None, HUD_FONT_SIZE)
    game = new_game()
    turn = None
    elapsed = 0

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return
            if event.type != pygame.KEYDOWN:
                continue
            if game.can_step:
                if turn is None:
                    turn = read_turn(event.key, game.snake.direction)
            elif event.key == pygame.K_SPACE:
                if game.finished:
                    game = new_game()
                else:
                    game.resume()
                elapsed = 0

        if game.can_step and elapsed >= game.step_ms:
            elapsed %= game.step_ms
            game.step(turn)
            turn = None

        draw_frame(screen, game, hud_font)
        pygame.display.flip()
        elapsed += clock.tick(FPS)


def new_game():
    snake = LEVELS[0].spawn(STARTING_LENGTH)
    return Game(
        BOARD_COLUMNS, BOARD_ROWS, snake, Food((10, 5), FoodKind.GROW), levels=LEVELS
    )


def read_turn(key, direction):
    requested = ARROW_KEYS.get(key)
    if requested is not None and direction.can_turn_to(requested):
        return requested
    return None


if __name__ == "__main__":
    main()
