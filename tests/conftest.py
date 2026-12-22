"""Shared pytest fixtures (temporary database)."""

import os
import tempfile

import pytest

from space_fractions.questions.repository import QuestionRepository
from space_fractions.questions.seed import seed_repository


@pytest.fixture
def db_path():
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    yield path
    try:
        os.remove(path)
    except OSError:
        pass


@pytest.fixture
def repo(db_path):
    repository = QuestionRepository(db_path)
    yield repository
    repository.close()


@pytest.fixture
def seeded_repo(repo):
    seed_repository(repo)
    return repo
