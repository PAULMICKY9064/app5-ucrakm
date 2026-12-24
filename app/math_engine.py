import re

import sympy
from sympy import N, simplify, symbols
from sympy.parsing.sympy_parser import convert_xor, parse_expr, standard_transformations

# Digits, names, arithmetic, parentheses, decimals, commas, percent, and ^.
_EXPRESSION_RE = re.compile(r"^[0-9A-Za-z_+\-*/().,\s^%]+$")
_TRANSFORMATIONS = standard_transformations + (convert_xor,)

# parse_expr() evals against this namespace. Builtins stay empty so names like
# exit(), help(), and globals() cannot run as Python.
_SYMPY_GLOBALS = {
    name: getattr(sympy, name) for name in dir(sympy) if not name.startswith("_")
}
_SYMPY_GLOBALS["__builtins__"] = {}

_ALLOWED_NAMES = {
    "sin", "cos", "tan", "asin", "acos", "atan",
    "sinh", "cosh", "tanh", "asinh", "acosh", "atanh",
    "sqrt", "cbrt", "log", "ln", "exp",
    "Abs", "abs", "sign",
    "pi", "E", "e", "I", "oo",
    "Max", "Min", "max", "min",
    "floor", "ceiling", "ceil",
    "factorial", "gamma",
    "re", "im", "arg", "conjugate",
}


def _validate_expression(expression: str) -> str:
    """Reject anything that is not a plain arithmetic expression.

    sympy.sympify/parse_expr evaluate Python, so untrusted calculator input
    must be restricted before parsing.
    """
    expression = (expression or "").strip()
    if not expression:
        raise ValueError("Expression is empty")
    if len(expression) > 500:
        raise ValueError("Expression is too long")
    if not _EXPRESSION_RE.fullmatch(expression):
        raise ValueError("Only arithmetic expressions are allowed")
    if "__" in expression:
        raise ValueError("Only arithmetic expressions are allowed")

    without_decimals = re.sub(r"\d+\.\d+", "", expression)
    without_decimals = re.sub(r"(?<!\d)\.\d+", "", without_decimals)
    if "." in without_decimals:
        raise ValueError("Only arithmetic expressions are allowed")

    for name in re.findall(r"[A-Za-z_][A-Za-z0-9_]*", expression):
        if name not in _ALLOWED_NAMES and len(name) != 1:
            raise ValueError("Only arithmetic expressions are allowed")
    return expression


def calculate(expression: str, inputs: dict = None):
    """Perform deterministic calculation with SymPy. Returns formula, inputs, result."""
    expression = _validate_expression(expression)
    expr = parse_expr(
        expression,
        local_dict={},
        global_dict=_SYMPY_GLOBALS,
        transformations=_TRANSFORMATIONS,
        evaluate=True,
    )
    if inputs:
        subs = {symbols(k): v for k, v in inputs.items()}
        result = expr.subs(subs)
    else:
        result = expr
    simplified = simplify(result)
    numeric = N(simplified) if simplified.is_number else None
    return {
        "formula": str(expr),
        "inputs": inputs or {},
        "result": str(simplified),
        "numeric": str(numeric) if numeric else None
    }
