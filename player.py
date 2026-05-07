import enum
import random
import asyncio
from abc import ABC, abstractmethod
from battle import RockPaperScissorOption


class IPlayer(ABC):
    NAME: str

    def message(self, prompt: str, caption: bool = False) -> None:
        """Send a message to the player"""
        pass
    
    def __repr__(self) -> str:
        return self.NAME

    async def get_option[T:enum.StrEnum](self, prompt: str, options: type[T]) -> T:
        prompt = f"{prompt} [{", ".join(x.value for x in options)}]: "
        for n in range(1, 100):
            raw = (await self.get_string(prompt)).lower()
            try:
                return options(raw)
            except ValueError:
                self.message(f"Cannot interpret {raw} as an option")
        raise Exception(f'Too many attempts - Failed after {n} attempts')

    @abstractmethod
    async def get_string(self, prompt: str) -> str:
        """Ask the user for a string"""

    @abstractmethod
    async def rock_paper_scissor(self) -> RockPaperScissorOption:
        """Ask the player for a member of an enum class"""


class Bot(IPlayer):
    NAME: str = ""
    THINKING_TIME: float

    def __init__(self, /, name: str = "", thinking_time: float = 0.1) -> None:
        self.NAME = name or self.NAME or f"Bot #{hex(id(self))}"
        self.THINKING_TIME = thinking_time

    def __repr__(self) -> str:
        return self.NAME

    async def get_string(self, prompt: str) -> str:
        """The can only bip except when its name is asked for"""
        return self.NAME if 'name' in prompt else "Bip!"

    async def rock_paper_scissor(self):
        await asyncio.sleep(self.THINKING_TIME)
        return random.choice([
            RockPaperScissorOption.ROCK,
            RockPaperScissorOption.PAPER,
            RockPaperScissorOption.SCISSOR,
        ])


class CLIPlayer(IPlayer):
    NAME = "Player 1"

    def message(self, prompt: str, caption: bool = False) -> None:
        print(prompt)
        if caption:
            print('-'*len(prompt))

    async def get_string(self, prompt):
        return await asyncio.get_event_loop().run_in_executor(None, input, prompt)

    async def rock_paper_scissor(self) -> RockPaperScissorOption:
        return await self.get_option('Please pick an option', RockPaperScissorOption)
