"""
Run a game of Rock-Paper-Scissors agains a bot.
"""
import logging
import asyncio
from game import Game
from player import CLIPlayer

# Setup the logger to appropriate level
logging.basicConfig(level=logging.INFO)


if __name__ == '__main__':
    game = Game(CLIPlayer())
    asyncio.run(game.run())
