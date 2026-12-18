import pygame

from food import Food, FoodKind
from game import INITIAL_STEP_MS
from main import main
from renderer import HUD_HEIGHT


def play_frames(monkeypatch, *event_batches, tick_times=None):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    ticks = iter(tick_times or [INITIAL_STEP_MS] * len(event_batches))

    class StepClock:
        def tick(self, fps):
            return next(ticks)

    batches = iter((*event_batches, [pygame.event.Event(pygame.QUIT)]))
    monkeypatch.setattr(pygame.event, "get", lambda: next(batches))
    monkeypatch.setattr(pygame.time, "Clock", StepClock)
    frames = []
    monkeypatch.setattr(
        pygame.display,
        "flip",
        lambda: frames.append(pygame.display.get_surface().copy()),
    )

    main()
    return frames


def test_main_displays_board_on_first_frame(monkeypatch):
    (frame,) = play_frames(monkeypatch, [])

    assert frame.get_at((420, HUD_HEIGHT + 140))[:3] == (0, 255, 0)
    assert frame.get_at((426, HUD_HEIGHT + 226))[:3] == (255, 0, 0)


def test_secret_code_recolors_the_snake_and_can_be_repeated(monkeypatch):
    keys = [pygame.event.Event(pygame.KEYDOWN, key=key)
            for key in (pygame.K_s, pygame.K_n, pygame.K_a, pygame.K_k, pygame.K_e)]
    frames = play_frames(monkeypatch, [], keys, keys,
                         tick_times=[0, 0, 0])
    head = (420, HUD_HEIGHT + 140)
    body = (420, HUD_HEIGHT + 100)

    assert frames[1].get_at(head) != frames[0].get_at(head)
    assert frames[1].get_at(head) != frames[1].get_at(body)
    assert frames[2].get_at(head) == frames[0].get_at(head)


def test_main_plays_sounds_for_food_and_manual_pause(monkeypatch):
    from game import GameEvent

    played = []
    monkeypatch.setattr("audio.Audio.play", lambda self, event: played.append(event))
    space = [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)]
    play_frames(monkeypatch, [], [], [], space, space)

    assert played == [GameEvent.FOOD, GameEvent.PAUSE, GameEvent.RESUME]


def test_space_pauses_play_and_resumes_after_full_interval(monkeypatch):
    space = [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)]
    frames = play_frames(monkeypatch, [], [], space, [], space, [], [],
                         tick_times=[180, 180, 1000, 1000, 90, 90, 90])
    moved = (420, HUD_HEIGHT + 180)
    next_head = (420, HUD_HEIGHT + 220)

    assert frames[1].get_at(moved)[:3] == (0, 255, 0)
    assert pygame.image.tobytes(frames[2], "RGB") == pygame.image.tobytes(frames[3], "RGB")
    assert frames[4].get_at(next_head)[:3] != (0, 255, 0)
    assert frames[5].get_at(next_head)[:3] != (0, 255, 0)
    assert frames[6].get_at(next_head)[:3] == (0, 255, 0)


def test_main_uses_first_valid_turn_per_step(monkeypatch):
    keys = [
        pygame.event.Event(pygame.KEYDOWN, key=key)
        for key in (pygame.K_UP, pygame.K_RIGHT, pygame.K_LEFT)
    ]

    _, frame = play_frames(monkeypatch, [], keys)

    assert frame.get_at((460, HUD_HEIGHT + 140))[:3] == (0, 255, 0)
    assert frame.get_at((380, HUD_HEIGHT + 140))[:3] == (0, 0, 0)


def test_main_grows_snake_and_stops_it_at_the_wall(monkeypatch):
    monkeypatch.setattr("game.place_food", lambda *_: Food((0, 0), FoodKind.BONUS))
    frames = play_frames(monkeypatch, *([] for _ in range(11)))

    assert frames[2].get_at((420, HUD_HEIGHT + 220))[:3] == (0, 255, 0)
    assert frames[2].get_at((420, HUD_HEIGHT + 100))[:3] == (0, 255, 0)
    assert frames[-1].get_at((420, HUD_HEIGHT + 460))[:3] == (0, 255, 0)
    assert pygame.image.tobytes(frames[-1], "RGB") == pygame.image.tobytes(
        frames[-2], "RGB"
    )


