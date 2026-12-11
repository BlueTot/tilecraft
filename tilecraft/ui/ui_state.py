from dataclasses import dataclass

from tilecraft.music_player import MusicPlayer
from tilecraft.ui.game.console import Console


@dataclass
class UIState:
    """
        Frontend state preserved between interface transitions
    """
    console: Console
    music_player: MusicPlayer
