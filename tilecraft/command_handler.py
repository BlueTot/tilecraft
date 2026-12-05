from typing import Optional, Protocol

from tilecraft.notifications import InputRequest


class CommandHandler(Protocol):
    """
        An interface that defines a command handler, that can call an arbitrary
        command N times.
    """

    def handle(self, times: int, text: str) -> Optional[InputRequest]:
        """ Calls a command `text` iteratively, `times` times. """
        ...

    def give(self, text: str) -> None:
        """ Return call for the /give command on the user-inputted string `text` """
        ...

    def teleport(self, text: str) -> None:
        """ Return call for the /tp command on the user-inputted string `text` """
        ...

    def enchant(self, text: str) -> None:
        """ Return call for the /enchant command on the user-inputted string `text` """
        ...

    def experience(self, text: str) -> None:
        """ Return call for the /experience command on the user-inputted string `text` """
        ...
