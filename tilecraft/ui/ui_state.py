from dataclasses import dataclass

from tilecraft.ui.game.console import Screen


@dataclass
class UIState:
    """
        Frontend state preserved between interface transitions
    """
    console: Screen
