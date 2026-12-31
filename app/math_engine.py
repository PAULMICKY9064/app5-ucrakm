import ast
import operator

import sympy
from sympy import N, simplify, symbols

# Calculator input is untrusted. Parse with ast and evaluate only a
# whitelist of arithmetic nodes so Python code cannot run.

_ALLOWED_FUNCS = {
    "sin": sympy.sin,
    "cos": sympy.cos,
    "tan": sympy.tan,
    "asin": sympy.asin,
    "acos": sympy.acos,
    "atan": sympy.atan,
    "sinh": sympy.sinh,
    "cosh": sympy.cosh,
    "tanh": sympy.tanh,
    "sqrt": sympy.sqrt,
    "cbrt": sympy.cbrt,
    "log": sympy.log,
    "ln": sympy.log,
    "exp": sympy.exp,
    "Abs": sympy.Abs,
    "abs": sympy.Abs,
    "sign": sympy.sign,
    "Max": sympy.Max,
    "Min": sympy.Min,
    "max": sympy.Max,
    "min": sympy.Min,
    "floor": sympy.floor,
    "ceiling": sympy.ceiling,
    "ceil": sympy.ceiling,
    "factorial": sympy.factorial,
}

_ALLOWED_NAMES = {
    "pi": sympy.pi,
    "e": sympy.E,
    "E": sympy.E,
    "I": sympy.I,
    "oo": sympy.oo,
}

_BINOPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}

_UNARYOPS = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}

_MAX_EXPRESSION_LENGTH = 500
_MAX_POWER_EXPONENT = 10000


def _reject():
    raise ValueError("Only arithmetic expressions are allowed")


def _eval_node(node):
    if isinstance(node, ast.Expression):
        return _eval_node(node.body)

    if isinstance(node, ast.Constant):
        if isinstance(node.value, bool) or not isinstance(node.value, (int, float)):
            _reject()
        return sympy.Integer(node.value) if isinstance(node.value, int) else sympy.Float(node.value)

    if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARYOPS:
        return _UNARYOPS[type(node.op)](_eval_node(node.operand))

    if isinstance(node, ast.BinOp) and type(node.op) in _BINOPS:
        left = _eval_node(node.left)
        right = _eval_node(node.right)
        if isinstance(node.op, ast.Pow):
            try:
                exp = int(right)
            except (TypeError, ValueError):
                exp = None
            if exp is not None and abs(exp) > _MAX_POWER_EXPONENT:
                raise ValueError("Exponent is too large")
        return _BINOPS[type(node.op)](left, right)

    if isinstance(node, ast.Name):
        if node.id in _ALLOWED_NAMES:
            return _ALLOWED_NAMES[node.id]
        if node.id.isidentifier() and node.id.isalpha() and len(node.id) == 1:
            return symbols(node.id)
        _reject()

    if isinstance(node, ast.Call):
        if node.keywords or not isinstance(node.func, ast.Name):
            _reject()
        func = _ALLOWED_FUNCS.get(node.func.id)
        if func is None:
            _reject()
        return func(*[_eval_node(arg) for arg in node.args])

    _reject()


def _parse_expression(expression: str):
    expression = (expression or "").strip()
    if not expression:
        raise ValueError("Expression is empty")
    if len(expression) > _MAX_EXPRESSION_LENGTH:
        raise ValueError("Expression is too long")
    # Preserve calculator-style exponentiation used by the previous parser.
    expression = expression.replace("^", "**")
    try:
        tree = ast.parse(expression, mode="eval")
    except SyntaxError as exc:
        raise ValueError("Only arithmetic expressions are allowed") from exc
    return _eval_node(tree)


def calculate(expression: str, inputs: dict = None):
    """Perform deterministic calculation with SymPy. Returns formula, inputs, result."""
    expr = _parse_expression(expression)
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
