from tilecraft.commands import Commands
from tilecraft.game_state import GameState
from tilecraft.ui.game.console import Screen

def create_console(game_state: GameState) -> Screen:
    """ Creates a new console for the game, passing in the existing notifications buffer """
    return Screen(
        Commands(game_state, game_state.notifications)
    )
