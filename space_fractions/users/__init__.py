"""UserComponent: user model and basic identity."""

from __future__ import annotations

from typing import Optional

from space_fractions.game.game import Game


class User:
    """An end-user who plays the game.

    Attributes match the ClassDiagram ``User`` class (id, username).
    """

    def __init__(self, user_id: str, username: str):
        self.id = user_id
        self.username = username

    def play_game(self, game: Game) -> Optional[object]:
        """Delegate to the game's play flow; returns the current question."""
        return game.play()

    def view_score(self, game: Game) -> int:
        """Delegate score viewing to the game."""
        return game.view_score()
