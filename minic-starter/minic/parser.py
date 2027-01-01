"""TH1, part 2: the parser (SPEC.md, section 2).

A recursive-descent parser: one method per grammar rule, choosing what to do
by looking at the next token (and, for assignment, the one after it).
Write this by hand; the AI-written version goes in a separate folder.

Build the tree from tuples (see sexp.py) or from your own classes.
"""
from .errors import MiniCError
from .lexer import Token


class Parser:
    def __init__(self, tokens: list[Token]):
        self.tokens = tokens
        self.pos = 0

    def peek(self, ahead: int = 0) -> Token:
        """The token `ahead` places after the current one (EOF at the end)."""
        return self.tokens[min(self.pos + ahead, len(self.tokens) - 1)]

    def expect(self, kind: str) -> Token:
        """Consume the next token if it is `kind`; otherwise raise an error."""
        tok = self.peek()
        if tok.kind != kind:
            found = "end of input" if tok.kind == "EOF" else repr(tok.text)
            raise MiniCError(tok.line, f"expected {kind}, found {found}")
        self.pos += 1
        return tok

    def program(self):
        """program = { function } EOF ;"""
        funcs = []
        while self.peek().kind != "EOF":
            funcs.append(self.function())
        return tuple(["program"] + funcs)

    def type_(self):
        token_type = self.peek()
        if token_type.kind in ["INT", "BOOL", "VOID"]:
            self.pos += 1

            return token_type.text

        else:
            raise MiniCError(token_type.line, "expected a type")

    def block(self):
        self.expect("LBRACE")
        self.expect("RBRACE")
        return ("block",)

    def param(self):
        type_of_parameter = self.type_()
        name_of_parameter = self.expect("ID").text
        return ("param", type_of_parameter, name_of_parameter)

    def function(self):
        return_type = self.type_()
        name = self.expect("ID").text

        self.expect("LPAREN")
        params = ["params"]
        if self.peek().kind != "RPAREN":
            params.append(self.param())
            while self.peek().kind == "COMMA":
                self.pos += 1
                params.append(self.param())
        self.expect("RPAREN")
        
        body = self.block()
        return ("func", return_type, name, tuple(params), body)

def parse(tokens: list[Token]):
    return Parser(tokens).program()
