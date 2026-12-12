from typing import Optional
from unittest.mock import Mock, call, create_autospec

import pytest

from tilecraft.advancements import AdvancementsManager
from tilecraft.commands import Commands
from tilecraft.constants import RandomNumberGenerator
from tilecraft.game_state import GameState, SpeedrunTimer
from tilecraft.inventory import Inventory
from tilecraft.items import ITEM_TYPES, Enchantment, Item
from tilecraft.music_player import MusicPlayer
from tilecraft.notifications import InputRequest, NotificationsBuffer
from tilecraft.player import Player
from tilecraft.player_info import Experience
from tilecraft.world import TilecraftWorld


##################################
#         TEST HELPERS           #
##################################


def mock_world() -> Mock:
    """ Create an empty world with mutable structure lists and mocked terrain generation. """
    world = create_autospec(TilecraftWorld, instance=True)
    world.bound_village = []
    world.bound_village2 = []
    world.bound_village3 = []
    world.bound_village4 = []
    world.empty_vil1 = []
    world.empty_vil2 = []
    world.empty_vil3 = []
    world.empty_vil4 = []
    world.empty_vil_total = []
    world.bound_bastion = []
    world.empty_bastion = []
    world.bound_ruined_portal = []
    world.bound_ruined_portal2 = []
    world.obsidian_counts = []
    world.empty_ruined_portal1 = []
    world.empty_ruined_portal2 = []
    world.empty_ruined_portal_total = []
    world.overworld_portal = []
    world.bound_overworld_portal = []
    world.nether_portal = []
    world.bound_nether_portal = []
    return world


@pytest.fixture
def rng() -> Mock:
    """ Return the lower bound of each loot roll unless a test supplies specific rolls. """
    generator = create_autospec(RandomNumberGenerator, instance=True, spec_set=True)
    generator.next_random.side_effect = lambda start, stop: start
    return generator


@pytest.fixture
def commands(rng: Mock) -> Commands:
    """ Create a command handler with a fresh inventory, advancements and notification buffer. """
    player = Mock(
        spec=Player,
        dimension="Overworld",
        x=0,
        y=0,
        inventory=Inventory(),
        experience=Experience(),
        advancements_manager=AdvancementsManager(),
    )
    game_state = Mock(
        spec=GameState,
        player=player,
        world=mock_world(),
        rng=rng,
        timer=Mock(spec=SpeedrunTimer, running=True),
        background=(255, 255, 255),
        load="",
        notifications=NotificationsBuffer(),
    )
    music_player = create_autospec(MusicPlayer, instance=True, spec_set=True)
    return Commands(game_state, game_state.notifications, music_player)


def bounds(x: int, y: int, radius: float = 10 / 32) -> list[list[float]]:
    """ Create the two coordinate ranges used to locate a structure. """
    return [[x - radius, x, x + radius], [y - radius, y, y + radius]]


@pytest.fixture
def village(commands: Commands) -> TilecraftWorld:
    """ Place the player at a village with all four resources available. """
    state = commands.game_state
    state.player.x = 4
    state.player.y = 8
    world = state.world
    world.bound_village.append(bounds(4, 8))
    world.bound_village2.append(bounds(4, 8))
    world.bound_village3.append(bounds(4, 8))
    world.bound_village4.append(bounds(4, 8))
    return world


VILLAGE_COMMANDS = ["/lootvillagehay", "/lootvillagebeds", "/lootvillageblacksmith", "/lootvillagelibrary"]


@pytest.fixture
def ruined_portal(commands: Commands) -> TilecraftWorld:
    """ Place the player at an unlooted portal that needs three more obsidian. """
    state = commands.game_state
    state.player.x, state.player.y = 4, 8
    world = state.world
    world.bound_ruined_portal.append(bounds(4, 8))
    world.bound_ruined_portal2.append(bounds(4, 8))
    world.obsidian_counts.append(7)
    return world


