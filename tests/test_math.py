from app.math_engine import calculate

def test_simple_calc():
    res = calculate("2 + 2")
    assert "4" in res["result"]
