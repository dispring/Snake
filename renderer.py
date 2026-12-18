import pygame

from food import FoodKind
from game import Pause
from levels import BOARD_COLUMNS, BOARD_ROWS

CELL_SIZE = 40
WINDOW_WIDTH = BOARD_COLUMNS * CELL_SIZE
BOARD_HEIGHT = BOARD_ROWS * CELL_SIZE
HUD_HEIGHT = 44
WINDOW_HEIGHT = BOARD_HEIGHT + HUD_HEIGHT

BG_COLOR = (0, 0, 0)
GRID_COLOR = (30, 30, 30)
OBSTACLE_COLOR = (130, 145, 160)
PORTAL_COLOR = (160, 115, 255)
SNAKE_COLOR = (0, 255, 0)
RAINBOW_COLORS = (
    (255, 80, 120), (255, 165, 75), (255, 225, 85),
    (70, 235, 135), (70, 195, 255), (170, 125, 255),
)
HUD_COLOR = (22, 27, 24)
TEXT_COLOR = (238, 242, 240)
FOOD_COLORS = {
    FoodKind.GROW: (255, 0, 0),
    FoodKind.SHRINK: (196, 132, 255),
    FoodKind.SPEED_UP: (255, 151, 78),
    FoodKind.SLOW_DOWN: (75, 195, 247),
    FoodKind.BONUS: (255, 224, 77),
    FoodKind.EXTRA_LIFE: (255, 105, 160),
    FoodKind.OBSTACLE_PASS: (85, 230, 190),
}


def draw_frame(screen, game, hud_font):
    draw_hud(screen, hud_font, game)
    board = screen.subsurface((0, HUD_HEIGHT, WINDOW_WIDTH, BOARD_HEIGHT))
    board.fill(BG_COLOR)
    draw_grid(board)
    draw_obstacles(board, game.obstacles)
    draw_portals(board, game.portals)
    if game.food is not None:
        draw_food(board, game.food)
    draw_snake(board, game.snake.body, rainbow=game.rainbow)
    if not game.can_step:
        draw_status(board, hud_font, game)


def draw_hud(screen, font, game):
    screen.fill(HUD_COLOR, (0, 0, WINDOW_WIDTH, HUD_HEIGHT))
    level = game.level
    score = str(game.score) if level is None else f"{game.score}/{level.target_score}"
    labels = [(14, f"Очки: {score}"), (130, f"Жизни: {game.lives}")]
    if level is not None:
        labels.append((224, f"Уровень {game.level_index + 1}"))
    labels.append((345, f"Щит: {game.obstacle_passes}"))
    for x, label in labels:
        text = font.render(label, True, TEXT_COLOR)
        screen.blit(text, text.get_rect(midleft=(x, HUD_HEIGHT // 2)))

    speed_text = font.render(f"Скорость: {1000 / game.step_ms:.1f} кл/с", True, TEXT_COLOR)
    screen.blit(
        speed_text,
        speed_text.get_rect(midright=(WINDOW_WIDTH - 14, HUD_HEIGHT // 2)),
    )


def draw_status(board, font, game):
    title = status_title(game)
    action = "Пробел — начать заново" if game.finished else "Пробел — продолжить"

    panel = pygame.Rect(0, 0, 340, 94)
    panel.center = board.get_rect().center
    pygame.draw.rect(board, HUD_COLOR, panel, border_radius=8)
    title_text = font.render(title, True, TEXT_COLOR)
    action_text = font.render(action, True, TEXT_COLOR)
    board.blit(title_text, title_text.get_rect(center=(panel.centerx, panel.y + 29)))
    board.blit(action_text, action_text.get_rect(center=(panel.centerx, panel.y + 63)))


def status_title(game):
    if game.won:
        return "Все уровни пройдены!"
    if game.lives == 0:
        return "Игра окончена"
    if game.finished:
        return "Поле заполнено"
    if game.pause is Pause.NEW_LEVEL:
        return f"Уровень {game.level_index + 1}"
    if game.pause is Pause.MANUAL:
        return "Пауза"
    return "Столкновение"


def draw_grid(screen):
    for column in range(BOARD_COLUMNS):
        x = column * CELL_SIZE
        pygame.draw.line(screen, GRID_COLOR, (x, 0), (x, BOARD_HEIGHT), 2)
    for row in range(BOARD_ROWS):
        y = row * CELL_SIZE
        pygame.draw.line(screen, GRID_COLOR, (0, y), (WINDOW_WIDTH, y), 2)


def draw_food(screen, food):
    column, row = food.position
    x = column * CELL_SIZE + CELL_SIZE // 2
    y = row * CELL_SIZE + CELL_SIZE // 2
    color = FOOD_COLORS[food.kind]

    match food.kind:
        case FoodKind.GROW | FoodKind.SHRINK:
            pygame.draw.circle(screen, color, (x, y), 10)
            pygame.draw.line(screen, TEXT_COLOR, (x - 4, y), (x + 4, y), 2)
            if food.kind == FoodKind.GROW:
                pygame.draw.line(screen, TEXT_COLOR, (x, y - 4), (x, y + 4), 2)
        case FoodKind.SPEED_UP | FoodKind.SLOW_DOWN:
            tip = -11 if food.kind == FoodKind.SPEED_UP else 11
            base_y = y - tip // 2
            pygame.draw.polygon(
                screen, color, [(x, y + tip), (x - 10, base_y), (x + 10, base_y)]
            )
        case FoodKind.BONUS:
            pygame.draw.polygon(
                screen, color, [(x, y - 11), (x + 11, y), (x, y + 11), (x - 11, y)]
            )
        case FoodKind.EXTRA_LIFE:
            pygame.draw.circle(screen, color, (x - 5, y - 4), 6)
            pygame.draw.circle(screen, color, (x + 5, y - 4), 6)
            pygame.draw.polygon(
                screen, color, [(x - 11, y - 3), (x + 11, y - 3), (x, y + 11)]
            )
        case FoodKind.OBSTACLE_PASS:
            pygame.draw.polygon(
                screen, color,
                [(x - 9, y - 10), (x + 9, y - 10), (x + 9, y + 3),
                 (x, y + 12), (x - 9, y + 3)],
            )


def draw_snake(screen, snake, *, rainbow=False):
    colors = RAINBOW_COLORS if rainbow else (SNAKE_COLOR,)
    for index, (x, y) in enumerate(snake):
        pygame.draw.rect(screen, colors[index % len(colors)], cell_rect(x, y))


def draw_obstacles(screen, obstacles):
    for x, y in obstacles:
        rect = cell_rect(x, y).inflate(-6, -6)
        pygame.draw.rect(screen, OBSTACLE_COLOR, rect, border_radius=4)


def draw_portals(screen, portals):
    for x, y in portals:
        center = cell_rect(x, y).center
        pygame.draw.circle(screen, PORTAL_COLOR, center, 13, 3)
        pygame.draw.circle(screen, PORTAL_COLOR, center, 6, 2)


def cell_rect(x, y):
    return pygame.Rect(x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
