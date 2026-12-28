import ast

from sympy import Float, Integer, N, simplify, symbols

_BINOPS = {
    ast.Add: lambda a, b: a + b,
    ast.Sub: lambda a, b: a - b,
    ast.Mult: lambda a, b: a * b,
    ast.Div: lambda a, b: a / b,
    ast.Pow: lambda a, b: a ** b,
    ast.Mod: lambda a, b: a % b,
}
_UNARYOPS = {
    ast.UAdd: lambda a: a,
    ast.USub: lambda a: -a,
}


def _to_sympy(node, allowed_names):
    if isinstance(node, ast.Expression):
        return _to_sympy(node.body, allowed_names)
    if isinstance(node, ast.Constant):
        if isinstance(node.value, bool) or not isinstance(node.value, (int, float)):
            raise ValueError("Only numeric literals are allowed")
        if isinstance(node.value, int):
            return Integer(node.value)
        return Float(node.value)
    if isinstance(node, ast.Name):
        if node.id not in allowed_names:
            raise ValueError(f"Unknown symbol: {node.id}")
        return symbols(node.id)
    if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARYOPS:
        return _UNARYOPS[type(node.op)](_to_sympy(node.operand, allowed_names))
    if isinstance(node, ast.BinOp) and type(node.op) in _BINOPS:
        return _BINOPS[type(node.op)](
            _to_sympy(node.left, allowed_names),
            _to_sympy(node.right, allowed_names),
        )
    raise ValueError("Unsupported or unsafe expression")


def calculate(expression: str, inputs: dict = None):
    """Perform deterministic calculation with SymPy. Returns formula, inputs, result."""
    if not isinstance(expression, str) or not expression.strip():
        raise ValueError("Expression is required")
    allowed_names = set((inputs or {}).keys())
    try:
        tree = ast.parse(expression, mode="eval")
    except SyntaxError as exc:
        raise ValueError("Invalid expression") from exc
    expr = _to_sympy(tree, allowed_names)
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
