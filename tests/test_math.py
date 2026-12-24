import pytest

from app.math_engine import calculate


def test_simple_calc():
    res = calculate("2 + 2")
    assert "4" in res["result"]


def test_power_and_functions():
    assert "8" in calculate("2^3")["result"]
    assert "3" in calculate("sqrt(9)")["result"]
    assert calculate("2.5+1")["numeric"] is not None


@pytest.mark.parametrize(
    "payload",
    [
        "__import__('os').system('id')",
        "__import__('os').getcwd()",
        "open('/etc/passwd').read()",
        "().__class__",
        "calculate __import__('os').system('id')",
        "exit()",
        "help()",
        "globals()",
        "locals()",
        "print(1)",
        "breakpoint()",
    ],
)
def test_rejects_python_code_execution(payload):
    with pytest.raises(ValueError, match="arithmetic"):
        calculate(payload)


def test_exit_does_not_terminate_interpreter():
    with pytest.raises(ValueError, match="arithmetic"):
        calculate("exit()")
