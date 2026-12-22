"""QuestionComponent: question management and data persistence."""

from space_fractions.questions.models import Question
from space_fractions.questions.repository import QuestionRepository

__all__ = ["Question", "QuestionRepository"]