#################################################
#             GENERAL COMMAND TESTS             #
#################################################


@pytest.mark.parametrize("times", [0, 17])
def test_handle_rejects_invalid_repeat_count(commands: Commands, times: int) -> None:
    """ Reject counts outside the allowed range before processing any command. """
    assert commands.handle(times, "/unknown") is None
    assert commands.game_state.notifications.drain() == ["ERROR: Invalid Integer"]


@pytest.mark.parametrize("times", [1, 16])
def test_handle_repeats_unknown_command(commands: Commands, times: int) -> None:
    """ Report an invalid function for every iteration at both valid limits. """
    assert commands.handle(times, "/unknown") is None
    assert commands.game_state.notifications.drain() == ["Invalid Function"] * times


#################################################
#             VILLAGE COMMAND TESTS             #
#################################################


def test_lootvillagehay_with_stone_hoe(commands: Commands, village: TilecraftWorld, rng: Mock) -> None:
    """ Test that looting hay awards the rolled quantity and only depletes the village's hay. """
    state = commands.game_state
    state.player.inventory.hotbar_item = Item.new("Stone Hoe", 1)
    rng.next_random.side_effect = [32]

    result = commands.handle(1, "/lootvillagehay")

    assert result is None
    rng.next_random.assert_called_once_with(25, 45)
    assert Item.new("Hay Bale", 32) in state.player.inventory.items
    assert state.notifications.drain() == ["+32 Hay Bale"]
    assert village.bound_village == []
    assert village.empty_vil1 == [[4, 8]]
    assert village.empty_vil_total == []


@pytest.mark.parametrize("held", [None, Item.new("Iron Pickaxe", 1)])
def test_lootvillagehay_requires_stone_hoe(commands: Commands, village: TilecraftWorld, rng: Mock, held: Optional[Item]) -> None:
    """ Require a selected Stone Hoe even if one is stored elsewhere. """
    state = commands.game_state
    state.player.inventory.add(Item.new("Stone Hoe", 1))
    state.player.inventory.hotbar_item = held

    commands.handle(1, "/lootvillagehay")

    assert state.notifications.drain() == ["Require Stone Hoe"]
    assert village.bound_village == [bounds(4, 8)]
    rng.next_random.assert_not_called()


def test_lootvillagebeds_awards_beds(commands: Commands, village: TilecraftWorld, rng: Mock) -> None:
    """ Award beds once and stop processing further repetitions on success. """
    rng.next_random.side_effect = [4]

    commands.handle(2, "/lootvillagebeds")

    rng.next_random.assert_called_once_with(2, 7)
    assert commands.game_state.player.inventory.items.count(Item.new("Bed", 1)) == 4
    assert commands.game_state.notifications.drain() == ["+4 Beds"]
    assert village.bound_village2 == []
    assert village.empty_vil2 == [[4, 8]]
    assert village.empty_vil_total == []


def test_lootvillageblacksmith_awards_loot(commands: Commands, village: TilecraftWorld, rng: Mock) -> None:
    """ Award the rolled iron, diamonds and bread from the matching blacksmith. """
    village.bound_village3.insert(0, bounds(20, 30))
    rng.next_random.side_effect = [5, 2, 9]

    commands.handle(1, "/lootvillageblacksmith")

    assert rng.next_random.call_args_list == [call(1, 7), call(1, 5), call(1, 14)]
    items = commands.game_state.player.inventory.items
    assert Item.new("Iron Ingot", 5) in items
    assert Item.new("Diamond", 2) in items
    assert Item.new("Bread", 9) in items
    assert commands.game_state.notifications.drain() == ["+5 Iron Ingot", "+2 Diamond", "+9 Bread"]
    assert village.bound_village3 == [bounds(20, 30)]
    assert village.empty_vil3 == [[4, 8]]
    assert village.empty_vil_total == []


