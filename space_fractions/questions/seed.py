"""Seed questions for grade 6 fractions (equivalent, simplifying, comparing, adding)."""

from __future__ import annotations

from typing import List

from space_fractions.questions.models import Question

SEED_QUESTIONS: List[Question] = [
    Question(
        id="q01",
        prompt="Which fraction is equivalent to 1/2?",
        options=["2/4", "1/3", "2/3", "3/4"],
        answer="2/4",
        topic="equivalent",
    ),
    Question(
        id="q02",
        prompt="Which fraction is equivalent to 3/6?",
        options=["1/2", "2/5", "3/7", "4/6"],
        answer="1/2",
        topic="equivalent",
    ),
    Question(
        id="q03",
        prompt="Simplify 4/8 to its lowest terms.",
        options=["1/2", "2/4", "4/8", "1/4"],
        answer="1/2",
        topic="simplifying",
    ),
    Question(
        id="q04",
        prompt="Simplify 6/9 to its lowest terms.",
        options=["2/3", "3/4", "6/9", "1/2"],
        answer="2/3",
        topic="simplifying",
    ),
    Question(
        id="q05",
        prompt="Simplify 10/15 to its lowest terms.",
        options=["2/3", "5/7", "10/15", "3/5"],
        answer="2/3",
        topic="simplifying",
    ),
    Question(
        id="q06",
        prompt="Which fraction is greater: 3/4 or 2/3?",
        options=["3/4", "2/3", "They are equal", "Cannot tell"],
        answer="3/4",
        topic="comparing",
    ),
    Question(
        id="q07",
        prompt="Which fraction is smaller: 1/3 or 1/4?",
        options=["1/4", "1/3", "They are equal", "Cannot tell"],
        answer="1/4",
        topic="comparing",
    ),
    Question(
        id="q08",
        prompt="What is 1/4 + 1/4?",
        options=["1/2", "1/4", "2/4", "1/8"],
        answer="1/2",
        topic="adding",
    ),
    Question(
        id="q09",
        prompt="What is 1/3 + 1/6?",
        options=["1/2", "1/3", "1/6", "2/9"],
        answer="1/2",
        topic="adding",
    ),
    Question(
        id="q10",
        prompt="What is 2/5 + 1/5?",
        options=["3/5", "3/10", "1/3", "2/5"],
        answer="3/5",
        topic="adding",
    ),
    Question(
        id="q11",
        prompt="Which fraction is equivalent to 2/3?",
        options=["4/6", "3/4", "2/6", "5/8"],
        answer="4/6",
        topic="equivalent",
    ),
    Question(
        id="q12",
        prompt="What is 3/8 + 2/8?",
        options=["5/8", "5/16", "1/2", "6/8"],
        answer="5/8",
        topic="adding",
    ),
]


def seed_repository(repo) -> int:
    """Insert the seed questions if the repository is empty; return count added."""
    if repo.count() > 0:
        return 0
    added = 0
    for question in SEED_QUESTIONS:
        repo.add(question)
        added += 1
    return added
