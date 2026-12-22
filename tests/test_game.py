"""Tests for Game scoring and the play flow."""

import pytest

from space_fractions.game.game import Game
from space_fractions.game.states import GameState, InvalidTransitionError
from space_fractions.questions.models import Question


def make_questions():
    return [
        Question(id="q1", prompt="2+2?", options=["4", "3"], answer="4"),
        Question(id="q2", prompt="1+1?", options=["2", "3"], answer="2"),
        Question(id="q3", prompt="5-2?", options=["3", "4"], answer="3"),
    ]


def test_initial_score_zero():
    game = Game("g", make_questions())
    assert game.view_score() == 0


def test_correct_answer_increments_score():
    game = Game("g", make_questions())
    assert game.submit_answer("4") is True
    assert game.view_score() == 1
    assert game.correct_count() == 1


def test_wrong_answer_does_not_increment():
    game = Game("g", make_questions())
    assert game.submit_answer("3") is False
    assert game.view_score() == 0


def test_answer_while_paused_raises():
    game = Game("g", make_questions())
    game.pause()
    with pytest.raises(InvalidTransitionError):
        game.submit_answer("4")


def test_answer_after_game_over_raises():
    game = Game("g", make_questions())
    game.end_game()
    with pytest.raises(InvalidTransitionError):
        game.submit_answer("4")


def test_full_run_reaches_game_over():
    game = Game("g", make_questions())
    assert game.current_question().id == "q1"
    game.submit_answer("4")
    game.advance_if_needed()
    assert game.current_question().id == "q2"
    game.submit_answer("2")
    game.advance_if_needed()
    assert game.current_question().id == "q3"
    game.submit_answer("3")
    assert game.advance_if_needed() is False
    assert game.is_game_over()


def test_score_message():
    game = Game("g", make_questions())
    game.submit_answer("4")
    game.advance_if_needed()
    game.submit_answer("2")
    game.advance_if_needed()
    game.submit_answer("3")
    game.advance_if_needed()
    assert "3 out of 3" in game.calculate_score_message()
    assert "Excellent" in game.calculate_score_message()


def test_empty_game():
    game = Game("g", [])
    assert game.play() is None
    assert game.calculate_score_message() == "No questions were played."


def test_play_returns_first_question():
    game = Game("g", make_questions())
    q = game.play()
    assert q.id == "q1"