def test_lootvillagelibrary_awards_books_and_bookshelves(commands: Commands, village: TilecraftWorld, rng: Mock) -> None:
    """ Award both library resources and deplete the library. """
    rng.next_random.side_effect = [2, 10]

    commands.handle(1, "/lootvillagelibrary")

    assert rng.next_random.call_args_list == [call(1, 3), call(7, 14)]
    items = commands.game_state.player.inventory.items
    assert Item.new("Bookshelf", 2) in items
    assert Item.new("Book", 10) in items
    assert commands.game_state.notifications.drain() == ["+2 Bookshelf", "+10 Books"]
    assert village.bound_village4 == []
    assert village.empty_vil4 == [[4, 8]]
    assert village.empty_vil_total == []


@pytest.mark.parametrize("command", VILLAGE_COMMANDS)
def test_lootvillage_requires_overworld(commands: Commands, village: TilecraftWorld, rng: Mock, command: str) -> None:
    """ Reject village looting in the Nether even at matching coordinates. """
    state = commands.game_state
    state.player.dimension = "Nether"
    state.player.inventory.hotbar_item = Item.new("Stone Hoe", 1)

    commands.handle(1, command)

    assert state.notifications.drain() == ["You are not in the overworld"]
    rng.next_random.assert_not_called()


@pytest.mark.parametrize("command", VILLAGE_COMMANDS)
def test_lootvillage_requires_nearby_village(commands: Commands, village: TilecraftWorld, rng: Mock, command: str) -> None:
    """ Reject players exactly on the village boundary. """
    state = commands.game_state
    state.player.x = 4 + 10 / 32
    state.player.inventory.hotbar_item = Item.new("Stone Hoe", 1)

    commands.handle(1, command)

    assert state.notifications.drain() == ["You are not at a village"]
    rng.next_random.assert_not_called()


@pytest.mark.parametrize("command", VILLAGE_COMMANDS)
def test_lootvillage_stops_repeating_when_not_at_village(
    commands: Commands, village: TilecraftWorld, rng: Mock, command: str
) -> None:
    """ Stop after the first failed attempt when the player is outside the village. """
    state = commands.game_state
    state.player.x = 5
    state.player.inventory.hotbar_item = Item.new("Stone Hoe", 1)
    items_before = list(state.player.inventory.items)

    commands.handle(3, command)

    assert state.notifications.drain() == ["You are not at a village"]
    assert list(state.player.inventory.items) == items_before
    rng.next_random.assert_not_called()


@pytest.mark.parametrize("last", VILLAGE_COMMANDS)
def test_lootvillage_marks_fully_looted_village_empty(commands: Commands, village: TilecraftWorld, last: str) -> None:
    """ Require all four resources from the same village, regardless of which is looted last. """
    commands.game_state.player.inventory.hotbar_item = Item.new("Stone Hoe", 1)
    village.empty_vil1.append([20, 30])
    village.empty_vil2.append([20, 30])
    village.empty_vil3.append([20, 30])
    village.empty_vil4.append([20, 30])

    for command in VILLAGE_COMMANDS:
        if command != last:
            commands.handle(1, command)

    assert village.empty_vil_total == []
    commands.handle(1, last)
    assert village.empty_vil_total == [[4, 8]]


#################################################
#             GO TO DIMENSION TESTS             #
#################################################


def test_dimensionnether_enters_nether(commands: Commands) -> None:
    """ Scale the player's position and create the return portal at the scaled portal centre. """
    state = commands.game_state
    state.player.x, state.player.y = 16.5, -24
    state.world.bound_overworld_portal.append(bounds(16, -24, 10 / 16))

    commands.handle(1, "/dimensionnether")

    assert state.player.dimension == "Nether"
    assert state.background == (255, 153, 153)
    assert (state.player.x, state.player.y) == (16.5 / 8, -3)
    state.world.generateNether.assert_called_once_with(16.5 / 8, -3)
    assert state.world.nether_portal == [[2, -3]]
    assert state.world.bound_nether_portal == [bounds(2, -3, 10 / 16)]
    assert state.notifications.drain() == ["Entering Nether Dimension..."]


