from pathlib import Path

import pytest

from app.math_engine import calculate


def test_simple_calc():
    res = calculate("2 + 2")
    assert "4" in res["result"]


def test_symbol_substitution():
    res = calculate("x + 3", {"x": 2})
    assert "5" in res["result"]


def test_rejects_python_evaluation(tmp_path: Path):
    marker = tmp_path / "executed"
    payload = f"__import__('pathlib').Path({str(marker)!r}).write_text('pwned')"
    with pytest.raises(ValueError):
        calculate(payload)
    assert not marker.exists()
