from tilecraft.commands import Commands
from tilecraft.game_state import GameState
from tilecraft.music_player import MusicPlayer
from tilecraft.ui.game.console import Console

def create_console(game_state: GameState, music_player: MusicPlayer) -> Console:
    """ Creates a new console for the game, passing in the existing notifications buffer """
    return Console(
        Commands(game_state, game_state.notifications, music_player)
    )
