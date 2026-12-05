from typing import Optional

import pygame

from tilecraft import ASSETS_DIR
from tilecraft.cheats import print_cheats, give, teleport, enchant, experience
from tilecraft.notifications import Notifications, InputRequest
from tilecraft.game_state import GameState
from tilecraft.items import Item, ITEM_TYPES
from tilecraft.world import TilecraftWorld


class Commands:
    """
        Handles all command line calls from the user, implements CommandHandler.
    """
    def __init__(self, game_state: GameState, notifications: Notifications) -> None:
        self.game_state = game_state
        self.notifications = notifications


    def handle(self, times: int, text: str) -> Optional[InputRequest]:
        """
            Legcay commands and cheat commands to play the game
            This is to be gradually deprecated in favour of new game mechanics
        """

        if times < 1 or times > 16:
            self.notifications.print("ERROR: Invalid Integer")
            return None

        for _ in range(times):

            # Loot Village Hay
            if text == "/lootvillagehay":
                if self.game_state.player.dimension != "Overworld":
                    self.notifications.print("You are not in the overworld")
                    return None
                if self.game_state.player.inventory.hotbar_item is None:
                    self.notifications.print("Require Stone Hoe")
                    return None
                if self.game_state.player.inventory.hotbar_item.name != "Stone Hoe":
                    self.notifications.print("Require Stone Hoe")
                    return None
                for j in range(len(self.game_state.world.bound_village)):
                    if (self.game_state.world.bound_village[j][0][0] < self.game_state.player.x < self.game_state.world.bound_village[j][0][2]) and (
                            self.game_state.world.bound_village[j][1][0] < self.game_state.player.y < self.game_state.world.bound_village[j][1][2]):
                        hay = self.game_state.rng.next_random(25, 45)
                        self.game_state.player.inventory.add(Item.new("Hay Bale", hay))
                        self.notifications.print("+" + str(hay) + " Hay Bale")
                        actualX = self.game_state.world.bound_village[j][0][1]
                        actualY = self.game_state.world.bound_village[j][1][1]
                        self.game_state.world.empty_vil1.append([actualX, actualY])
                        self.game_state.world.bound_village.remove(self.game_state.world.bound_village[j])
                        try_set_empty_village(self.game_state.world, actualX, actualY)
                        return None
                else:
                    self.notifications.print("You are not at a village")

            # Loot Village Beds
            elif text == "/lootvillagebeds":
                if self.game_state.player.dimension != "Overworld":
                    self.notifications.print("You are not in the overworld")
                    return None
                for j in range(len(self.game_state.world.bound_village2)):
                    if (self.game_state.world.bound_village2[j][0][0] < self.game_state.player.x < self.game_state.world.bound_village2[j][0][2]) and (
                            self.game_state.world.bound_village2[j][1][0] < self.game_state.player.y < self.game_state.world.bound_village2[j][1][2]):
                        beds = self.game_state.rng.next_random(2, 7)
                        self.game_state.player.inventory.add(Item.new("Bed", beds))
                        self.notifications.print("+" + str(beds) + " Beds")
                        actualX = self.game_state.world.bound_village2[j][0][1]
                        actualY = self.game_state.world.bound_village2[j][1][1]
                        self.game_state.world.empty_vil2.append([actualX, actualY])
                        self.game_state.world.bound_village2.remove(self.game_state.world.bound_village2[j])
                        try_set_empty_village(self.game_state.world, actualX, actualY)
                        return None
                else:
                    self.notifications.print("You are not at a village")

            # Loot Village Blacksmith
            elif text == "/lootvillageblacksmith":
                if self.game_state.player.dimension != "Overworld":
                    self.notifications.print("You are not in the overworld")
                    return None
                for j in range(len(self.game_state.world.bound_village3)):
                    if (self.game_state.world.bound_village3[j][0][0] < self.game_state.player.x < self.game_state.world.bound_village3[j][0][2]) and (self.game_state.world.bound_village3[j][1][0] < self.game_state.player.y < self.game_state.world.bound_village3[j][1][2]):

                        # GENERATE IRON VALUES
                        for k in range(5):
                            if k == 1 or k == 2 or k == 3:
                                bool_blacksmith_iron = True
                                break
                            else:
                                bool_blacksmith_iron = False
                        if bool_blacksmith_iron:
                            blacksmith_iron = self.game_state.rng.next_random(1, 7)
                        else:
                            blacksmith_iron = 0

                        # GENERATE DIAMOND VALUES
                        for k in range(10):
                            if k == 1 or k == 2 or k == 3 or k == 4:
                                bool_blacksmith_diamond = True
                                break
                            else:
                                bool_blacksmith_diamond = False
                        if bool_blacksmith_diamond:
                            blacksmith_diamond = self.game_state.rng.next_random(1, 5)
                        else:
                            blacksmith_diamond = 0

                        # GENERATE BREAD VALUES
                        for k in range(3):
                            if k == 1 or k == 2:
                                bool_blacksmith_bread = True
                                break
                            else:
                                bool_blacksmith_bread = False
                        if bool_blacksmith_bread:
                            blacksmith_bread = self.game_state.rng.next_random(1, 14)
                        else:
                            blacksmith_bread = 0

                        # UPDATE AND PRINT INVENTORY VALUES
                        if blacksmith_iron > 0:
                            self.notifications.print(f"+{blacksmith_iron} Iron Ingot")
                            self.game_state.player.inventory.add(Item.new("Iron Ingot", blacksmith_iron))
                        if blacksmith_diamond > 0:
                            self.notifications.print(f"+{blacksmith_diamond} Diamond")
                            self.game_state.player.inventory.add(Item.new("Diamond", blacksmith_diamond))
                        if blacksmith_bread > 0:
                            self.notifications.print(f"+{blacksmith_bread} Bread")
                            self.game_state.player.inventory.add(Item.new("Bread", blacksmith_bread))

                        actualX = self.game_state.world.bound_village3[j][0][1]
                        actualY = self.game_state.world.bound_village3[j][1][1]
                        self.game_state.world.empty_vil3.append([actualX, actualY])
                        self.game_state.world.bound_village3.remove(self.game_state.world.bound_village3[j])
                        try_set_empty_village(self.game_state.world, actualX, actualY)
                        return None
                else:
                    self.notifications.print("You are not at a village")

            # Loot Village Library
            elif text == "/lootvillagelibrary":
                if self.game_state.player.dimension != "Overworld":
                    self.notifications.print("You are not in the overworld")
                    return None
                for j in range(len(self.game_state.world.bound_village4)):
                    if (self.game_state.world.bound_village4[j][0][0] < self.game_state.player.x < self.game_state.world.bound_village4[j][0][2]) and (self.game_state.world.bound_village4[j][1][0] < self.game_state.player.y < self.game_state.world.bound_village4[j][1][2]):
                        library_bookshelf = self.game_state.rng.next_random(1, 3)
                        library_books = self.game_state.rng.next_random(7, 14)
                        self.notifications.print(f"+{library_bookshelf} Bookshelf")
                        self.notifications.print(f"+{library_books} Books")
                        self.game_state.player.inventory.add(Item.new("Bookshelf", library_bookshelf))
                        self.game_state.player.inventory.add(Item.new("Book", library_books))
                        actualX = self.game_state.world.bound_village4[j][0][1]
                        actualY = self.game_state.world.bound_village4[j][1][1]
                        self.game_state.world.empty_vil4.append([actualX, actualY])
                        self.game_state.world.bound_village4.remove(self.game_state.world.bound_village4[j])
                        try_set_empty_village(self.game_state.world, actualX, actualY)
                        return None
                else:
                    self.notifications.print("You are not at a village")

            # Enter Nether Dimension
            elif text == "/dimensionnether":
                for j in range(len(self.game_state.world.bound_overworld_portal)):
                    if (self.game_state.world.bound_overworld_portal[j][0][0] < self.game_state.player.x < self.game_state.world.bound_overworld_portal[j][0][2]) and (
                            self.game_state.world.bound_overworld_portal[j][1][0] < self.game_state.player.y < self.game_state.world.bound_overworld_portal[j][1][2]) and self.game_state.player.dimension == 'Overworld':
                        self.game_state.player.dimension = 'Nether'
                        self.notifications.print("Entering Nether Dimension...")
                        actualX = self.game_state.world.bound_overworld_portal[j][0][1]
                        actualY = self.game_state.world.bound_overworld_portal[j][1][1]
                        self.game_state.background = (255, 153, 153)
                        self.game_state.player.x /= 8
                        self.game_state.player.y /= 8
                        self.game_state.world.generateNether(self.game_state.player.x, self.game_state.player.y)
                        if actualX / 8 not in self.game_state.world.nether_portal or actualY / 8 not in self.game_state.world.nether_portal:
                            # Generating Nether Portal coordinates (IN NETHER) and bounding box
                            self.game_state.world.nether_portal.append([actualX / 8, actualY / 8])
                            self.game_state.world.bound_nether_portal.append([
                                [actualX / 8 - 10 / 16, actualX / 8, actualX / 8 + 10 / 16],
                                [actualY / 8 - 10 / 16, actualY / 8, actualY / 8 + 10 / 16]
                            ])
                        return None
                else:
                    self.notifications.print("You are not at a nether portal")

            # Enter Overworld Dimension
            elif text == "/dimensionoverworld":
                if self.game_state.player.dimension != 'Nether':
                    self.notifications.print("You are already in the overworld")
                    return None
                for j in range(len(self.game_state.world.bound_nether_portal)):
                    if (self.game_state.world.bound_nether_portal[j][0][0] < self.game_state.player.x < self.game_state.world.bound_nether_portal[j][0][2]) and (
                            self.game_state.world.bound_nether_portal[j][1][0] < self.game_state.player.y < self.game_state.world.bound_nether_portal[j][1][2]):
                        self.game_state.player.dimension = 'Overworld'
                        self.notifications.print("Entering Overworld Dimension...")
                        actualX = self.game_state.world.bound_nether_portal[j][0][1]
                        actualY = self.game_state.world.bound_nether_portal[j][1][1]
                        self.game_state.background = (255, 255, 255)
                        self.game_state.player.x *= 8
                        self.game_state.player.y *= 8
                        return None
                else:
                    self.notifications.print("You are not at a nether portal")

            # Loot Bastion
            elif text == "/lootbastion":
                if self.game_state.player.dimension != 'Nether':
                    self.notifications.print("You are not in the nether")
                    return None
                for j in range(len(self.game_state.world.bound_bastion)):
                    if (self.game_state.world.bound_bastion[j][0][0] < self.game_state.player.x < self.game_state.world.bound_bastion[j][0][2]) and (
                            self.game_state.world.bound_bastion[j][1][0] < self.game_state.player.y < self.game_state.world.bound_bastion[j][1][2]):
                        self.game_state.player.inventory.add(Item.new("Pigstep Disc", 1))
                        self.notifications.print("+1 Pigstep Disc")
                        actualX = self.game_state.world.bound_bastion[j][0][1]
                        actualY = self.game_state.world.bound_bastion[j][1][1]
                        self.game_state.world.empty_bastion.append([actualX, actualY])
                        self.game_state.world.bound_bastion.remove(self.game_state.world.bound_bastion[j])
                        break
                else:
                    self.notifications.print("You are not at a bastion.")

            # Play Pigstep Music Disc
            elif text == "/playpigstep":

                # Declare Variables
                pigstep_disc_bool = False
                jukebox_bool = False

                for i in self.game_state.player.inventory.items:
                    if i is not None:
                        if i.name == "Pigstep Disc":  # Pigstep Disc
                            pigstep_disc_bool = True
                            break
                for i in self.game_state.player.inventory.items:
                    if i is not None:
                        if i.name == "Jukebox":  # Jukebox
                            jukebox_bool = True
                            break

                if pigstep_disc_bool and jukebox_bool:  # Play Pigstep
                    pygame.mixer.init()
                    pygame.mixer.music.load(str(ASSETS_DIR / "pigstep.mp3"))
                    pygame.mixer.music.set_volume(10)
                    pygame.mixer.music.play()
                    unlocked = self.game_state.player.advancements_manager.check_music_player()
                    if unlocked:
                        self.notifications.print("Advancement unlocked: Music Player")
                        self.game_state.timer.running = False
                else:
                    self.notifications.print("Error: Not Enough Resources")

            # Loot Ruined Portal
            elif text == "/lootruinedportal":
                if self.game_state.player.dimension != "Overworld":
                    self.notifications.print("You are not in the overworld")
                    return None
                for j in range(len(self.game_state.world.bound_ruined_portal)):
                    if (self.game_state.world.bound_ruined_portal[j][0][0] < self.game_state.player.x < self.game_state.world.bound_ruined_portal[j][0][2]) and (
                            self.game_state.world.bound_ruined_portal[j][1][0] < self.game_state.player.y < self.game_state.world.bound_ruined_portal[j][1][2]):
                        R_iron_val = self.game_state.rng.next_random(2, 7)
                        R_flint_val = self.game_state.rng.next_random(1, 3)
                        R_golden_carrot_val = self.game_state.rng.next_random(0, 6)
                        R_golden_apple_val = self.game_state.rng.next_random(0, 2)
                        R_obsidian_val = self.game_state.rng.next_random(0, 3)
                        self.game_state.player.inventory.add(Item.new("Iron Ingot", R_iron_val))  # Add Iron Ingot
                        self.notifications.print(f"+{R_iron_val} Iron Ingot")
                        self.game_state.player.inventory.add(Item.new("Flint", R_flint_val))  # Add Flint
                        self.notifications.print(f"+{R_flint_val} Flint")
                        if R_golden_carrot_val > 0:  # Add Golden Carrot
                            self.notifications.print(f"+{R_golden_carrot_val} Golden Carrot")
                            self.game_state.player.inventory.add(Item.new("Golden Carrot", R_golden_carrot_val))
                        if R_golden_apple_val > 0:  # Add Golden Apple
                            self.notifications.print(f"+{R_golden_apple_val} Golden Apple")
                            self.game_state.player.inventory.add(Item.new("Golden Apple", R_golden_apple_val))
                        if R_obsidian_val > 0:  # Add Obsidian
                            self.notifications.print(f"+{R_obsidian_val} Obsidian")
                            self.game_state.player.inventory.add(Item.new("Obsidian", R_obsidian_val))
                        actualX = self.game_state.world.bound_ruined_portal[j][0][1]
                        actualY = self.game_state.world.bound_ruined_portal[j][1][1]
                        self.game_state.world.empty_ruined_portal1.append([actualX, actualY])
                        self.game_state.world.bound_ruined_portal.remove(self.game_state.world.bound_ruined_portal[j])
                        try_set_empty_ruined_portal(self.game_state.world, actualX, actualY)
                        break
                else:
                    self.notifications.print("You are not at a ruined portal")

            # Complete Ruined Portal
            elif text == "/portalcomplete":
                if self.game_state.player.dimension != "Overworld":
                    self.notifications.print("You are not in the overworld")
                    return None
                for j in range(len(self.game_state.world.bound_ruined_portal2)):
                    if (self.game_state.world.bound_ruined_portal2[j][0][0] < self.game_state.player.x < self.game_state.world.bound_ruined_portal2[j][0][2]) and (
                            self.game_state.world.bound_ruined_portal2[j][1][0] < self.game_state.player.y < self.game_state.world.bound_ruined_portal2[j][1][2]):
                        obsidian_num = 10 - self.game_state.world.obsidian_counts[
                            j]  # Set number of obsidian remaining to complete the portal (max. 5)
                        flint_and_steel_bool = False
                        obsidian_bool = False

                        for i in self.game_state.player.inventory.items:
                            if i is not None:
                                if i.name == 'Flint and Steel':  # Test for flint and steel
                                    flint_and_steel_bool = True
                                    break
                        if obsidian_num == 0:
                            obsidian_bool = True
                        for i in self.game_state.player.inventory.items:
                            if i is not None:
                                if i.name == "Obsidian" and i.number >= obsidian_num:  # Test for enough obsidian
                                    obsidian_index = self.game_state.player.inventory.items.index(i)
                                    obsidian_bool = True
                                    break

                        if flint_and_steel_bool and obsidian_bool:
                            if obsidian_num > 0:
                                self.game_state.player.inventory.items[obsidian_index] = self.game_state.player.inventory.items[obsidian_index].adjust_number(-obsidian_num)
                                self.notifications.print(f"-{obsidian_num} Obsidian")
                                self.notifications.print("Ruined Portal has been completed")
                            else:
                                self.notifications.print("Portal is already complete")
                            actualX = self.game_state.world.bound_ruined_portal2[j][0][1]
                            actualY = self.game_state.world.bound_ruined_portal2[j][1][1]
                            self.game_state.world.empty_ruined_portal2.append([actualX, actualY])
                            self.game_state.world.bound_ruined_portal2.remove(self.game_state.world.bound_ruined_portal2[j])
                            self.game_state.world.overworld_portal.append([actualX, actualY])
                            self.game_state.world.bound_overworld_portal.append([[actualX - 10 / 16, actualX, actualX + 10 / 16],
                                                            [actualY - 10 / 16, actualY, actualY + 10 / 16]])
                            try_set_empty_ruined_portal(self.game_state.world, actualX, actualY)
                            break
                        elif obsidian_bool and not flint_and_steel_bool:
                            self.notifications.print("Require Flint and Steel")
                            break
                        elif flint_and_steel_bool and not obsidian_bool:
                            self.notifications.print(f"Require {obsidian_num} Obsidian")
                            break
                        else:
                            self.notifications.print(f"Require {obsidian_num} Obsidian")
                            self.notifications.print("Require Flint and Steel")
                            break
                else:
                    self.notifications.print("You are not at a ruined portal")

            # cheats datapack - list items
            elif text == "/table":
                if self.game_state.load == "Cheats":
                    print_cheats(self.notifications, list(ITEM_TYPES.keys()))
                else:
                    self.notifications.print("REQUIRE CHEATS DATAPACK")

            # cheats datapack - give item
            elif text == "/give":
                if self.game_state.load == "Cheats":
                    return InputRequest.GIVE_ITEM
                self.notifications.print("REQUIRE CHEATS DATAPACK")

            # cheats datapack - teleport
            elif text == "/tp":
                if self.game_state.load == "Cheats":
                    return InputRequest.TELEPORT
                self.notifications.print("REQUIRE CHEATS DATAPACK")

            # cheats datapack - enchant an item
            elif text == "/enchant":
                if self.game_state.load == "Cheats":
                    return InputRequest.ENCHANT
                self.notifications.print("REQUIRE CHEATS DATAPACK")
            
            # cheats datapack - give player experience points
            elif text == "/experience":
                if self.game_state.load == "Cheats":
                    return InputRequest.EXPERIENCE
                self.notifications.print("REQUIRE CHEATS DATAPACK")

            # default case
            else:
                self.notifications.print("Invalid Function")

        return None


    def give(self, text: str) -> None:
        """ Return call for the /give command """
        item = give(self.notifications, text)
        self.game_state.player.inventory.add(item)


    def teleport(self, text: str) -> None:
        """ Return call for the /tp command """
        player = self.game_state.player
        player.x, player.y = teleport(self.notifications, player.x, player.y, text)

    def enchant(self, text: str) -> None:
        """ Return call for the /enchant command """
        item = enchant(self.notifications, self.game_state.player.inventory, text)
        if item is not None:
            self.game_state.player.inventory.hotbar_item = item


    def experience(self, text: str) -> None:
        """ Return call for the /experience command """
        experience(self.notifications, self.game_state.player.experience, text)


