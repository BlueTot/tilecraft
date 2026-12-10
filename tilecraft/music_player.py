from typing import Protocol


class MusicPlayer(Protocol):
    def play(self, track: str) -> None:
        """Play a music track given its path relative to the assets directory."""
        ...
