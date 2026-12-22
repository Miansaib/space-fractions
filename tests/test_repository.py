"""Tests for the SQLite QuestionRepository (data durability, ASR-1)."""

import os

import pytest

from space_fractions.questions.models import Question
from space_fractions.questions.repository import default_db_path, default_data_dir
from space_fractions.questions.seed import seed_repository, SEED_QUESTIONS


def test_empty_repository(repo):
    assert repo.count() == 0
    assert repo.all() == []


def test_add_and_get(repo):
    q = Question(id="a", prompt="p", options=["x", "y"], answer="x")
    repo.add(q)
    assert repo.count() == 1
    got = repo.get("a")
    assert got.prompt == "p"
    assert got.options == ["x", "y"]
    assert got.answer == "x"


def test_add_duplicate_raises(repo):
    q = Question(id="a", prompt="p", options=["x"], answer="x")
    repo.add(q)
    with pytest.raises(Exception):
        repo.add(q)


def test_update(repo):
    q = Question(id="a", prompt="p", options=["x"], answer="x")
    repo.add(q)
    updated = Question(id="a", prompt="p2", options=["z"], answer="z")
    assert repo.update(updated) is True
    assert repo.get("a").prompt == "p2"


def test_update_missing_returns_false(repo):
    q = Question(id="nope", prompt="p", options=["x"], answer="x")
    assert repo.update(q) is False


def test_delete(repo):
    q = Question(id="a", prompt="p", options=["x"], answer="x")
    repo.add(q)
    assert repo.delete("a") is True
    assert repo.get("a") is None


def test_delete_missing_returns_false(repo):
    assert repo.delete("a") is False


def test_seed_adds_at_least_ten():
    assert len(SEED_QUESTIONS) >= 10


def test_seed_only_when_empty(repo):
    assert seed_repository(repo) >= 10
    assert repo.count() >= 10
    assert seed_repository(repo) == 0  # second call adds nothing


def test_options_roundtrip_with_separator(repo):
    q = Question(id="a", prompt="p", options=["a\x1fb", "c"], answer="a\x1fb")
    repo.add(q)
    got = repo.get("a")
    assert got.options == ["a\x1fb", "c"]
    assert got.checkAnswer("a\x1fb") is True


def test_default_data_dir_creates_folder(monkeypatch, tmp_path):
    # Point HOME (or APPDATA on Windows) at a temp dir and verify the folder
    # is created and the DB default lives inside it.
    if os.name == "nt":
        monkeypatch.setenv("APPDATA", str(tmp_path))
        expected = tmp_path / "SpaceFractions"
    else:
        monkeypatch.setenv("HOME", str(tmp_path))
        expected = tmp_path / ".space_fractions"

    data_dir = default_data_dir()
    assert data_dir == str(expected)
    assert os.path.isdir(data_dir)


def test_default_db_path_respects_override(monkeypatch, tmp_path):
    monkeypatch.setenv("SPACE_FRACTIONS_DB", str(tmp_path / "custom.db"))
    assert default_db_path() == str(tmp_path / "custom.db")


def test_default_db_path_uses_data_dir(monkeypatch, tmp_path):
    monkeypatch.delenv("SPACE_FRACTIONS_DB", raising=False)
    if os.name == "nt":
        monkeypatch.setenv("APPDATA", str(tmp_path))
    else:
        monkeypatch.setenv("HOME", str(tmp_path))
    path = default_db_path()
    assert path.endswith("space_fractions.db")
    assert os.path.isdir(os.path.dirname(path))


def test_persistence_across_connections(db_path):
    from space_fractions.questions.repository import QuestionRepository
    repo = QuestionRepository(db_path)
    repo.add(Question(id="a", prompt="p", options=["x"], answer="x"))
    repo.close()

    repo2 = QuestionRepository(db_path)
    assert repo2.get("a").prompt == "p"
    repo2.close()