def test_dimensionnether_reuses_existing_portal(commands: Commands) -> None:
    """ Re-entering through the same portal should reuse the Nether portal and its bounds. """
    state = commands.game_state
    state.player.x, state.player.y = 16, -24
    state.world.bound_overworld_portal.append(bounds(16, -24, 10 / 16))

    commands.handle(1, "/dimensionnether")
    assert state.player.dimension == "Nether"
    commands.handle(1, "/dimensionoverworld")
    assert state.player.dimension == "Overworld"

    commands.handle(1, "/dimensionnether")

    assert state.player.dimension == "Nether"
    assert state.world.nether_portal == [[2, -3]]
    assert state.world.bound_nether_portal == [bounds(2, -3, 10 / 16)]


def test_dimensionoverworld_enters_overworld(commands: Commands) -> None:
    """ Restore Overworld coordinates and background when leaving the Nether. """
    state = commands.game_state
    state.player.dimension = "Nether"
    state.background = (255, 153, 153)
    state.player.x, state.player.y = 2, -3
    state.world.bound_nether_portal.append(bounds(2, -3, 10 / 16))

    commands.handle(1, "/dimensionoverworld")

    assert state.player.dimension == "Overworld"
    assert state.background == (255, 255, 255)
    assert (state.player.x, state.player.y) == (16, -24)
    assert state.notifications.drain() == ["Entering Overworld Dimension..."]


@pytest.mark.parametrize(("command", "dimension"), [
    ("/dimensionnether", "Overworld"),
    ("/dimensionoverworld", "Nether"),
])
def test_dimension_change_requires_nearby_portal(commands: Commands, command: str, dimension: str) -> None:
    """
        Prevent travel when the player stands on the portal boundary, and error message
        only is sent once to the notifications buffer if repeated more than 1 time
    """
    state = commands.game_state
    state.player.dimension = dimension
    state.player.x, state.player.y = 3, 4 + 10 / 16
    state.world.bound_overworld_portal.append(bounds(3, 4, 10 / 16))
    state.world.bound_nether_portal.append(bounds(3, 4, 10 / 16))

    commands.handle(3, command)

    assert state.notifications.drain() == ["You are not at a nether portal"]
    assert state.player.dimension == dimension
    assert (state.player.x, state.player.y) == (3, 4 + 10 / 16)
    state.world.generateNether.assert_not_called()


@pytest.mark.parametrize(("command", "dimension", "message"), [
    ("/dimensionnether", "Nether", "You are already in the nether"),
    ("/dimensionoverworld", "Overworld", "You are already in the overworld"),
])
def test_dimension_change_requires_correct_dimension(commands: Commands, command: str, dimension: str, message: str) -> None:
    """ Reject travel to the current dimension even at matching portal coordinates. """
    state = commands.game_state
    state.player.dimension = dimension
    state.world.bound_overworld_portal.append(bounds(0, 0, 10 / 16))
    state.world.bound_nether_portal.append(bounds(0, 0, 10 / 16))

    commands.handle(1, command)

    assert state.notifications.drain() == [message]
    assert state.player.dimension == dimension
    state.world.generateNether.assert_not_called()


#################################################
#             BASTION COMMAND TESTS             #
#################################################


def test_lootbastion_awards_pigstep_disc(commands: Commands) -> None:
    """ Deplete the bastion on the first iteration and prevent a second reward. """
    state = commands.game_state
    state.player.dimension = "Nether"
    state.player.x, state.player.y = 4, 8
    state.world.bound_bastion.append(bounds(4, 8))

    commands.handle(2, "/lootbastion")

    assert state.player.inventory.items.count(Item.new("Pigstep Disc", 1)) == 1
    assert state.world.bound_bastion == []
    assert state.world.empty_bastion == [[4, 8]]
    assert state.notifications.drain() == ["+1 Pigstep Disc", "You are not at a bastion."]


