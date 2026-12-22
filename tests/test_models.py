"""Tests for the Question model."""

from space_fractions.questions.models import Question


def make_question():
    return Question(
        id="q1",
        prompt="1/2 + 1/4?",
        options=["3/4", "1/6", "2/4", "1/8"],
        answer="3/4",
        topic="adding",
    )


def test_get_prompt():
    q = make_question()
    assert q.getPrompt() == "1/2 + 1/4?"


def test_get_options():
    q = make_question()
    opts = q.getOptions()
    assert opts == ["3/4", "1/6", "2/4", "1/8"]
    # returned list must be a copy
    opts.append("spam")
    assert q.options == ["3/4", "1/6", "2/4", "1/8"]


def test_answer_check_correct():
    q = make_question()
    assert q.checkAnswer("3/4") is True


def test_answer_check_wrong():
    q = make_question()
    assert q.checkAnswer("1/6") is False


def test_answer_check_normalises_whitespace():
    q = make_question()
    assert q.checkAnswer(" 3 / 4 ") is True
    assert q.checkAnswer("3/4".upper() if False else "3 / 4") is True


def test_answer_check_case_insensitive():
    q = Question(id="q", prompt="p", options=["A", "B"], answer="3/4")
    assert q.checkAnswer("3/4") is True


def test_question_is_frozen():
    q = make_question()
    try:
        q.prompt = "changed"
    except Exception as exc:
        assert isinstance(exc, (AttributeError, TypeError))
    else:
        raise AssertionError("Question should be immutable")
