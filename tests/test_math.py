import pytest

from app.math_engine import calculate


def test_simple_calc():
    res = calculate("2 + 2")
    assert "4" in res["result"]


def test_power_functions_and_symbols():
    assert "8" in calculate("2^3")["result"]
    assert "8" in calculate("2**3")["result"]
    assert "3" in calculate("sqrt(9)")["result"]
    assert calculate("2.5+1")["numeric"] is not None
    assert calculate("sin(pi/2)")["result"] in {"1", "1.0"}
    assert calculate("x + 1", {"x": 2})["result"] == "3"


@pytest.mark.parametrize(
    "payload",
    [
        "__import__('math').sqrt(9)",
        "().__class__",
        "eval('1+1')",
        "print(1)",
        "1+1; 2+2",
        "'hello' + 'world'",
    ],
)
def test_rejects_python_evaluation(payload):
    with pytest.raises(ValueError, match="arithmetic"):
        calculate(payload)
