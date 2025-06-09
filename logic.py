# === logic.py ===
# Logic helpers for formatting or transforming expressions

import re

history = []
memory = 0.0

def validate_expression(expr: str) -> bool:
    pattern = r"^[\d\s\+\-\*/\(\)\.a-zA-Z_]+$"
    return bool(re.match(pattern, expr))

def add_to_history(expression: str):
    if expression and expression not in history:
        history.append(expression)


def get_history():
    return history[-10:]


def set_memory(value):
    global memory
    memory = value


def get_memory():
    return memory
