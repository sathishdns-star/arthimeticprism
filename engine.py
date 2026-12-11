"""Safe arithmetic engine for Arithmetic Prism.

This file has no Streamlit code, so it can be tested on its own.
It only works with numbers, X/Y/Z, operators, comparisons, and/or/not,
if/else, text in quotes, and brackets. Anything else is refused.
"""

import ast
import math
import operator

# ----- Limits (keep the app fast and safe) -----
MAX_EXPONENT = 1000             # stops huge powers such as 9 ** 9 ** 9
MAX_EXPRESSION_LENGTH = 200     # characters in one equation
MAX_EXPRESSIONS = 20            # equations shown at once
MAX_INPUT_NUMBER = 1_000_000_000  # largest value allowed in X, Y or Z

BINARY_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}

COMPARE_OPS = {
    ast.Eq: operator.eq,
    ast.NotEq: operator.ne,
    ast.Lt: operator.lt,
    ast.LtE: operator.le,
    ast.Gt: operator.gt,
    ast.GtE: operator.ge,
}

# Preset equations, grouped by topic
PRESETS = {
    "Basics": ["X + Y", "X - Y", "X * Y", "X / Y", "X // Y", "X % Y", "X ** 2"],
    "Combined": ["(X + Y) * Z", "X + Y * Z", "(X + Y) // Z", "(X + Y) % Z"],
    "Logic": ["X > Y and Z != 0", "X > 10 or Y > 10", "not (X > Y)"],
    "If / else": [
        "'big' if X > 10 else 'small'",
        "'big' if X > 10 else 'medium' if X > 5 else 'small'",
    ],
}


def evaluate(node, values):
    """Work out the answer for one parsed equation.

    Raises ValueError for anything that is not allowed.
    Raises ZeroDivisionError when dividing by zero.
    """
    if isinstance(node, ast.Expression):
        return evaluate(node.body, values)

    if isinstance(node, ast.BinOp) and type(node.op) in BINARY_OPS:
        left = evaluate(node.left, values)
        right = evaluate(node.right, values)
        if isinstance(node.op, ast.Pow) and abs(right) > MAX_EXPONENT:
            raise ValueError("The power is too large.")
        return BINARY_OPS[type(node.op)](left, right)

    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
        return not evaluate(node.operand, values)

    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
        sign = 1 if isinstance(node.op, ast.UAdd) else -1
        return sign * evaluate(node.operand, values)

    if isinstance(node, ast.Compare):
        left = evaluate(node.left, values)
        for op, comparator in zip(node.ops, node.comparators):
            if type(op) not in COMPARE_OPS:
                raise ValueError("That comparison is not allowed.")
            right = evaluate(comparator, values)
            if not COMPARE_OPS[type(op)](left, right):
                return False
            left = right
        return True

    if isinstance(node, ast.BoolOp):
        # Works like Python: returns the value that decided the answer.
        result = None
        for part in node.values:
            result = evaluate(part, values)
            if isinstance(node.op, ast.And) and not result:
                return result
            if isinstance(node.op, ast.Or) and result:
                return result
        return result

    if isinstance(node, ast.IfExp):
        # Only the chosen side is worked out.
        if evaluate(node.test, values):
            return evaluate(node.body, values)
        return evaluate(node.orelse, values)

    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float, bool, str)):
        return node.value

    if isinstance(node, ast.Name) and node.id in values:
        return values[node.id]

    raise ValueError(
        "Use only X, Y, Z, numbers, text, + - * / // % **, "
        "comparisons, and/or/not, if/else, and ( )."
    )


def format_result(value):
    """Show numbers with 2 decimal places, booleans as True/False, text in quotes."""
    if isinstance(value, bool):
        return str(value)
    if isinstance(value, (int, float)):
        try:
            if isinstance(value, float) and (math.isinf(value) or math.isnan(value)):
                return "Too large to show"
            return f"{value:.2f}"
        except OverflowError:
            return "Too large to show"
    return repr(value)


def evaluate_text(expression, values):
    """Evaluate one equation written as text.

    Returns (True, answer_text) on success, or (False, friendly_message).
    """
    expression = expression.strip()
    if len(expression) > MAX_EXPRESSION_LENGTH:
        return False, f"Keep each equation under {MAX_EXPRESSION_LENGTH} characters."
    try:
        tree = ast.parse(expression, mode="eval")
        value = evaluate(tree, values)
    except ZeroDivisionError:
        return False, "Cannot divide by zero"
    except SyntaxError:
        return False, "This equation is not complete. Check the brackets and signs."
    except RecursionError:
        return False, "This equation has too many brackets inside brackets."
    except OverflowError:
        return False, "The answer is too large to show."
    except (ValueError, TypeError) as error:
        return False, str(error)
    return True, format_result(value)


# ----- Step-by-step working -----
SYMBOLS = {
    ast.Add: "+",
    ast.Sub: "-",
    ast.Mult: "*",
    ast.Div: "/",
    ast.FloorDiv: "//",
    ast.Mod: "%",
    ast.Pow: "**",
}


def _show(value):
    """Short, readable number for a step line."""
    if isinstance(value, float) and not value.is_integer():
        return f"{value:.4f}".rstrip("0")
    if isinstance(value, float):
        return str(int(value))
    return str(value)


def working_steps(expression, values):
    """List the arithmetic steps in the order Python works them out.

    Example: "2 + 3 * 4" gives ["3 * 4 = 12", "2 + 12 = 14"].
    Only call this after evaluate_text has succeeded for the same equation.
    """
    tree = ast.parse(expression.strip(), mode="eval").body
    steps = []

    def walk(node):
        if isinstance(node, ast.BinOp) and type(node.op) in BINARY_OPS:
            walk(node.left)
            walk(node.right)
            left = evaluate(node.left, values)
            right = evaluate(node.right, values)
            result = BINARY_OPS[type(node.op)](left, right)
            steps.append(f"{_show(left)} {SYMBOLS[type(node.op)]} {_show(right)} = {_show(result)}")

    walk(tree)
    return steps


# ----- Quiz helpers -----
QUIZ_BANK = [
    "X + Y * Z",
    "(X + Y) * Z",
    "X * Y - Z",
    "(X - Y) * Z",
    "X ** 2 + Y",
    "X - Y * Z",
    "(X + Y) // Z",
    "X % Y * Z",
    "X // Y + Z",
    "X * Y + Z * X",
]


def make_quiz_question(rng):
    """Pick a random equation and random numbers from 1 to 12 for X, Y and Z."""
    expression = rng.choice(QUIZ_BANK)
    values = {"X": rng.randint(1, 12), "Y": rng.randint(1, 12), "Z": rng.randint(1, 12)}
    return expression, values


def correct_answer(expression, values):
    return evaluate(ast.parse(expression, mode="eval"), values)


def answers_match(guess, correct):
    """Two decimal places, the same way answers are shown."""
    return round(float(guess), 2) == round(float(correct), 2)
