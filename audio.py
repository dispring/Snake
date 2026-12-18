from array import array
from io import BytesIO
from math import sin, tau
import wave

import pygame

from game import GameEvent

SAMPLE_RATE = 22050
MUSIC_NOTES = (60, 64, 67, 64, 62, 65, 69, 65, 64, 67, 71, 67, 65, 69, 67, 62)
EVENT_NOTES = {
    GameEvent.FOOD: (76, 79),
    GameEvent.POWER_UP: (72, 76, 84),
    GameEvent.SHIELD: (57, 69, 81),
    GameEvent.PORTAL: (84, 72, 79),
    GameEvent.COLLISION: (55, 48, 43),
    GameEvent.NEW_LEVEL: (60, 64, 67, 72),
    GameEvent.WIN: (60, 64, 67, 72, 76, 84),
    GameEvent.GAME_OVER: (60, 55, 48, 36),
    GameEvent.PAUSE: (67, 60),
    GameEvent.RESUME: (60, 67),
    GameEvent.SECRET: (72, 76, 79, 83, 86),
}


class Audio:
    def __init__(self):
        self._effects = {}
        self._music = None
        self._paused = False
        if pygame.mixer.get_init() is None:
            return

        pygame.mixer.set_reserved(1)
        self._effects = {
            event: synthesize(notes, duration=0.075, volume=0.28)
            for event, notes in EVENT_NOTES.items()
        }
        self._theme = synthesize(MUSIC_NOTES, duration=0.23, volume=0.12)
        self._music = pygame.mixer.Channel(0)
        self._music.play(self._theme, loops=-1)

    def play(self, event):
        sound = self._effects.get(event)
        if sound is not None:
            sound.play()

    def set_paused(self, paused):
        if self._music is None or self._paused == paused:
            return
        self._paused = paused
        if paused:
            self._music.pause()
        else:
            self._music.unpause()


def synthesize(notes, *, duration, volume):
    samples = array("h")
    count = int(SAMPLE_RATE * duration)
    ramp = int(SAMPLE_RATE * 0.01)
    for note in notes:
        frequency = 440 * 2 ** ((note - 69) / 12)
        phase = tau * frequency / SAMPLE_RATE
        for index in range(count):
            envelope = min(1, index / ramp, (count - 1 - index) / ramp)
            tone = sin(index * phase) + 0.15 * sin(2 * index * phase)
            samples.append(int(32767 * volume * envelope * tone))

    data = BytesIO()
    with wave.open(data, "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(SAMPLE_RATE)
        wav.writeframes(samples.tobytes())
    data.seek(0)
    return pygame.mixer.Sound(file=data)
