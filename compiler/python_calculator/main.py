from dataclasses import dataclass
from enum import Enum, auto


# Lexer (Tokenization)
class TokenType(Enum):
    NUM = auto()
    ADD = auto()
    SUB = auto()
    MUL = auto()
    DIV = auto()
    LBRACKET = auto()
    RBRACKET = auto()
    EOF = auto()  # End of File

@dataclass
class Token:
    type: TokenType
    value: str


class Lexer:
    def __init__(self, text: str):
        self.text = text
        self.pos = 0

    def next_token(self) -> Token:
        print(self.pos)
        while self.pos < len(self.text):
            # each character walkthrough
            ch = self.text[self.pos]
            if ch.isspace():
                self.pos += 1
                continue
            
