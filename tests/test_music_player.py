from unittest.mock import Mock

import pygame
import pytest

from tilecraft.advancements import AdvancementsManager
from tilecraft.commands import Commands
from tilecraft.game_state import GameState, SpeedrunTimer
from tilecraft.inventory import Inventory
from tilecraft.items import Item
from tilecraft.notifications import NotificationsBuffer
from tilecraft.player import Player
from tilecraft.ui.music_player import PygameMusicPlayer


class RecordingMusicPlayer:
    def __init__(self) -> None:
        self.tracks: list[str] = []

    def play(self, track: str) -> None:
        self.tracks.append(track)


def make_commands(*items: str) -> tuple[Commands, RecordingMusicPlayer, NotificationsBuffer, Mock]:
    inventory = Inventory()
    for name in items:
        inventory.add(Item.new(name, 1))
    player = Mock(spec=Player, inventory=inventory, advancements_manager=AdvancementsManager())
    timer = Mock(spec=SpeedrunTimer, running=True)
    game_state = Mock(spec=GameState, player=player, timer=timer)
    music_player = RecordingMusicPlayer()
    notifications = NotificationsBuffer()
    return Commands(game_state, notifications, music_player), music_player, notifications, timer


def test_playpigstep_plays_each_time_and_announces_advancement_once() -> None:
    """ Test that Pigstep replays and only the first play announces the unlock and stops the timer. """
    commands, music_player, notifications, timer = make_commands("Pigstep Disc", "Jukebox")

    commands.handle(1, "/playpigstep")

    assert music_player.tracks == ["pigstep.mp3"]
    assert notifications.drain() == ["Advancement unlocked: Music Player"]
    assert timer.running is False

    commands.handle(1, "/playpigstep")

    assert music_player.tracks == ["pigstep.mp3", "pigstep.mp3"]
    assert notifications.drain() == []


@pytest.mark.parametrize("item", ["Pigstep Disc", "Jukebox"])
def test_playpigstep_requires_both_disc_and_jukebox(item: str) -> None:
    """ Test that either missing item blocks playback and leaves the timer running. """
    commands, music_player, notifications, timer = make_commands(item)

    commands.handle(1, "/playpigstep")

    assert music_player.tracks == []
    assert notifications.drain() == ["Error: Not Enough Resources"]
    assert timer.running is True


def test_pygame_music_player_plays_packaged_track(monkeypatch: pytest.MonkeyPatch) -> None:
    """ Test that the pygame player starts the packaged track using SDL's dummy audio driver. """
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    pygame.mixer.quit()
    music_player = PygameMusicPlayer()

    try:
        assert not music_player.is_playing()
        music_player.play("pigstep.mp3")
        assert music_player.is_playing()
    finally:
        pygame.mixer.quit()
