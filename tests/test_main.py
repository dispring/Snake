import pygame

from main import STEP_MS, main


class StepClock:
    def tick(self, fps):
        return STEP_MS


def play_frames(monkeypatch, *event_batches):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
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
    frame, = play_frames(monkeypatch, [])

    assert frame.get_at((420, 140))[:3] == (0, 255, 0)
    assert frame.get_at((420, 220))[:3] == (255, 0, 0)


def test_main_uses_first_valid_turn_per_step(monkeypatch):
    keys = [
        pygame.event.Event(pygame.KEYDOWN, key=key)
        for key in (pygame.K_UP, pygame.K_RIGHT, pygame.K_LEFT)
    ]

    _, frame = play_frames(monkeypatch, [], keys)

    assert frame.get_at((460, 140))[:3] == (0, 255, 0)
    assert frame.get_at((380, 140))[:3] == (0, 0, 0)


def test_main_grows_snake_and_stops_it_at_the_wall(monkeypatch):
    frames = play_frames(monkeypatch, *([] for _ in range(10)))

    assert frames[2].get_at((420, 220))[:3] == (0, 255, 0)
    assert frames[2].get_at((420, 100))[:3] == (0, 255, 0)
    assert frames[-1].get_at((420, 460))[:3] == (0, 255, 0)
    assert pygame.image.tobytes(frames[-1], "RGB") == pygame.image.tobytes(
        frames[-2], "RGB"
    )
