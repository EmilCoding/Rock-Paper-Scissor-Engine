import enum
import asyncio
from typing import Protocol, TypeGuard


class RockPaperScissorOption(enum.StrEnum):
    ROCK = enum.auto()
    PAPER = enum.auto()
    SCISSOR = enum.auto()

    def __lt__(self, other: Outcome) -> bool:
        if not isinstance(other, Outcome):
            return NotImplemented
        return (
            self is RockPaperScissorOption.ROCK and other is RockPaperScissorOption.PAPER
            or
            self is RockPaperScissorOption.PAPER and other is RockPaperScissorOption.SCISSOR
            or
            self is RockPaperScissorOption.SCISSOR and other is RockPaperScissorOption.ROCK
        )

    def __gt__(self, other: Outcome) -> bool:
        return (
            self is RockPaperScissorOption.ROCK and other is RockPaperScissorOption.SCISSOR
            or
            self is RockPaperScissorOption.SCISSOR and other is RockPaperScissorOption.PAPER
            or
            self is RockPaperScissorOption.PAPER and other is RockPaperScissorOption.ROCK
        )


class Outcome(enum.Enum):
    DRAW = enum.auto()
    PLAYER_1_WINS = enum.auto()
    PLAYER_2_WINS = enum.auto()


class TooManyAttempts(Exception):
    pass


class IPlayer(Protocol):
    name: str

    def message(self, prompt: str) -> None:
        raise NotImplementedError

    async def rock_paper_scissor(self) -> RockPaperScissorOption:
        raise NotImplementedError


DEFAULT_WINNING_SCORE = 3
DEFAULT_MAXIMUM_DRAW = 10
MAXIMUM_THINKING_SECONDS = 10.0

ABSOLUTE_MAXIMUM_DRAW = 100
ABSOLUTE_MAXIMUM_WINNING_SCORE = 10
ABSOLUTE_MAXIMUM_THINKING_SECONDS = 10.0


WIN_MESSAGE = "WIN: You choose {} and your opponent choose {} - Score is {}."
LOSE_MESSAGE = "LOST: You choose {} and your opponent choose {} - Score is {}."
DRAW_MESSAGE = "DRAW: You both choose {} - Score is still {}."
WON_GAME_MESSAGE = "Congratulations! You won the game - Score was {}."
LOST_GAME_MESSAGE = "Sorry! You lost the game - Score was {}."
DRAW_GAME_MESSAGE = "Well. It seems you got a DRAW - Score is {}."


async def rock_paper_scissors(
    player1: IPlayer,
    player2: IPlayer,
    /,
    n_rounds: int
) -> Outcome:
    assert isodd(n_rounds), "Number of rounds must be an odd number"

    score = {player1: 0, player2: 0}
    for _ in range(n_rounds):
        await play_round(player1, player2, score)

    # Determine the winner from the score
    if score[player1] > score[player2]:
        player1.message(WON_GAME_MESSAGE.format(score))
        player2.message(LOST_GAME_MESSAGE.format(score))
        return Outcome.PLAYER_1_WINS

    if score[player1] < score[player2]:
        player1.message(LOST_GAME_MESSAGE.format(score))
        player2.message(WON_GAME_MESSAGE.format(score))
        return Outcome.PLAYER_2_WINS

    player1.message(DRAW_GAME_MESSAGE.format(score))
    player2.message(DRAW_GAME_MESSAGE.format(score))
    return Outcome.DRAW


async def play_round(player1: IPlayer, player2: IPlayer, score: dict[IPlayer, int]) -> Outcome:
    for _ in range(DEFAULT_MAXIMUM_DRAW):
        option1, option2 = await asyncio.gather(*(player.rock_paper_scissor() for player in [player1, player2]))

        if option1 > option2:  # type: ignore
            score[player1] += 1
            player1.message(WIN_MESSAGE.format(option1, option2, score))
            player2.message(LOSE_MESSAGE.format(option2, option1, score))
            return Outcome.PLAYER_1_WINS

        if option1 < option2:  # type: ignore
            score[player2] += 1
            player1.message(LOSE_MESSAGE.format(option1, option2, score))
            player2.message(WIN_MESSAGE.format(option2, option1, score))
            return Outcome.PLAYER_2_WINS

        player1.message(DRAW_MESSAGE.format(option1, score))
        player2.message(DRAW_MESSAGE.format(option2, score))

    raise TooManyAttempts


def isodd(n: int) -> TypeGuard[int]:
    return isinstance(n, int) and bool(n & 1)
