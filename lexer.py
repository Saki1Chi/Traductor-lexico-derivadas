# =============================================================================
# lexer.py - Análisis Léxico
# Entrada: expresión matemática en texto (ej. "3*x^2 + sin(x) - 1")
# Tokens: NUMBER, ID, operadores, paréntesis
# =============================================================================
from enum import Enum

class TT(Enum):
    NUMBER = 'NUMBER'   # 3, 3.14
    ID     = 'ID'       # x, y, sin, cos, ...
    PLUS   = '+'
    MINUS  = '-'
    MUL    = '*'
    DIV    = '/'
    POW    = '^'
    LPAREN = '('
    RPAREN = ')'
    EOF    = 'EOF'

# Funciones matemáticas reconocidas
FUNCTIONS = {'sin', 'cos', 'tan', 'ln', 'log', 'exp', 'sqrt',
             'asin', 'acos', 'atan', 'abs', 'cot', 'sec', 'csc'}

class Token:
    def __init__(self, type, value, col):
        self.type  = type
        self.value = value
        self.col   = col

    def __repr__(self):
        return f"Token({self.type.name:<8} {str(self.value):<12} col={self.col})"


class LexerError(Exception): pass


class Lexer:
    def __init__(self, source):
        self.src = source
        self.pos = 0

    def _peek(self, offset=0):
        i = self.pos + offset
        return self.src[i] if i < len(self.src) else None

    def _advance(self):
        ch = self.src[self.pos]; self.pos += 1; return ch

    def _skip_ws(self):
        while self.pos < len(self.src) and self.src[self.pos] in ' \t\n\r':
            self.pos += 1

    def _read_number(self):
        start = self.pos
        while self.pos < len(self.src) and self.src[self.pos].isdigit():
            self.pos += 1
        if self.pos < len(self.src) and self.src[self.pos] == '.':
            self.pos += 1
            while self.pos < len(self.src) and self.src[self.pos].isdigit():
                self.pos += 1
        raw = self.src[start:self.pos]
        val = float(raw) if '.' in raw else int(raw)
        return Token(TT.NUMBER, val, start)

    def _read_id(self):
        start = self.pos
        while self.pos < len(self.src) and (self.src[self.pos].isalnum() or self.src[self.pos] == '_'):
            self.pos += 1
        name = self.src[start:self.pos]
        return Token(TT.ID, name, start)

    def tokenize(self):
        tokens = []
        while True:
            self._skip_ws()
            if self.pos >= len(self.src):
                tokens.append(Token(TT.EOF, 'EOF', self.pos))
                break
            col = self.pos
            ch  = self._peek()

            if ch.isdigit() or (ch == '.' and self._peek(1) and self._peek(1).isdigit()):
                tokens.append(self._read_number())
            elif ch.isalpha() or ch == '_':
                tokens.append(self._read_id())
            elif ch == '+': self._advance(); tokens.append(Token(TT.PLUS,   '+', col))
            elif ch == '-': self._advance(); tokens.append(Token(TT.MINUS,  '-', col))
            elif ch == '*':
                self._advance()
                if self._peek() == '*':          # ** → potencia (estilo Python/sympy)
                    self._advance()
                    tokens.append(Token(TT.POW, '**', col))
                else:
                    tokens.append(Token(TT.MUL, '*', col))
            elif ch == '/': self._advance(); tokens.append(Token(TT.DIV,    '/', col))
            elif ch == '^': self._advance(); tokens.append(Token(TT.POW,    '^', col))
            elif ch == '(': self._advance(); tokens.append(Token(TT.LPAREN, '(', col))
            elif ch == ')': self._advance(); tokens.append(Token(TT.RPAREN, ')', col))
            else:
                raise LexerError(f"Col {col}: carácter inesperado '{ch}'")
        return tokens
