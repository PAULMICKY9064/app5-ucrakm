from sympy import symbols, simplify, N, sympify
import json

def calculate(expression: str, inputs: dict = None):
    """Perform deterministic calculation with SymPy. Returns formula, inputs, result."""
    expr = sympify(expression)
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
