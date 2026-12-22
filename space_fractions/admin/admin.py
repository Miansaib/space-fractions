"""Admin model: session guarded by PIN verification."""

from __future__ import annotations

from typing import List, Optional

from space_fractions.admin.security import hash_pin, verify_pin, DEFAULT_PIN
from space_fractions.questions.models import Question
from space_fractions.questions.repository import QuestionRepository


class Admin:
    """An administrator who can update questions.

    Attributes match the ClassDiagram ``Admin`` class (id, username).
    """

    def __init__(self, admin_id: str, username: str, repository: QuestionRepository):
        self.id = admin_id
        self.username = username
        self._repository = repository
        self._authenticated = False

    @staticmethod
    def hash_pin(pin: str) -> str:
        return hash_pin(pin)

    @staticmethod
    def verify_pin(pin: str, stored_hash: str) -> bool:
        return verify_pin(pin, stored_hash)

    def authenticate(self, pin: str, stored_hash: str) -> bool:
        """Authenticate the admin with the stored salted hash."""
        self._authenticated = verify_pin(pin, stored_hash)
        return self._authenticated

    @property
    def is_authenticated(self) -> bool:
        return self._authenticated

    def _require_auth(self) -> None:
        if not self._authenticated:
            raise PermissionError("Admin is not authenticated")

    def update_questions(self, questions: List[Question]) -> None:
        """Add or update a list of questions (SequenceDiagram2)."""
        self._require_auth()
        for question in questions:
            if self._repository.get(question.id) is None:
                self._repository.add(question)
            else:
                self._repository.update(question)

    def add_question(self, question: Question) -> Question:
        self._require_auth()
        return self._repository.add(question)

    def edit_question(self, question: Question) -> bool:
        self._require_auth()
        return self._repository.update(question)

    def delete_question(self, question_id: str) -> bool:
        self._require_auth()
        return self._repository.delete(question_id)

    def all_questions(self) -> List[Question]:
        self._require_auth()
        return self._repository.all()


def default_pin_hash() -> str:
    return hash_pin(DEFAULT_PIN)
