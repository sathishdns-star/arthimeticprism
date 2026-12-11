import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from engine import PRESETS, evaluate_text  # noqa: E402

V = {"X": 5, "Y": 7, "Z": 3}


@pytest.mark.parametrize(
    "expr, expected",
    [
        ("2 + 3 * 4", "14.00"),
        ("(2 + 3) * 4", "20.00"),
        ("14 // 3 * 3", "12.00"),
        ("14 // 3 * 3 + 14 % 3", "14.00"),
        ("2 ** 3 ** 2", "512.00"),
        ("-2 ** 2", "-4.00"),
        ("X / Y", "0.71"),
        ("X // Y", "0.00"),
        ("X % Y", "5.00"),
        ("X ** 2", "25.00"),
        ("(X + Y) * Z", "36.00"),
        ("X + Y * Z", "26.00"),
        ("X > Y and Z != 0", "False"),
        ("X > Y or Z == 3", "True"),
        ("not (X > Y)", "True"),
        ("1 < X < 10", "True"),
        ("'big' if X > 10 else 'small'", "'small'"),
        ("'big' if X > 10 else 'medium' if X > 5 else 'small'", "'small'"),
        ("'big' if X > 3 else 'medium' if X > 5 else 'small'", "'big'"),
    ],
)
def test_correct_answers(expr, expected):
    ok, text = evaluate_text(expr, V)
    assert ok
    assert text == expected


def test_divide_by_zero_message():
    ok, text = evaluate_text("X / 0", V)
    assert not ok
    assert text == "Cannot divide by zero"


def test_if_else_protects_against_zero():
    ok, text = evaluate_text(
        "(X + Y) // Z if Z != 0 else 'no friends'", {"X": 5, "Y": 7, "Z": 0}
    )
    assert ok
    assert text == "'no friends'"


@pytest.mark.parametrize(
    "expr",
    [
        "__import__('os')",
        "X.real",
        "lambda: 1",
        "[1, 2]",
        "open('x')",
        "9 ** 9 ** 9",
        "X + 'a'",
    ],
)
def test_unsafe_or_invalid_equations_are_refused(expr):
    ok, _ = evaluate_text(expr, V)
    assert not ok


def test_long_equation_is_refused():
    ok, _ = evaluate_text("1 + " * 100 + "1", V)
    assert not ok


def test_incomplete_equation_is_refused():
    ok, text = evaluate_text("(X + Y", V)
    assert not ok
    assert "not complete" in text


def test_every_preset_equation_works():
    for topic, equations in PRESETS.items():
        for expr in equations:
            ok, text = evaluate_text(expr, V)
            assert ok, f"{topic}: {expr} -> {text}"


from engine import (  # noqa: E402
    QUIZ_BANK,
    answers_match,
    correct_answer,
    make_quiz_question,
    working_steps,
)
import random  # noqa: E402


def test_steps_follow_order_of_operations():
    assert working_steps("2 + 3 * 4", {}) == ["3 * 4 = 12", "2 + 12 = 14"]


def test_steps_brackets_first():
    assert working_steps("(2 + 3) * 4", {}) == ["2 + 3 = 5", "5 * 4 = 20"]


def test_steps_use_xyz_values():
    assert working_steps("(X + Y) * Z", V) == ["5 + 7 = 12", "12 * 3 = 36"]


def test_steps_empty_for_comparisons():
    assert working_steps("X > Y and Z != 0", V) == []


def test_quiz_answers_match_to_two_decimals():
    assert answers_match(0.71, 5 / 7)
    assert not answers_match(0.7, 5 / 7)
    assert answers_match(12, 12.0)


def test_quiz_bank_questions_are_safe_and_numeric():
    rng = random.Random(1)
    for _ in range(200):
        expression, values = make_quiz_question(rng)
        assert expression in QUIZ_BANK
        assert all(1 <= values[k] <= 12 for k in "XYZ")
        assert isinstance(correct_answer(expression, values), (int, float))
