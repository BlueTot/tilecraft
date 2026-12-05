import pygame

from tilecraft import ASSETS_DIR
from tilecraft.command_handler import CommandHandler
from tilecraft.items import ITEM_TYPES
from tilecraft.notifications import InputRequest


class Screen:
    """ 
        Text input/output widget to print notifications and take user input
    """

    def __init__(self, command_handler: CommandHandler):
        self.x = 0
        self.y = 570
        self.input_line = 0
        self.print_list = []
        self.isTyping = False
        self.typingText = ''
        self.position = 0
        self.foretext = ''
        self.timer = 0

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
            self.command_handler.give(self.typingText)
            self.foretext = ''

        elif self.foretext == 'Coordinates (X,Y): ':
            self.command_handler.teleport(self.typingText)
            self.foretext = ''

        elif self.foretext == "Enchantment (Name, Lvl): ":
            self.command_handler.enchant(self.typingText)
            self.foretext = ''

        elif self.foretext == "Experience Level: ":
            self.command_handler.experience(self.typingText)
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