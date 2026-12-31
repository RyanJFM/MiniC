"""TH1, part 1: the lexer (SPEC.md, section 1).

Write this by hand. You may ask the Stage 1 tutor to explain ideas,
but not to write the code. The AI-written version goes in a separate folder.
"""
from dataclasses import dataclass
import string
from .errors import MiniCError

KEYWORDS = {
    "int": "INT", "bool": "BOOL", "void": "VOID",
    "if": "IF", "else": "ELSE", "while": "WHILE",
    "return": "RETURN", "print": "PRINT",
    "true": "TRUE", "false": "FALSE",
}

ONE_CHARACTER = {
    "+": "PLUS", "-": "MINUS", "*": "STAR", "/": "SLASH", 
    "%": "PERCENT", "<": "LT", ">": "GT", "!": "NOT", "=": "ASSIGN",
    "(": "LPAREN", ")": "RPAREN", "{": "LBRACE", "}": "RBRACE", ";": "SEMI", ",": "COMMA"
}

TWO_CHARACTER = {
    "<=": "LE", ">=": "GE", "==": "EQ", "!=": "NE",
    "&&": "AND", "||": "OR"
}

@dataclass
class Token:
    kind: str      # e.g. "ID", "LE", "EOF"
    text: str      # the lexeme, e.g. "count", "<=", "" for EOF
    line: int      # line on which the token starts (from 1)


def tokenize(src: str) -> list[Token]:
    """Return the tokens of src, ending with an EOF token.

    Raise MiniCError(line, message) on the first lexical error.
    Remember the two rules: maximal munch, then keyword priority.
    """
    tokens = []
    i, line = 0, 1

    while i < len(src):
        character = src[i]
        # whitespace
        if (character == ' ') or (character in '\r\t'):
            i = i + 1
        # newline
        elif character == '\n':
            line = line + 1
            i = i + 1
        # find & read a word : which could be a keyword or a variable
        elif character in string.ascii_letters or character == '_':
            start = i
            while (i < len(src)) and ((src[i] in string.ascii_letters) or (src[i] in string.digits) or (src[i] == '_')):
                i = i + 1
            end = i

            lexeme = src[start:end]
            token_kind = KEYWORDS.get(lexeme, "ID")
            tokens.append(Token(token_kind, lexeme, line))

        # numbers
        elif character in string.digits:
            start = i
            while (i < len(src)) and (src[i] in string.digits):
                i = i + 1
            end = i
            lexeme = src[start:end]
            tokens.append(Token("NUM", lexeme, line))

        # line comment
        elif (src[i:i+2] == "//"):
            while i < len(src) and src[i] != '\n':
                i = i + 1

        # /* comment
        elif (src[i:i+2] == "/*"):
            start_line = line
            i = i + 2
            while i < len(src) and src[i:i+2] != "*/":
                if src[i] == '\n':
                    line = line + 1
                i = i + 1
            if i == len(src):
                raise MiniCError(start_line, "unterminated comment")
            i = i + 2

        # two character
        elif src[i: i+2] in TWO_CHARACTER:
            lexeme = src[i:i+2]
            token_kind = TWO_CHARACTER.get(lexeme)
            tokens.append(Token(token_kind, lexeme, line))
            i = i + 2

        # one character
        elif character in ONE_CHARACTER:
            lexeme = character
            token_kind = ONE_CHARACTER.get(lexeme)
            tokens.append(Token(token_kind, lexeme, line))
            i = i + 1

        # nothing matched : error
        else :
            raise MiniCError(line, f"error at {src[i]}")
    
    tokens.append(Token("EOF", "", line))

    return tokens
