from enum import auto, Enum
from typing import Protocol

class Notifications(Protocol):
    """
        Interface that represents a notifications handler that prints messages
    """
    def print(self, text: str) -> None:
        """ Send an output text message notification """
        ...

class InputRequest(Enum):
    """
        Request for screen user input sent from the backend
    """
    GIVE_ITEM = auto()
    TELEPORT = auto()
    ENCHANT = auto()
    EXPERIENCE = auto()
