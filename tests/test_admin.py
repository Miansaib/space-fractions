"""Tests for the Admin PIN (salted hash) security, ASR-2."""

import pytest

from space_fractions.admin.security import hash_pin, verify_pin, DEFAULT_PIN
from space_fractions.admin.admin import Admin


def test_hash_is_not_plaintext():
    h = hash_pin("1234")
    assert "1234" not in h
    assert "$" in h


def test_hash_different_salts_differ():
    assert hash_pin("1234") != hash_pin("1234")


def test_verify_correct_pin():
    h = hash_pin("secret")
    assert verify_pin("secret", h) is True


def test_verify_wrong_pin():
    h = hash_pin("secret")
    assert verify_pin("wrong", h) is False


def test_verify_bad_hash_format_returns_false():
    assert verify_pin("secret", "not-a-hash") is False
    assert verify_pin("secret", "bad$hash") is False
    assert verify_pin("secret", "zz$zz") is False


def test_verify_same_pin_multiple_hashes():
    for _ in range(3):
        h = hash_pin("abc123")
        assert verify_pin("abc123", h) is True


def test_admin_requires_auth(repo):
    admin = Admin("a1", "admin", repo)
    from space_fractions.questions.models import Question
    q = Question(id="q", prompt="p", options=["x"], answer="x")
    with pytest.raises(PermissionError):
        admin.add_question(q)


def test_admin_auth_flow(repo):
    from space_fractions.questions.models import Question
    admin = Admin("a1", "admin", repo)
    stored = admin.hash_pin("9999")
    assert admin.authenticate("9999", stored) is True
    assert admin.is_authenticated is True
    q = Question(id="q", prompt="p", options=["x"], answer="x")
    admin.add_question(q)
    assert repo.get("q") is not None


def test_admin_wrong_pin(repo):
    admin = Admin("a1", "admin", repo)
    stored = admin.hash_pin("9999")
    assert admin.authenticate("0000", stored) is False
    assert admin.is_authenticated is False


def test_admin_update_questions(repo):
    from space_fractions.questions.models import Question
    admin = Admin("a1", "admin", repo)
    assert admin.authenticate("1234", admin.hash_pin("1234"))
    q1 = Question(id="q1", prompt="p", options=["x"], answer="x")
    q2 = Question(id="q2", prompt="p2", options=["y"], answer="y")
    before = repo.count()
    admin.update_questions([q1, q2])
    assert repo.count() == before + 2


def test_admin_edit_and_delete(repo):
    from space_fractions.questions.models import Question
    admin = Admin("a1", "admin", repo)
    assert admin.authenticate("1234", admin.hash_pin("1234"))
    q = Question(id="q", prompt="p", options=["x"], answer="x")
    admin.add_question(q)
    admin.edit_question(Question(id="q", prompt="updated", options=["x"], answer="x"))
    assert repo.get("q").prompt == "updated"
    assert admin.delete_question("q") is True
    assert repo.get("q") is None


def test_default_pin_hash_verifies_default():
    from space_fractions.admin.admin import default_pin_hash
    h = default_pin_hash()
    assert verify_pin(DEFAULT_PIN, h) is True