def test_main_resumes_from_spawn_after_space(monkeypatch):
    monkeypatch.setattr("game.place_food", lambda *_: Food((0, 0), FoodKind.BONUS))
    space = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)
    frames = play_frames(monkeypatch, *([[]] * 11), [space], [])
    spawn_head = (420, HUD_HEIGHT + 140)
    next_head = (420, HUD_HEIGHT + 180)

    assert frames[-2].get_at(spawn_head)[:3] == (0, 255, 0)
    assert frames[-2].get_at(next_head)[:3] == (0, 0, 0)
    assert frames[-1].get_at(next_head)[:3] == (0, 255, 0)
    lives_area = (128, 0, 96, HUD_HEIGHT)
    assert pygame.image.tobytes(frames[0].subsurface(lives_area), "RGB") != (
        pygame.image.tobytes(frames[-2].subsurface(lives_area), "RGB")
    )


def test_main_starts_new_game_after_last_life(monkeypatch):
    monkeypatch.setattr("game.place_food", lambda *_: Food((0, 0), FoodKind.BONUS))
    space = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)
    events_until_collision = [[]] * 9
    frames = play_frames(
        monkeypatch,
        [],
        *events_until_collision,
        [space],
        *events_until_collision,
        [space],
        *events_until_collision,
        [space],
    )

    assert pygame.image.tobytes(frames[0], "RGB") == pygame.image.tobytes(
        frames[-1], "RGB"
    )


def test_main_updates_score_display_when_eating(monkeypatch):
    before_move, before_food, after_food = play_frames(monkeypatch, [], [], [])
    score_area = (0, 0, 150, HUD_HEIGHT)

    assert pygame.image.tobytes(before_move.subsurface(score_area), "RGB") == (
        pygame.image.tobytes(before_food.subsurface(score_area), "RGB")
    )
    assert pygame.image.tobytes(before_food.subsurface(score_area), "RGB") != (
        pygame.image.tobytes(after_food.subsurface(score_area), "RGB")
    )


def test_main_uses_new_interval_after_speed_food(monkeypatch):
    next_food = iter([Food((10, 6), FoodKind.SPEED_UP), Food((0, 0), FoodKind.BONUS)])
    monkeypatch.setattr("game.place_food", lambda *_: next(next_food))
    frames = play_frames(
        monkeypatch, [], [], [], [], [], tick_times=[180, 180, 180, 155, 155]
    )
    next_head = (420, HUD_HEIGHT + 300)

    assert frames[3].get_at(next_head)[:3] == (0, 0, 0)
    assert frames[4].get_at(next_head)[:3] == (0, 255, 0)


def test_main_displays_all_three_boards_and_restarts_after_victory(monkeypatch):
    foods_on_route = iter([
        *(Food((10, y), FoodKind.BONUS) for y in range(6, 9)),
        *(Food((x, 2), FoodKind.BONUS) for x in range(8, 11)),
        *(Food((x, 1), FoodKind.BONUS) for x in range(13, 16)),
        Food((15, 2), FoodKind.BONUS),
    ])
    monkeypatch.setattr("game.place_food", lambda *_: next(foods_on_route))
    space = [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)]
    down = [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_DOWN)]
    frames = play_frames(
        monkeypatch,
        *([[]] * 7),
        space,
        *([[]] * 3),
        [],
        space,
        *([[]] * 3),
        down,
        [],
        space,
    )

    for frame_index, x, y in [(0, 220, 180), (5, 460, 140), (10, 540, 100)]:
        assert frames[frame_index].get_at((x, HUD_HEIGHT + y))[:3] == (130, 145, 160)

    assert pygame.image.tobytes(frames[-3], "RGB") == pygame.image.tobytes(
        frames[-2], "RGB"
    )
    assert pygame.image.tobytes(frames[0], "RGB") == pygame.image.tobytes(
        frames[-1], "RGB"
    )
