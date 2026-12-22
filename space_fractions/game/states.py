"""Game state machine as specified in the State Diagram.

States: Playing, Paused, GameOver.
Transitions:
  [*] -> Playing
  Playing -> Paused    (pause())
  Paused  -> Playing   (resume())
  Playing -> GameOver  (gameOver())

Invalid transitions raise ``InvalidTransitionError``.
"""

from __future__ import annotations

from enum import Enum


class GameState(str, Enum):
    PLAYING = "Playing"
    PAUSED = "Paused"
    GAME_OVER = "GameOver"


class InvalidTransitionError(Exception):
    """Raised when a state transition not in the state diagram is attempted."""


class StateMachine:
    """Minimal finite state machine with the allowed Space Fractions transitions."""

    _ALLOWED = {
        (GameState.PLAYING, "pause"): GameState.PAUSED,
        (GameState.PAUSED, "resume"): GameState.PLAYING,
        (GameState.PLAYING, "game_over"): GameState.GAME_OVER,
    }

    def __init__(self, initial: GameState = GameState.PLAYING):
        self.state = initial

    def _apply(self, event: str) -> GameState:
        target = self._ALLOWED.get((self.state, event))
        if target is None:
            raise InvalidTransitionError(
                f"Invalid transition: cannot {event}() while in {self.state.value}"
            )
        self.state = target
        return target

    def pause(self) -> GameState:
        return self._apply("pause")

    def resume(self) -> GameState:
        return self._apply("resume")

    def game_over(self) -> GameState:
        return self._apply("game_over")
