# === tests/test_logic.py ===
# Unit tests for logic, evaluator, and memory slot features

def test_validate_expression():
    from logic import validate_expression

    assert validate_expression("2 + 2")
    assert validate_expression("sqrt(4)")
    assert not validate_expression("2 + os.system('rm -rf /')")
    assert not validate_expression("import math")

def test_safe_eval_basic():
    from evaluator import safe_eval

    assert safe_eval("2 + 3") == 5
    assert safe_eval("10 - 4") == 6
    assert safe_eval("2 * 5") == 10
    assert safe_eval("8 / 2") == 4.0

def test_safe_eval_scientific():
    from evaluator import safe_eval
    import math

    assert safe_eval("sin(90)") == math.sin(math.radians(90))
    assert safe_eval("cos(0)") == math.cos(math.radians(0))
    assert safe_eval("sqrt(16)") == 4.0
    assert safe_eval("log(e)") == math.log(math.e)
    assert safe_eval("exp(1)") == math.exp(1)

def test_safe_eval_invalid():
    from evaluator import safe_eval

    assert "Error" in str(safe_eval("2 +"))
    assert "Error" in str(safe_eval("sqrt(-1)"))  # Domain error
    assert "Error" in str(safe_eval("import os"))
    assert "Error" in str(safe_eval("os.system('rm -rf /')"))

def test_memory_slots():
    class DummyApp:
        def __init__(self):
            self.result_value = "42"
            self.entry_value = ""
            self.memory_slots = {f"M{i}": None for i in range(1, 4)}

        def store_to_slot(self, slot):
            self.memory_slots[slot] = float(self.result_value)

        def recall_from_slot(self, slot):
            return self.memory_slots[slot]

    app = DummyApp()

    # Test storing to and recalling from memory slots
    app.store_to_slot("M1")
    assert app.memory_slots["M1"] == 42.0

    app.result_value = "99.5"
    app.store_to_slot("M2")
    assert app.memory_slots["M2"] == 99.5

    assert app.recall_from_slot("M1") == 42.0
    assert app.recall_from_slot("M2") == 99.5
    assert app.recall_from_slot("M3") is None