def try_set_empty_village(world: TilecraftWorld, actualX: int, actualY: int) -> None:
    """
        Try to mark a villge structure as empty
        actualX, actualY are the coordinates of the village
    """

    bool_empty_vil1 = False
    bool_empty_vil2 = False
    bool_empty_vil3 = False
    bool_empty_vil4 = False

    for i in range(len(world.empty_vil1)):
        if (actualX in world.empty_vil1[i]) and (actualY in world.empty_vil1[i]):
            bool_empty_vil1 = True
    for i in range(len(world.empty_vil2)):
        if (actualX in world.empty_vil2[i]) and (actualY in world.empty_vil2[i]):
            bool_empty_vil2 = True
    for i in range(len(world.empty_vil3)):
        if (actualX in world.empty_vil3[i]) and (actualY in world.empty_vil3[i]):
            bool_empty_vil3 = True
    for i in range(len(world.empty_vil4)):
        if (actualX in world.empty_vil4[i]) and (actualY in world.empty_vil4[i]):
            bool_empty_vil4 = True

    if bool_empty_vil1 and bool_empty_vil2 and bool_empty_vil3 and bool_empty_vil4:
        world.empty_vil_total.append([actualX, actualY])


def try_set_empty_ruined_portal(world: TilecraftWorld, actualX: int, actualY: int) -> None:
    """
        Try to mark a ruined portal structure as empty
        actualX, actualY are the coordinates of the ruined portal
    """

    bool_empty_ruined_portal1 = False
    bool_empty_ruined_portal2 = False
    for i in range(len(world.empty_ruined_portal1)):
        if (actualX in world.empty_ruined_portal1[i]) and (actualY in world.empty_ruined_portal1[i]):
            bool_empty_ruined_portal1 = True
    for i in range(len(world.empty_ruined_portal2)):
        if (actualX in world.empty_ruined_portal2[i]) and (actualY in world.empty_ruined_portal2[i]):
            bool_empty_ruined_portal2 = True
    if bool_empty_ruined_portal1 and bool_empty_ruined_portal2:
        world.empty_ruined_portal_total.append([actualX, actualY])
