from tilecraft.commands import Commands
from tilecraft.game_state import GameState
from tilecraft.music_player import MusicPlayer
from tilecraft.ui.game.console import Screen

def create_console(game_state: GameState, music_player: MusicPlayer) -> Screen:
    """ Creates a new console for the game, passing in the existing notifications buffer """
    return Screen(
        Commands(game_state, game_state.notifications, music_player)
    )
