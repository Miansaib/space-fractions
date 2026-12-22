"""Tests for the game state machine (State Diagram)."""

import pytest

from space_fractions.game.states import (
    GameState,
    StateMachine,
    InvalidTransitionError,
)
from space_fractions.game.game import Game


def test_initial_state_is_playing():
    sm = StateMachine()
    assert sm.state is GameState.PLAYING


def test_pause_transition():
    sm = StateMachine()
    sm.pause()
    assert sm.state is GameState.PAUSED


def test_resume_transition():
    sm = StateMachine()
    sm.pause()
    sm.resume()
    assert sm.state is GameState.PLAYING


def test_game_over_transition():
    sm = StateMachine()
    sm.game_over()
    assert sm.state is GameState.GAME_OVER


def test_invalid_transition_resume_from_playing():
    sm = StateMachine()
    with pytest.raises(InvalidTransitionError):
        sm.resume()


def test_invalid_transition_game_over_from_paused():
    sm = StateMachine()
    sm.pause()
    with pytest.raises(InvalidTransitionError):
        sm.game_over()


def test_invalid_transition_pause_from_game_over():
    sm = StateMachine()
    sm.game_over()
    with pytest.raises(InvalidTransitionError):
        sm.pause()


def test_resume_from_game_over_invalid():
    sm = StateMachine()
    sm.game_over()
    with pytest.raises(InvalidTransitionError):
        sm.resume()


def test_game_uses_state_machine():
    questions = []
    game = Game("g1", questions)
    assert game.state is GameState.PLAYING
    game.pause()
    assert game.state is GameState.PAUSED
    game.resume()
    game.game_over()
    assert game.state is GameState.GAME_OVER