def test_lootbastion_requires_nether(commands: Commands) -> None:
    """ Leave the bastion untouched while the player is in the Overworld. """
    state = commands.game_state
    state.world.bound_bastion.append(bounds(0, 0))

    commands.handle(1, "/lootbastion")

    assert state.notifications.drain() == ["You are not in the nether"]
    assert state.world.bound_bastion == [bounds(0, 0)]
    assert not any(state.player.inventory.items)


def test_lootbastion_requires_nearby_bastion(commands: Commands) -> None:
    """ Reject looting a distant bastion in the Nether. """
    state = commands.game_state
    state.player.dimension = "Nether"
    state.world.bound_bastion.append(bounds(4, 8))

    commands.handle(1, "/lootbastion")

    assert state.notifications.drain() == ["You are not at a bastion."]
    assert state.world.empty_bastion == []
    assert not any(state.player.inventory.items)


#######################################################
#             RUINED PORTAL COMMAND TESTS             #
#######################################################


@pytest.mark.parametrize("optional", [False, True], ids=["guaranteed-only", "all-drops"])
def test_lootruinedportal_awards_loot(commands: Commands, ruined_portal: TilecraftWorld, rng: Mock, optional: bool) -> None:
    """ Award positive rolls and leave the frame available for completion. """
    state = commands.game_state
    world = ruined_portal
    expected = [Item.new("Iron Ingot", 4), Item.new("Flint", 2)]
    messages = ["+4 Iron Ingot", "+2 Flint"]
    if optional:
        rng.next_random.side_effect = [4, 2, 3, 1, 2]
        expected.extend([Item.new("Golden Carrot", 3), Item.new("Golden Apple", 1), Item.new("Obsidian", 2)])
        messages.extend(["+3 Golden Carrot", "+1 Golden Apple", "+2 Obsidian"])
    else:
        rng.next_random.side_effect = [4, 2, 0, 0, 0]

    commands.handle(1, "/lootruinedportal")

    assert rng.next_random.call_args_list == [call(2, 7), call(1, 3), call(0, 6), call(0, 2), call(0, 3)]
    assert [item for item in state.player.inventory.items if item] == expected
    assert state.notifications.drain() == messages
    assert world.bound_ruined_portal == []
    assert world.empty_ruined_portal1 == [[4, 8]]
    assert world.bound_ruined_portal2 == [bounds(4, 8)]
    assert world.empty_ruined_portal_total == []


@pytest.mark.parametrize("command", ["/lootruinedportal", "/portalcomplete"])
@pytest.mark.parametrize(("dimension", "x", "message"), [
    ("Nether", 4, "You are not in the overworld"),
    ("Overworld", 12, "You are not at a ruined portal"),
])
def test_ruined_portal_requires_nearby_overworld_portal(
    commands: Commands, ruined_portal: TilecraftWorld, rng: Mock, command: str, dimension: str, x: int, message: str
) -> None:
    """ Reject both portal actions outside the Overworld or away from the structure. """
    state = commands.game_state
    state.player.dimension = dimension
    state.player.x = x

    commands.handle(1, command)

    assert state.notifications.drain() == [message]
    assert ruined_portal.bound_ruined_portal == [bounds(4, 8)]
    assert ruined_portal.bound_ruined_portal2 == [bounds(4, 8)]
    assert not any(state.player.inventory.items)
    rng.next_random.assert_not_called()


