import pygame


def test_audio_plays_looping_music_and_can_pause_it(monkeypatch):
    from audio import Audio
    from game import GameEvent

    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    pygame.mixer.init()
    try:
        audio = Audio()
        channel = pygame.mixer.Channel(0)
        assert channel.get_busy()
        audio.set_paused(True)
        audio.play(GameEvent.PAUSE)
        assert pygame.mixer.Channel(1).get_busy()
        assert channel.get_sound() is not None
        audio.set_paused(False)
        assert channel.get_busy()
    finally:
        pygame.mixer.quit()


def test_audio_is_optional_when_mixer_is_unavailable():
    from audio import Audio
    from game import GameEvent

    pygame.mixer.quit()
    audio = Audio()
    audio.play(GameEvent.FOOD)
    audio.set_paused(True)
    audio.set_paused(False)
