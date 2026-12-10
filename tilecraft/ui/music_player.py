import pygame

from tilecraft import ASSETS_DIR
from tilecraft.music_player import MusicPlayer


GAMEPLAY_TRACKS = tuple(f"music/song{number}.mp3" for number in (3, 5, 7, 11, 12, 13, 14, 18))


class PygameMusicPlayer(MusicPlayer):
    def play(self, track: str) -> None:
        if pygame.mixer.get_init() is None:
            pygame.mixer.init()
        pygame.mixer.music.load(str(ASSETS_DIR / track))
        pygame.mixer.music.play()

    def is_playing(self) -> bool:
        return pygame.mixer.get_init() is not None and pygame.mixer.music.get_busy()