@pytest.mark.parametrize(("existing", "available", "remaining", "messages"), [
    (7, 3, 0, ["-3 Obsidian", "Ruined Portal has been completed"]),
    (7, 5, 2, ["-3 Obsidian", "Ruined Portal has been completed"]),
    (10, 0, 0, ["Portal is already complete"]),
])
def test_portalcomplete_with_sufficient_resources(
    commands: Commands, ruined_portal: TilecraftWorld, existing: int, available: int, remaining: int, messages: list[str]
) -> None:
    """ Consume only the missing obsidian and register the portal while preserving its chest. """
    state = commands.game_state
    world = ruined_portal
    world.obsidian_counts[0] = existing
    inventory = state.player.inventory
    tool = Item.new("Flint and Steel", 1)
    inventory.add(tool)
    if available:
        inventory.add(Item.new("Obsidian", available))

    commands.handle(1, "/portalcomplete")

    expected = [tool]
    if remaining:
        expected.append(Item.new("Obsidian", remaining))
    assert [item for item in inventory.items if item] == expected
    assert state.notifications.drain() == messages
    assert world.bound_ruined_portal2 == []
    assert world.empty_ruined_portal2 == [[4, 8]]
    assert world.overworld_portal == [[4, 8]]
    assert world.bound_overworld_portal == [bounds(4, 8, 10 / 16)]
    assert world.bound_ruined_portal == [bounds(4, 8)]
    assert world.empty_ruined_portal_total == []


@pytest.mark.parametrize(("items", "messages"), [
    ([Item.new("Flint and Steel", 1), Item.new("Obsidian", 2)], ["Require 3 Obsidian"]),
    ([Item.new("Obsidian", 3)], ["Require Flint and Steel"]),
    ([], ["Require 3 Obsidian", "Require Flint and Steel"]),
])
def test_portalcomplete_with_missing_resources(
    commands: Commands, ruined_portal: TilecraftWorld, items: list[Item], messages: list[str]
) -> None:
    """ Report every missing resource without consuming items or opening the portal. """
    state = commands.game_state
    for item in items:
        state.player.inventory.add(item)
    before = state.player.inventory.items.copy()

    commands.handle(1, "/portalcomplete")

    assert state.notifications.drain() == messages
    assert state.player.inventory.items == before
    assert ruined_portal.bound_ruined_portal2 == [bounds(4, 8)]
    assert ruined_portal.empty_ruined_portal2 == []
    assert ruined_portal.overworld_portal == []


@pytest.mark.parametrize(("first", "second"), [
    ("/lootruinedportal", "/portalcomplete"),
    ("/portalcomplete", "/lootruinedportal"),
])
def test_ruined_portal_marks_both_actions_complete(
    commands: Commands, ruined_portal: TilecraftWorld, first: str, second: str
) -> None:
    """ Record full depletion after both portal actions in either order. """
    inventory = commands.game_state.player.inventory
    inventory.add(Item.new("Flint and Steel", 1))
    inventory.add(Item.new("Obsidian", 3))
    ruined_portal.empty_ruined_portal2.append([20, 30])

    ruined_portal.empty_ruined_portal1.append([20, 30])
    commands.handle(1, first)
    assert ruined_portal.empty_ruined_portal_total == []
    commands.handle(1, second)

    assert ruined_portal.empty_ruined_portal_total == [[4, 8]]


###############################################
#             CHEAT COMMAND TESTS             #
###############################################


def test_table_lists_all_items(commands: Commands) -> None:
    """ List each registered item alongside the code accepted by the give command. """
    state = commands.game_state
    state.load = "Cheats"

    assert commands.handle(1, "/table") is None

    header, separator, *rows = state.notifications.drain()
    assert header == "CODE   ITEM NAME"
    assert separator == "-" * 25
    assert rows == [f"{code:<7}{name}" for code, name in enumerate(ITEM_TYPES)]


