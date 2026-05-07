import enum
from typing import Any
from abc import ABC, abstractmethod

from player import IPlayer, Bot
from battle import Outcome, rock_paper_scissors


class ExitGame(Exception):
    pass


class Game:
    player: IPlayer
    current_menu: Menu

    def __init__(self, player: IPlayer) -> None:
        self.player = player
        self.current_menu = StartMenu(self)

    async def run(self) -> None:
        """Main loop of the game"""
        while True:
            try:
                await self.current_menu.run(self.player)
            except ExitGame:
                break
        self.player.message("Exits the game. Thanks for playing")

    def notify(self, sender: Menu, event: Any = None) -> None:
        match sender:
            case StartMenu():
                self.current_menu = MainMenu(self)
            case BattleMenu():
                self.current_menu = MainMenu(self)
            case MainMenu():
                self.handle_main_menu(event)
            case ExitMenu():
                self.handle_exit_menu(event)
            case _:
                raise Exception(f'Cannot handle {type(sender), event}')

    def handle_main_menu(self, event: str) -> None:
        match event:
            case 'play':
                self.current_menu = BattleMenu(self)
            case 'exit':
                self.current_menu = ExitMenu(self)
            case _:
                raise NotImplementedError

    def handle_exit_menu(self, exitgame: bool) -> None:
        if exitgame:
            raise ExitGame
        self.current_menu = MainMenu(self)


class Menu(ABC):
    dialog: Game
    caption: str = "Non named menu"

    def __init__(self, dialog: Game) -> None:
        self.dialog = dialog

    @abstractmethod
    async def run(self, player: IPlayer) -> None:
        raise NotImplementedError


class StartMenu(Menu):

    async def run(self, player: IPlayer) -> None:
        player.message("Welcome to the game of Rock Paper Scissors")
        player.message("==========================================")
        input("Press a button to continue: ")
        self.dialog.notify(self)


class MainMenu(Menu):
    caption = 'Main menu'

    class Options(enum.StrEnum):
        PLAY = enum.auto()
        EXIT = enum.auto()

    async def run(self, player: IPlayer) -> None:
        player.message(self.caption, caption=True)
        prompt = "\n".join([
            "Please select and option:",
            *(f"- {option}" for option in self.Options),
            'Please select an option',
        ])
        option = await player.get_option(prompt, self.Options)
        self.dialog.notify(self, option)


class ExitMenu(Menu):
    caption = 'Exit menu'

    class Options(enum.StrEnum):
        Y = enum.auto()
        N = enum.auto()
        YES = enum.auto()
        NO = enum.auto()

        def __bool__(self) -> bool:
            return self in {ExitMenu.Options.Y, ExitMenu.Options.YES}

    async def run(self, player: IPlayer) -> None:
        player.message(f"{self.caption}:", caption=True)
        answer = await player.get_option('Are you sure you want to exit the game?', self.Options)
        self.dialog.notify(self, bool(answer))


class BattleMenu(Menu):
    caption = "Battle setup menu"

    async def run(self, player: IPlayer) -> None:
        outcome = await rock_paper_scissors(player, Bot(), n_rounds=3)
        self.dialog.notify(self, outcome)
