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
        self.__x = 0
        self.__y = 570
        self.__input_line = 0
        self.__print_list = []
        self.__is_typing = False
        self.__typing_text = ''
        self.__position = 0
        self.__foretext = ''
        self.__timer = 0

        self.__command_handler = command_handler


    @property
    def is_typing(self) -> bool:
        """ Returns true if the console is in typing mode """
        return self.__is_typing


    def handle_event(self, event: pygame.event.Event) -> bool:
        """
            Handles an event from the user, returning True if event handled
        """

        if not self.__is_typing:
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
        if not self.__is_typing:
            return

        keys = pygame.key.get_pressed()
        if keys[pygame.K_UP]: # scroll up
            self.__scroll_up()
        elif keys[pygame.K_DOWN]: # scroll down
            self.__scroll_down()


    def __scroll_up(self) -> None:
        """ Scroll up the console's log """
        if self.__position < len(self.__print_list) - 15:
            self.__position += 1


    def __scroll_down(self) -> None:
        """ Scroll down the console's log """
        if self.__position > 0:
            self.__position -= 1


    def __start_typing(self, text) -> None:
        """ Start typing to the current line """
        self.__input_line = 15
        self.__is_typing = True
        self.__foretext = text
        self.__timer = 0


    def __type(self, char) -> None:
        """ Type a character `char` to the current line """
        self.__typing_text += char


    def __stop_typing(self) -> None:
        """ Stop typing to the current line, and run the command if needed """
        self.__input_line = 0
        self.__is_typing = False
        length = len(list(ITEM_TYPES.keys())) - 1

        if self.__foretext == f'Item ID (0 - {length}): ':
            self.__command_handler.give(self.__typing_text)
            self.__foretext = ''

        elif self.__foretext == 'Coordinates (X,Y): ':
            self.__command_handler.teleport(self.__typing_text)
            self.__foretext = ''

        elif self.__foretext == "Enchantment (Name, Lvl): ":
            self.__command_handler.enchant(self.__typing_text)
            self.__foretext = ''

        elif self.__foretext == "Experience Level: ":
            self.__command_handler.experience(self.__typing_text)
            self.__foretext = ''

        else:
            self.__text_validate()

        self.__typing_text = ''
        self.__position = 0


    def __delete(self) -> None:
        """ Delete a character from the current line """
        self.__typing_text = self.__typing_text[0:-1]


    def __text_validate(self) -> None:
        """ Validate the current request and handle the command """
        if len(self.__typing_text) != 0:
            if self.__typing_text[0] == '/':
                self.__typing_text = self.__typing_text.replace(' ', '')  # REMOVE WHITESPACES
                if ',' in self.__typing_text and self.__typing_text[-1] != ',':
                    comma = self.__typing_text.index(',')
                    number = self.__typing_text[comma + 1:len(self.__typing_text)]
                    self.__typing_text = self.__typing_text[0: comma]
                    try:
                        number = int(number)
                        self.__handle_command_request(number)
                    except ValueError:
                        self.print("Invalid integer")
                else:
                    self.__handle_command_request(1)
            # Regular text message
            else:
                self.print(f"<Player> {self.__typing_text}")


    def __handle_command_request(self, times: int) -> None:
        """ Handles a request from the backend commands() function """
        request = self.__command_handler.handle(times, self.__typing_text)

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
        self.__timer = 0
        self.__print_list.append(text)


    def render(self, surface: pygame.Surface, context: Context) -> None:
        """ Renders the console to the surface """

        if self.__timer == 600:
            return

        if len(self.__print_list) <= 16:
            screen_list = self.__print_list[:]
            height = len(self.__print_list) * 15 + self.__input_line
        else:
            if self.__position == 0:
                screen_list = self.__print_list[-16 - self.__position:]
                height = 16 * 15 + self.__input_line
            else:
                screen_list = self.__print_list[-16 - self.__position: 0 - self.__position]
                height = 16 * 15 + self.__input_line

        screen_list.reverse()
        width = 375
        x = self.__x
        y = self.__y - height
        background = pygame.Surface((width, height))
        background.fill((125, 125, 125))
        background.set_alpha(200)
        surface.blit(background, (x, y))

        font = pygame.font.Font(str(ASSETS_DIR / "monofur/monof55.ttf"), 18)
        for i in range(len(screen_list)):
            surface.blit(font.render(screen_list[i], False, (255, 255, 255)), (x, y + height - (i + 1) * 15 - self.__input_line))
        surface.blit(font.render(self.__foretext + self.__typing_text, True, (255, 255, 255)), (x, y + height - 15))

        self.__timer += 1
