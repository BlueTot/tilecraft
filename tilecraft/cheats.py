from typing import Optional

from tilecraft.notifications import Notifications

from .items import ITEM_TYPES, Enchantment, Item
from .inventory import Inventory
from .player_info import Experience


def print_cheats(screen: Notifications, name: str) -> None:
    """ Print Item List """
    screen.print("CODE   ITEM NAME")
    screen.print('-' * 25)
    for i in range(len(name)):
        screen.print((str(i) + ' ' * (7 - len(str(i))) + str(name[i])))


def give(screen: Notifications, item_id: str) -> Optional[Item]:
    """ /give command """
    item_id = item_id.replace(' ', '') #REMOVE WHITESPACES
    # CALCULATE CODE AND AMOUNT
    if ',' in item_id and item_id[-1] != ',':
        comma = item_id.index(',')
        code = item_id[0:comma]
        amount = item_id[comma + 1:len(item_id)]
    else:
        code = item_id
        amount = 1
    try:
        code = int(code)
        amount = int(amount)
        length = len(list(ITEM_TYPES.keys())) - 1
        if 0 <= code <= length:
            return Item.new(list(ITEM_TYPES.keys())[code], amount)
        else:
            screen.print(f"Please enter a number between 0 and {length}.")
            return None
    except ValueError:
        screen.print("Invalid Input")
        return None


def teleport(screen: Notifications, internalX: float, internalY: float, coords) -> tuple[float, float]:
    """ /teleport command """
    if ',' in coords:
        try:
            x = coords[0:coords.index(',')]
            y = coords[coords.index(',') + 1:]
            x = int(x)
            y = int(y)
            internalX = x
            internalY = y
        except ValueError:
            screen.print("Invalid input")
    else:
        screen.print("Invalid input")
    return internalX, internalY


def enchant(screen: Notifications, inventory: Inventory, enchantment: str) -> Optional[Item]:
    """ /enchant command """
    if inventory.hotbar_item is not None:
        enchantment = enchantment.replace(' ', '') #remove whitespaces
        if ',' in enchantment and enchantment[-1] != ',':
            comma = enchantment.index(',')
            name = enchantment[0:comma]
            lvl = enchantment[comma + 1:len(enchantment)]
            try:
                lvl = int(lvl)
                if name == "protection" or name == "efficiency" or name == "unbreaking":
                    return inventory.hotbar_item.add_enchantment(Enchantment(name.capitalize(), lvl))
            except ValueError:
                screen.print("Invalid Input")
    else:
        screen.print("No item in selected hotbar slot")
    return None


def experience(screen: Notifications, exp: Experience, level: str) -> None:
    """ /experience command """
    try:
        level = int(level)
        if level > 0:
            exp.add_points(level)
    except ValueError:
        screen.print("Invalid Input")
