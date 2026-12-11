import pygame

from tilecraft import ASSETS_DIR
from tilecraft.command_handler import CommandHandler
from tilecraft.constants import Context
from tilecraft.items import ITEM_TYPES
from tilecraft.notifications import InputRequest
from tilecraft.ui.widget import Widget


class Console(Widget):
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


    def handle_event(self, event: pygame.event.Event) -> bool:
        """
            Handles an event from the user, returning True if event handled
        """

        if not self.isTyping:
            if event.type == pygame.KEYDOWN and event.key == pygame.K_t:
                self.__start_typing("")
                return True
            return False

        else:
            if event.type != pygame.KEYDOWN:
                return False

            match event.key:
                case pygame.K_SPACE:
                    self.__type(" ")
                    return True
                case pygame.K_RETURN:
                    self.__stop_typing()
                    return True
                case pygame.K_BACKSPACE:
                    self.__delete()
                    return True
                case _:
                    char = str(pygame.key.name(event.key)) #Get Key name
                    if len(char) == 1: #Check to prevent non-alphabetical and non-number keys
                        self.__type(char)
                        return True

            return False


    def update(self, fps: float) -> None:
        """ Handle screen up/down arrow movements """
        if not self.isTyping:
            return

        keys = pygame.key.get_pressed()
        if keys[pygame.K_UP]: # scroll up
            self.__scroll_up()
        elif keys[pygame.K_DOWN]: # scroll down
            self.__scroll_down()


    def __scroll_up(self) -> None:
        """ Scroll up the console's log """
        if self.position < len(self.print_list) - 15:
            self.position += 1


    def __scroll_down(self) -> None:
        """ Scroll down the console's log """
        if self.position > 0:
            self.position -= 1


    def __start_typing(self, text) -> None:
        """ Start typing to the current line """
        self.input_line = 15
        self.isTyping = True
        self.foretext = text
        self.timer = 0


    def __type(self, char) -> None:
        """ Type a character `char` to the current line """
        self.typingText += char


    def __stop_typing(self) -> None:
        """ Stop typing to the current line, and run the command if needed """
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
            self.__text_validate()

        self.typingText = ''
        self.position = 0


    def __delete(self) -> None:
        """ Delete a character from the current line """
        self.typingText = self.typingText[0:-1]


    def __text_validate(self) -> None:
        """ Validate the current request and handle the command """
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
            self.__start_typing(f"Item ID (0 - {length}): ")
            return

        if request is InputRequest.TELEPORT:
            self.__start_typing("Coordinates (X,Y): ")
            return

        if request is InputRequest.ENCHANT:
            self.__start_typing("Enchantment (Name, Lvl): ")
            return

        if request is InputRequest.EXPERIENCE:
            self.__start_typing("Experience Level: ")
            return


    def print(self, text: str) -> None:
        """ Appends `text` to the log """
        self.timer = 0
        self.print_list.append(text)


    def render(self, surface: pygame.Surface, context: Context) -> None:
        """ Renders the console to the surface """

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
        background = pygame.Surface((width, height))
        background.fill((125, 125, 125))
        background.set_alpha(200)
        surface.blit(background, (x, y))

        font = pygame.font.Font(str(ASSETS_DIR / "monofur/monof55.ttf"), 18)
        for i in range(len(screen_list)):
            surface.blit(font.render(screen_list[i], False, (255, 255, 255)), (x, y + height - (i + 1) * 15 - self.input_line))
        surface.blit(font.render(self.foretext + self.typingText, True, (255, 255, 255)), (x, y + height - 15))

        self.timer += 1
