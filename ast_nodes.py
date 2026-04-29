# =============================================================================
# ast_nodes.py - Nodos del Árbol Sintáctico Abstracto
# Gramática: expresiones matemáticas con +, -, *, /, ^, funciones
# =============================================================================

class Node:
    def children(self): return []

    def _lines(self, prefix, is_last):
        conn = "`-- " if is_last else "|-- "
        ext  = "    " if is_last else "|   "
        result = [prefix + conn + self.label()]
        kids = [c for c in self.children() if c is not None]
        for i, child in enumerate(kids):
            result += child._lines(prefix + ext, i == len(kids) - 1)
        return result

    def tree_str(self):
        lines = [self.label()]
        kids = [c for c in self.children() if c is not None]
        for i, child in enumerate(kids):
            lines += child._lines("", i == len(kids) - 1)
        return "\n".join(lines)


class NumberNode(Node):
    def __init__(self, value, col=0):
        self.value = value
        self.col   = col
    def label(self):
        return f"NUM: {self.value}"
    def __repr__(self):
        return f"Num({self.value})"


class VarNode(Node):
    def __init__(self, name, col=0):
        self.name = name
        self.col  = col
    def label(self):
        return f"VAR: {self.name}"
    def __repr__(self):
        return f"Var({self.name})"


class BinOpNode(Node):
    def __init__(self, op, left, right):
        self.op    = op
        self.left  = left
        self.right = right
    def label(self):
        return f"BINOP: '{self.op}'"
    def children(self):
        return [self.left, self.right]
    def __repr__(self):
        return f"BinOp({self.op}, {self.left}, {self.right})"


class UnaryOpNode(Node):
    def __init__(self, op, operand):
        self.op      = op
        self.operand = operand
    def label(self):
        return f"UNOP: '{self.op}'"
    def children(self):
        return [self.operand]
    def __repr__(self):
        return f"UnaryOp({self.op}, {self.operand})"


class FuncNode(Node):
    def __init__(self, name, arg, col=0):
        self.name = name
        self.arg  = arg
        self.col  = col
    def label(self):
        return f"FUNC: {self.name}(...)"
    def children(self):
        return [self.arg]
    def __repr__(self):
        return f"Func({self.name}, {self.arg})"
