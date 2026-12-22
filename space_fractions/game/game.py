"""Game logic for Space Fractions.

Implements the Play Game sequence and the activity flow
(play -> game over? -> calculate score -> display score).
"""

from __future__ import annotations

from typing import List, Optional

from space_fractions.game.states import GameState, StateMachine, InvalidTransitionError
from space_fractions.questions.models import Question


class Game:
    """A single play session.

    Attributes match the ClassDiagram ``Game`` class (id, score) and add the
    state machine plus question tracking needed by the sequence diagram.
    """

    def __init__(self, game_id: str, questions: List[Question]):
        self.id = game_id
        self.score = 0
        self._questions = list(questions)
        self._index = 0
        self._correct = 0
        self._answered = 0
        self._machine = StateMachine(GameState.PLAYING)
        self._result: Optional[bool] = None  # result of the last answered question

    # -- state machine ---------------------------------------------------

    @property
    def state(self) -> GameState:
        return self._machine.state

    def pause(self) -> None:
        self._machine.pause()

    def resume(self) -> None:
        self._machine.resume()

    def game_over(self) -> None:
        self._machine.game_over()

    def is_game_over(self) -> bool:
        return self.state is GameState.GAME_OVER

    # -- question flow ---------------------------------------------------

    def current_question(self) -> Optional[Question]:
        """Return the current question, or None when no questions remain."""
        if self._index >= len(self._questions):
            return None
        return self._questions[self._index]

    def play(self) -> Optional[Question]:
        """Start/advance the game and return the next question (see SequenceDiagram1)."""
        if not self._questions:
            return None
        return self.current_question()

    def submit_answer(self, submitted: str) -> bool:
        """Check the submitted answer against the current question.

        Raises an error when the game is Paused or GameOver: the UI must respect
        the state machine and only allow answering while Playing.
        """
        if self.state is not GameState.PLAYING:
            raise InvalidTransitionError(
                f"Cannot submit answer while in {self.state.value}; resume first"
            )
        question = self.current_question()
        if question is None:
            raise InvalidTransitionError("No question available to answer")
        self._result = question.checkAnswer(submitted)
        self._answered += 1
        if self._result:
            self._correct += 1
            self.score += 1
        return self._result

    @property
    def last_result(self) -> Optional[bool]:
        return self._result

    def advance_if_needed(self) -> bool:
        """Move to the next question and, when exhausted, set GameOver.

        Returns True when the next question is available, False when the game
        ended. This follows the ActivityDiagram decision "game over?".
        """
        self._index += 1
        if self._index >= len(self._questions):
            self._machine.game_over()
            return False
        return True

    def end_game(self) -> None:
        """Explicitly end the game (Playing -> GameOver)."""
        self.game_over()

    # -- scoring ---------------------------------------------------------

    def view_score(self) -> int:
        """Return the current score (ClassDiagram ``viewScore``)."""
        return self.score

    def correct_count(self) -> int:
        return self._correct

    def total_questions(self) -> int:
        return len(self._questions)

    @property
    def is_complete(self) -> bool:
        return self.is_game_over()

    def calculate_score_message(self) -> str:
        """Human-friendly score feedback used by the ending screen."""
        total = self.total_questions()
        if total == 0:
            return "No questions were played."
        ratio = self.score / total
        if ratio >= 0.8:
            band = "Excellent!"
        elif ratio >= 0.5:
            band = "Good job!"
        else:
            band = "Keep practising!"
        return f"You scored {self.score} out of {total}. {band}"
