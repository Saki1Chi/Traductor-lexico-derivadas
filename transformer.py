# =============================================================================
# transformer.py - Transformación Bidireccional
#   Modo A (→): expresión f(x)  →  derivada f'(x)
#   Modo B (←): derivada f'(x) →  antiderivada F(x)  (módulo constante C)
# Convierte el AST propio a sympy, aplica diff / integrate, devuelve string.
#
# Constantes especiales: e → sp.E, pi → sp.pi
# =============================================================================
import sympy as sp
from ast_nodes import NumberNode, VarNode, BinOpNode, UnaryOpNode, FuncNode

class TransformError(Exception): pass

# Constantes reconocidas como símbolos matemáticos (no variables)
_CONSTANTS = {
    'e'  : sp.E,
    'pi' : sp.pi,
    'inf': sp.oo,
}

# Mapeo de funciones a objetos sympy
_FUNC_MAP = {
    'sin' : sp.sin,   'cos' : sp.cos,   'tan' : sp.tan,
    'asin': sp.asin,  'acos': sp.acos,  'atan': sp.atan,
    'ln'  : sp.ln,    'log' : sp.log,
    'exp' : sp.exp,   'sqrt': sp.sqrt,
    'abs' : sp.Abs,   'cot' : sp.cot,
    'sec' : sp.sec,   'csc' : sp.csc,
}


def ast_to_sympy(node, var='x'):
    """Convierte nuestro AST a una expresión sympy."""
    if isinstance(node, NumberNode):
        v = node.value
        return sp.Rational(v) if isinstance(v, int) else sp.Float(v)

    if isinstance(node, VarNode):
        # e y pi son constantes, no variables
        if node.name in _CONSTANTS:
            return _CONSTANTS[node.name]
        return sp.Symbol(node.name)

    if isinstance(node, UnaryOpNode):
        operand = ast_to_sympy(node.operand, var)
        return -operand if node.op == '-' else operand

    if isinstance(node, BinOpNode):
        L = ast_to_sympy(node.left,  var)
        R = ast_to_sympy(node.right, var)
        ops = {'+': L + R, '-': L - R, '*': L * R, '/': L / R, '^': L ** R}
        if node.op in ops:
            return ops[node.op]

    if isinstance(node, FuncNode):
        arg = ast_to_sympy(node.arg, var)
        fn  = _FUNC_MAP.get(node.name)
        if fn is None:
            raise TransformError(f"Función desconocida: '{node.name}'")
        return fn(arg)

    raise TransformError(f"Nodo AST no reconocido: {type(node).__name__}")


def _to_str(expr):
    return str(sp.simplify(expr))


def differentiate(ast, var='x'):
    """
    Modo directo: f(x) → f'(x).
    Devuelve (sympy_original, sympy_derivada, str_derivada).
    """
    x     = sp.Symbol(var)
    orig  = ast_to_sympy(ast, var)
    deriv = sp.simplify(sp.diff(orig, x))
    return orig, deriv, _to_str(deriv)


def integrate_expr(ast, var='x'):
    """
    Modo inverso: f'(x) → F(x) + C  (antiderivada indefinida).
    Devuelve (sympy_original, sympy_integral, str_integral).
    Lanza TransformError si la integral no tiene forma cerrada elemental.
    """
    x        = sp.Symbol(var)
    orig     = ast_to_sympy(ast, var)
    integral = sp.integrate(orig, x)

    # Detectar integrales no resueltas (sympy devuelve un objeto Integral)
    if integral.has(sp.Integral):
        raise TransformError(
            "Esta integral no tiene forma cerrada elemental.\n"
            "         Ejemplos sin solución exacta: exp(x^2), sin(x)/x, sin(sin(x))"
        )

    integral = sp.simplify(integral)
    return orig, integral, _to_str(integral) + " + C"