@pytest.mark.parametrize(("command", "expected"), [
    ("/give", InputRequest.GIVE_ITEM),
    ("/tp", InputRequest.TELEPORT),
    ("/enchant", InputRequest.ENCHANT),
    ("/experience", InputRequest.EXPERIENCE),
])
def test_cheat_command_returns_input_request(commands: Commands, command: str, expected: InputRequest) -> None:
    """ Request the appropriate follow-up input when cheats are enabled. """
    commands.game_state.load = "Cheats"

    assert commands.handle(2, command) is expected
    assert commands.game_state.notifications.drain() == []


@pytest.mark.parametrize("command", ["/table", "/give", "/tp", "/enchant", "/experience"])
def test_cheat_command_requires_cheats(commands: Commands, command: str) -> None:
    """ Reject each cheat command when the cheats datapack is disabled. """
    assert commands.handle(1, command) is None
    assert commands.game_state.notifications.drain() == ["REQUIRE CHEATS DATAPACK"]


def test_give_adds_requested_item(commands: Commands) -> None:
    """ Add the requested item and quantity to the player's inventory. """
    code = list(ITEM_TYPES).index("Dirt")

    commands.give(f"{code}, 5")

    assert Item.new("Dirt", 5) in commands.game_state.player.inventory.items


@pytest.mark.parametrize(("code", "message"), [
    ("invalid", "Invalid Input"),
    (str(len(ITEM_TYPES)), f"Please enter a number between 0 and {len(ITEM_TYPES) - 1}."),
])
def test_give_rejects_invalid_input(commands: Commands, code: str, message: str) -> None:
    """ Report invalid item codes and preserve the existing inventory. """
    inventory = commands.game_state.player.inventory
    inventory.add(Item.new("Dirt", 3))
    before = inventory.items.copy()

    commands.give(code)

    assert inventory.items == before
    assert commands.game_state.notifications.drain() == [message]


def test_teleport_updates_player_coordinates(commands: Commands) -> None:
    """ Apply the entered coordinates to the player. """
    commands.teleport("-12, 34")

    player = commands.game_state.player
    assert (player.x, player.y) == (-12, 34)


@pytest.mark.parametrize("coordinates", ["12, invalid", "12 34"])
def test_teleport_rejects_invalid_coordinates(commands: Commands, coordinates: str) -> None:
    """ Preserve both coordinates when the second value or separator is invalid. """
    player = commands.game_state.player
    player.x, player.y = 7, -9

    commands.teleport(coordinates)

    assert (player.x, player.y) == (7, -9)
    assert commands.game_state.notifications.drain() == ["Invalid input"]


def test_enchant_updates_hotbar_item(commands: Commands) -> None:
    """ Replace the selected tool with its enchanted version. """
    inventory = commands.game_state.player.inventory
    tool = Item.new("Iron Pickaxe", 1)
    inventory.hotbar_item = tool

    commands.enchant("efficiency, 2")

    assert inventory.hotbar_item == tool.add_enchantment(Enchantment("Efficiency", 2))


def test_enchant_preserves_item_on_failure(commands: Commands) -> None:
    """ Keep the original tool when the supplied enchantment level is invalid. """
    inventory = commands.game_state.player.inventory
    tool = Item.new("Iron Pickaxe", 1)
    inventory.hotbar_item = tool

    commands.enchant("efficiency, invalid")

    assert inventory.hotbar_item == tool
    assert commands.game_state.notifications.drain() == ["Invalid Input"]


def test_experience_adds_points(commands: Commands) -> None:
    """ Award six experience points to bring a new player to level two. """
    commands.experience("6")

    assert commands.game_state.player.experience.levels == 2


@pytest.mark.parametrize(("value", "messages"), [
    ("invalid", ["Invalid Input"]),
    ("0", []),
    ("-5", []),
])
def test_experience_rejects_invalid_input(commands: Commands, value: str, messages: list[str]) -> None:
    """ Preserve experience and report only malformed input when no points are awarded. """
    experience = commands.game_state.player.experience
    experience.add_points(6)
    before = experience.levels

    commands.experience(value)

    assert experience.levels == before
    assert commands.game_state.notifications.drain() == messages
