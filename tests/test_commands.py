from unittest.mock import Mock, create_autospec

import pytest

from tilecraft.advancements import AdvancementsManager
from tilecraft.commands import Commands
from tilecraft.constants import RandomNumberGenerator
from tilecraft.game_state import GameState, SpeedrunTimer
from tilecraft.inventory import Inventory
from tilecraft.items import Item
from tilecraft.music_player import MusicPlayer
from tilecraft.notifications import NotificationsBuffer
from tilecraft.player import Player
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


##################################
#             TESTS              #
##################################


def test_lootvillagehay_with_stone_hoe(commands: Commands, rng: Mock) -> None:
    """ Test that looting hay awards the rolled quantity and only depletes the village's hay. """
    state = commands.game_state
    state.player.x = 4
    state.player.y = 8
    state.player.inventory.hotbar_item = Item.new("Stone Hoe", 1)
    radius = 10 / 32
    state.world.bound_village.append([[4 - radius, 4, 4 + radius], [8 - radius, 8, 8 + radius]])
    rng.next_random.side_effect = [32]

    result = commands.handle(1, "/lootvillagehay")

    assert result is None
    rng.next_random.assert_called_once_with(25, 45)
    assert Item.new("Hay Bale", 32) in state.player.inventory.items
    assert state.notifications.drain() == ["+32 Hay Bale"]
    assert state.world.bound_village == []
    assert state.world.empty_vil1 == [[4, 8]]
    assert state.world.empty_vil_total == []
