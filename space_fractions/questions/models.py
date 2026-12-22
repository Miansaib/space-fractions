"""Immutable question model for the Space Fractions game."""

from __future__ import annotations

from dataclasses import dataclass
from typing import List


@dataclass(frozen=True)
class Question:
    """A multiple-choice fraction question.

    Attributes correspond to the ClassDiagram ``Question`` class (id, prompt,
    options) plus the answer used for checking and a topic tag for admin
    categorisation.
    """

    id: str
    prompt: str
    options: List[str]
    answer: str
    topic: str = "general"

    def getPrompt(self) -> str:
        """Return the question prompt text."""
        return self.prompt

    def getOptions(self) -> List[str]:
        """Return the list of answer options."""
        return list(self.options)

    def checkAnswer(self, submitted: str) -> bool:
        """Return True when ``submitted`` matches the correct answer.

        The comparison is whitespace-normalised so that "1/2" and "1 / 2" are
        treated as equivalent.
        """
        return self._normalise(submitted) == self._normalise(self.answer)

    @staticmethod
    def _normalise(value: str) -> str:
        if value is None:
            return ""
        text = str(value).strip().lower()
        # Remove whitespace immediately around the fraction bar so "3 / 4"
        # and "3/4" are equivalent.
        return text.replace(" /", "/").replace("/ ", "/").replace("  ", " ").strip()
