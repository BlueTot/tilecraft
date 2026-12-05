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


class NotificationsBuffer:
    """
        A notifications buffer is a queue of messages waiting to be displayed, implementing
        the Notifications interface.
    """
    def __init__(self) -> None:
        self.__messages: list[str] = []

    def print(self, text: str) -> None:
        """ Add a message `text` to the queue """
        self.__messages.append(text)

    def drain(self) -> list[str]:
        """ Remove all messages from the queue """
        messages = self.__messages
        self.__messages = []
        return messages
