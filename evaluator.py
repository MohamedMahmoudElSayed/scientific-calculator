# evaluator.py
from asteval import Interpreter
import math

# Create an interpreter with a safe namespace
allowed_symbols = {
    'pi': math.pi,
    'e': math.e,
    'tau': math.tau,
    'sin': math.sin,
    'cos': math.cos,
    'tan': math.tan,
    'sqrt': math.sqrt,
    'log': math.log,
    'log10': math.log10,
    'log1p': math.log1p,
    'exp': math.exp,
    'expm1': math.expm1,
    'gamma': math.gamma,
    'lgamma': math.lgamma,
    'degrees': math.degrees,
    'radians': math.radians,
    'sinh': math.sinh,
    'cosh': math.cosh,
    'tanh': math.tanh,
    'asinh': math.asinh,
    'acosh': math.acosh,
    'atanh': math.atanh
}

aeval = Interpreter(usersyms=allowed_symbols, minimal=True)

def safe_eval(expr: str):
    """Evaluate mathematical expression safely."""
    try:
        result = aeval(expr)
        if aeval.error:
            raise Exception(str(aeval.error[0]))
        return result
    except Exception as ex:
        return f"Error: {str(ex)}"
