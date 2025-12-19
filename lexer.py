from dataclasses import dataclass
from typing import List
from errors import UCLSyntaxError

KEYWORDS = {"var", "dict"}

SINGLE_CHARS = {
    "{": "LBRACE", "}": "RBRACE",
    "(": "LPAREN", ")": "RPAREN",
    "[": "LBRACKET", "]": "RBRACKET",
    "=": "EQUAL", ",": "COMMA",
    ".": "DOT", "+": "PLUS",
    "^": "CARET"
}

@dataclass
class Token:
    kind: str
    value: str
    line: int
    col: int


def tokenize(text: str) -> List[Token]:
    tokens = []
    i = 0
    line = col = 1

    def cur():
        return text[i] if i < len(text) else "\0"

    def advance():
        nonlocal i, line, col
        if cur() == "\n":
            line += 1
            col = 1
        else:
            col += 1
        i += 1

    while i < len(text):
        c = cur()

        if c.isspace():
            advance()
            continue

        if c == "%":  # comment
            while cur() != "\n" and cur() != "\0":
                advance()
            continue

        if c in SINGLE_CHARS:
            tokens.append(Token(SINGLE_CHARS[c], c, line, col))
            advance()
            continue

        if c == "'":  # string
            start_line, start_col = line, col
            advance()
            s = ""
            while cur() != "'":
                if cur() in "\n\0":
                    raise UCLSyntaxError("незакрытая строка", start_line, start_col)
                s += cur()
                advance()
            advance()
            tokens.append(Token("STRING", s, start_line, start_col))
            continue

        if c == "0" and text[i+1:i+2] in ("b", "B"):
            start_line, start_col = line, col
            j = i + 2
            while j < len(text) and text[j] in "01":
                j += 1
            if j == i + 2:
                raise UCLSyntaxError("некорректное двоичное число", line, col)
            tokens.append(Token("NUMBER", text[i:j], start_line, start_col))
            while i < j:
                advance()
            continue

        if c.isalpha():
            start_line, start_col = line, col
            s = ""
            while cur().isalnum():
                s += cur()
                advance()
            kind = "KW" if s in KEYWORDS else "NAME"
            tokens.append(Token(kind, s, start_line, start_col))
            continue

        raise UCLSyntaxError(f"неожиданный символ '{c}'", line, col)

    tokens.append(Token("EOF", "", line, col))
    return tokens
