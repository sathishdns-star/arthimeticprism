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
