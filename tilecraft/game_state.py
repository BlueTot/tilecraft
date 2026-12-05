from __future__ import annotations

import math
from dataclasses import dataclass, field

import pygame

from tilecraft import ASSETS_DIR
from tilecraft.command_handler import CommandHandler
from .cheats import give, enchant, teleport, experience
from .constants import RandomNumberGenerator
from .items import ITEM_TYPES
from .notifications import InputRequest, NotificationsBuffer
from .player import Player
from .world import TilecraftWorld


class SpeedrunTimer:
    """
        Timer to log how long the user has been playing
    """

    def __init__(self, load_val: str):
        self.font = pygame.font.Font(str(ASSETS_DIR / "monofur/monof55.ttf"), 25)
        self.enabled = (load_val in ("Music Player", "God Gear"))
        self.running = True 
        self.latest_time_string = ""

    def render(self, display: pygame.Surface, play_time_seconds: float) -> None:
        """
            Render the speedrun timer to the display
            If not enabled, it will not render
        """

        if not self.enabled:
            return

        if self.running:
            if play_time_seconds // 3600 >= 10:  # HOURS 2 digits
                hour_time = str(int(play_time_seconds // 3600))
            else:  # HOURS 1 digit
                hour_time = f"0{int(play_time_seconds // 3600)}"
            if play_time_seconds // 60 >= 10:  # MINUTES 2 digits
                minute_time = str(int(play_time_seconds // 60))
            else:  # MINUTES 1 digit
                minute_time = f"0{int(play_time_seconds // 60)}"
            if play_time_seconds % 60 >= 10:  # SECONDS 2 digits
                second_time = str(round(play_time_seconds % 60))
            else:  # SECONDS 1 digit
                second_time = f"0{round(play_time_seconds % 60)}"
            millisecond_time = (round(play_time_seconds, 3) - math.floor(play_time_seconds)) * 1000  # Milliseconds
            if millisecond_time >= 100:  # 3 digits
                millisecond_time = str(int(millisecond_time))
            elif millisecond_time >= 10:  # 2 digits
                millisecond_time = f"0{int(millisecond_time)}"
            else:  # 1 digit
                millisecond_time = f"00{int(millisecond_time)}"
            self.latest_time_string = hour_time + ":" + minute_time + ":" + second_time + '.' + millisecond_time  # Current in-game time

        display.blit(
            self.font.render( self.latest_time_string, True, (0, 0, 0), (255, 255, 255)), 
            (504 - (13 * len(self.latest_time_string)), 0)
        ) #Render Speedrun Timer


class Screen:
    def __init__(self, game_state: GameState, command_handler: CommandHandler):
        self.x = 0
        self.y = 570
        self.input_line = 0
        self.print_list = []
        self.isTyping = False
        self.typingText = ''
        self.position = 0
        self.foretext = ''
        self.timer = 0

        self.game_state = game_state 
        self.command_handler = command_handler

    def scroll_up(self) -> None:
        if self.position < len(self.print_list) - 15:
            self.position += 1

    def scroll_down(self) -> None:
        if self.position > 0:
            self.position -= 1

    def start_typing(self, text) -> None:
        self.input_line = 15
        self.isTyping = True
        self.foretext = text
        self.timer = 0

    def type(self, char) -> None:
        self.typingText += char

    def stop_typing(self) -> None:
        self.input_line = 0
        self.isTyping = False
        length = len(list(ITEM_TYPES.keys())) - 1
        if self.foretext == f'Item ID (0 - {length}): ':
            self.game_state.player.inventory.add(give(self, self.typingText))
            self.foretext = ''
        elif self.foretext == 'Coordinates (X,Y): ':
            self.game_state.player.x, self.game_state.player.y = teleport(self, self.game_state.player.x, self.game_state.player.y, self.typingText)
            self.foretext = ''
        elif self.foretext == "Enchantment (Name, Lvl): ":
            item = enchant(self, self.game_state.player.inventory, self.typingText)
            if item is not None:
                self.game_state.player.inventory.hotbar_item = item
            self.foretext = ''
        elif self.foretext == "Experience Level: ":
            experience(self, self.game_state.player.experience, self.typingText)
            self.foretext = ''
        else:
            self.text_validate()
        self.typingText = ''
        self.position = 0

    def delete(self) -> None:
        self.typingText = self.typingText[0:-1]

    def text_validate(self) -> None:
        if len(self.typingText) != 0:
            if self.typingText[0] == '/':
                self.typingText = self.typingText.replace(' ', '')  # REMOVE WHITESPACES
                if ',' in self.typingText and self.typingText[-1] != ',':
                    comma = self.typingText.index(',')
                    number = self.typingText[comma + 1:len(self.typingText)]
                    self.typingText = self.typingText[0: comma]
                    try:
                        number = int(number)
                        self.__handle_command_request(number)
                    except ValueError:
                        self.print("Invalid integer")
                else:
                    self.__handle_command_request(1)
            # Regular text message
            else:
                self.print(f"<Player> {self.typingText}")

    def __handle_command_request(self, times: int) -> None:
        """ Handles a request from the backend commands() function """
        request = self.command_handler.handle(times, self.typingText)

        if request is InputRequest.GIVE_ITEM:
            length = len(list(ITEM_TYPES.keys())) - 1
            self.start_typing(f"Item ID (0 - {length}): ")
            return

        if request is InputRequest.TELEPORT:
            self.start_typing("Coordinates (X,Y): ")
            return

        if request is InputRequest.ENCHANT:
            self.start_typing("Enchantment (Name, Lvl): ")
            return

        if request is InputRequest.EXPERIENCE:
            self.start_typing("Experience Level: ")
            return

    def print(self, text: str) -> None:
        self.timer = 0
        self.print_list.append(text)

    def render(self, display: pygame.Surface) -> None:
        if self.timer == 600:
            return

        if len(self.print_list) <= 16:
            screen_list = self.print_list[:]
            height = len(self.print_list) * 15 + self.input_line
        else:
            if self.position == 0:
                screen_list = self.print_list[-16 - self.position:]
                height = 16 * 15 + self.input_line
            else:
                screen_list = self.print_list[-16 - self.position: 0 - self.position]
                height = 16 * 15 + self.input_line

        screen_list.reverse()
        width = 375
        x = self.x
        y = self.y - height
        surface = pygame.Surface((width, height))
        surface.fill((125, 125, 125))
        surface.set_alpha(200)
        display.blit(surface, (x, y))

        font = pygame.font.Font(str(ASSETS_DIR / "monofur/monof55.ttf"), 18)
        for i in range(len(screen_list)):
            display.blit(font.render(screen_list[i], False, (255, 255, 255)), (x, y + height - (i + 1) * 15 - self.input_line))
        display.blit(font.render(self.foretext + self.typingText, True, (255, 255, 255)), (x, y + height - 15))

        self.timer += 1


@dataclass
class GameState:
    """
        Struct containing all game state fields
    """
    screen: Screen
    player: Player
    world: TilecraftWorld
    timer: SpeedrunTimer
    rng: RandomNumberGenerator
    seed: int
    background: tuple[int, int, int]
    load: str
    start_ticks: int
    play_time_seconds: float
    debug_mode: bool
    notifications: NotificationsBuffer = field(default_factory=NotificationsBuffer)
