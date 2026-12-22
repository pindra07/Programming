from dataclasses import dataclass
from enum import Enum, auto

# ==========================================
# 1. LEXER (Tokenization)
# ==========================================

class TokenType(Enum):
    NUMBER = auto()
    PLUS = auto()
    MINUS = auto()
    MUL = auto()
    DIV = auto()
    LPAREN = auto()
    RPAREN = auto()
    EOF = auto()

@dataclass
class Token:
    type: TokenType
    value: str

class Lexer:
    def __init__(self, text: str):
        self.text = text
        self.pos = 0

    def next_token(self) -> Token:
        while self.pos < len(self.text):
            ch = self.text[self.pos]

            # Skip whitespace
            if ch.isspace():
                self.pos += 1
                continue

            # Parse numbers (integers and decimals)
            if ch.isdigit() or ch == '.':
                start = self.pos
                while self.pos < len(self.text) and (self.text[self.pos].isdigit() or self.text[self.pos] == '.'):
                    self.pos += 1
                return Token(TokenType.NUMBER, self.text[start:self.pos])

            self.pos += 1
            match ch:
                case '+': return Token(TokenType.PLUS, '+')
                case '-': return Token(TokenType.MINUS, '-')
                case '*': return Token(TokenType.MUL, '*')
                case '/': return Token(TokenType.DIV, '/')
                case '(': return Token(TokenType.LPAREN, '(')
                case ')': return Token(TokenType.RPAREN, ')')
                case _: raise SyntaxError(f"Unexpected character: {ch}")

        return Token(TokenType.EOF, "")


# ==========================================
# 2. AST NODES
# ==========================================

class Expr:
    def eval(self) -> float:
        raise NotImplementedError

@dataclass
class NumberNode(Expr):
    value: float

    def eval(self) -> float:
        return self.value

@dataclass
class BinaryOpNode(Expr):
    left: Expr
    op: TokenType
    right: Expr

    def eval(self) -> float:
        left_val = self.left.eval()
        right_val = self.right.eval()

        match self.op:
            case TokenType.PLUS:
                return left_val + right_val
            case TokenType.MINUS:
                return left_val - right_val
            case TokenType.MUL:
                return left_val * right_val
            case TokenType.DIV:
                if right_val == 0:
                    raise ZeroDivisionError("Division by zero")
                return left_val / right_val
            case _:
                raise ValueError(f"Unknown operator: {self.op}")


# ==========================================
# 3. PARSER (Recursive Descent)
# ==========================================

class Parser:
    def __init__(self, lexer: Lexer):
        self.lexer = lexer
        self.current = self.lexer.next_token()

    def eat(self, expected_type: TokenType):
        if self.current.type == expected_type:
            self.current = self.lexer.next_token()
        else:
            raise SyntaxError(f"Expected {expected_type}, got {self.current.type}")

    # Lowest precedence: + and -
    def parse(self) -> Expr:
        node = self.term()

        while self.current.type in (TokenType.PLUS, TokenType.MINUS):
            op = self.current.type
            self.eat(op)
            node = BinaryOpNode(left=node, op=op, right=self.term())

        return node

    # Higher precedence: * and /
    def term(self) -> Expr:
        node = self.factor()

        while self.current.type in (TokenType.MUL, TokenType.DIV):
            op = self.current.type
            self.eat(op)
            node = BinaryOpNode(left=node, op=op, right=self.factor())

        return node

    # Highest precedence: numbers and parentheses
    def factor(self) -> Expr:
        tok = self.current

        if tok.type == TokenType.NUMBER:
            self.eat(TokenType.NUMBER)
            return NumberNode(value=float(tok.value))

        if tok.type == TokenType.LPAREN:
            self.eat(TokenType.LPAREN)
            node = self.parse()  # Recursively parse inner expression
            self.eat(TokenType.RPAREN)
            return node

        raise SyntaxError(f"Unexpected token in factor: {tok.type}")


# ==========================================
# 4. EXECUTION
# ==========================================

if __name__ == "__main__":
    expression = "3 + 5 * (10 - 4) / 2"

    lexer = Lexer(expression)
    parser = Parser(lexer)
    ast = parser.parse()

    print(f"Expression: {expression}")
    print(f"AST Structure: {ast}")
    print(f"Result: {ast.eval()}")  # Output: 18.0
