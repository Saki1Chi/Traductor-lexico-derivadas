# =============================================================================
# parser.py - Análisis Sintáctico (Descenso Recursivo)
# Gramática (precedencia correcta para matemáticas):
#
#   expr    → term   (('+' | '-') term)*
#   term    → unary  (('*' | '/') unary)*   + multiplicación implícita
#   unary   → '-' unary | '+' unary | factor
#   factor  → primary ('^' unary)?          ← asociatividad derecha
#   primary → '(' expr ')'
#           | NUMBER
#           | FUNC '(' expr ')'             ← solo funciones conocidas
#           | ID
#
# Multiplicación implícita: 2x, (x+1)(x-1), sin(x)cos(x), 2(x+1)
# Precedencia correcta: -x^2 = -(x^2), no (-x)^2
# =============================================================================
from lexer import TT, FUNCTIONS
from ast_nodes import NumberNode, VarNode, BinOpNode, UnaryOpNode, FuncNode


class ParseError(Exception): pass


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos    = 0

    # ── utilidades ────────────────────────────────────────────────────────────
    def cur(self):   return self.tokens[self.pos]
    def check(self, *types): return self.cur().type in types

    def match(self, *types):
        if self.check(*types):
            t = self.cur(); self.pos += 1; return t
        return None

    def expect(self, ttype, msg=None):
        if self.cur().type == ttype:
            t = self.cur(); self.pos += 1; return t
        raise ParseError(
            msg or f"Col {self.cur().col}: se esperaba '{ttype.value}', "
                   f"encontrado '{self.cur().value}'"
        )

    def _starts_primary(self):
        """¿El token actual puede iniciar un operando?"""
        return self.check(TT.NUMBER, TT.ID, TT.LPAREN)

    # ── regla: expr ───────────────────────────────────────────────────────────
    def parse_expr(self):
        node = self._parse_term()
        while self.check(TT.PLUS, TT.MINUS):
            op = self.cur().value; self.pos += 1
            node = BinOpNode(op, node, self._parse_term())
        return node

    # ── regla: term (con multiplicación implícita) ────────────────────────────
    def _parse_term(self):
        node = self._parse_unary()
        while True:
            if self.check(TT.MUL, TT.DIV):
                op = self.cur().value; self.pos += 1
                node = BinOpNode(op, node, self._parse_unary())
            elif self._starts_primary():
                # multiplicación implícita: 2x, (x+1)(x-1), sin(x)cos(x)
                node = BinOpNode('*', node, self._parse_unary())
            else:
                break
        return node

    # ── regla: unary ──────────────────────────────────────────────────────────
    # El unario está ENCIMA de factor → -x^2 = -(x^2) [correcto]
    def _parse_unary(self):
        if self.match(TT.MINUS):
            return UnaryOpNode('-', self._parse_unary())
        if self.match(TT.PLUS):
            return self._parse_unary()
        return self._parse_factor()

    # ── regla: factor (potencia, asociativa a la derecha) ─────────────────────
    def _parse_factor(self):
        base = self._parse_primary()
        if self.match(TT.POW):
            exp = self._parse_unary()    # permite -1 como exponente
            return BinOpNode('^', base, exp)
        return base

    # ── regla: primary ────────────────────────────────────────────────────────
    def _parse_primary(self):
        # paréntesis
        if self.match(TT.LPAREN):
            expr = self.parse_expr()
            self.expect(TT.RPAREN, "Se esperaba ')' para cerrar paréntesis")
            return expr

        # número
        if self.check(TT.NUMBER):
            t = self.cur(); self.pos += 1
            return NumberNode(t.value, t.col)

        # identificador: función conocida o variable/constante
        if self.check(TT.ID):
            t = self.cur(); self.pos += 1
            # solo es llamada a función si el nombre está en FUNCTIONS
            if t.value in FUNCTIONS and self.match(TT.LPAREN):
                arg = self.parse_expr()
                self.expect(TT.RPAREN, f"Se esperaba ')' después del argumento de {t.value}()")
                return FuncNode(t.value, arg, t.col)
            return VarNode(t.value, t.col)

        raise ParseError(
            f"Col {self.cur().col}: operando inesperado '{self.cur().value}'"
        )

    # ── punto de entrada ──────────────────────────────────────────────────────
    def parse(self):
        tree = self.parse_expr()
        self.expect(TT.EOF, "Caracteres inesperados al final de la expresión")
        return tree
