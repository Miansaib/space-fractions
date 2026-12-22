"""GameComponent: game logic, state machine and user interaction."""

from space_fractions.game.states import GameState, InvalidTransitionError
from space_fractions.game.game import Game

__all__ = ["Game", "GameState", "InvalidTransitionError"]
