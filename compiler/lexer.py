"""Tokenize PyLite source while retaining precise source locations."""

from dataclasses import asdict, dataclass
import re


class LexicalError(Exception):
    """Raised when source text contains an unrecognized character or token."""

    def __init__(self, message, line, column):
        super().__init__(message)
        self.line = line
        self.column = column


@dataclass(frozen=True)
class Token:
    type: str
    value: object
    line: int
    column: int

    def to_dict(self):
        return asdict(self)


_TOKEN_RE = re.compile(
    r"""
    (?P<WHITESPACE>[ \t\r]+)
  | (?P<NEWLINE>\n)
  | (?P<COMMENT>//[^\n]*)
  | (?P<STRING>"(?:\\.|[^"\\])*")
  | (?P<NUMBER>(?:\d+\.\d+|\d+))
  | (?P<IDENTIFIER>[A-Za-z_][A-Za-z0-9_]*)
  | (?P<OPERATOR>==|!=|<=|>=|&&|\|\||[+\-*/%<>=!])
  | (?P<PUNCTUATION>[(){};,])
    """,
    re.VERBOSE,
)

_KEYWORDS = {
    "int": "TYPE",
    "float": "TYPE",
    "bool": "TYPE",
    "string": "TYPE",
    "if": "IF",
    "else": "ELSE",
    "while": "WHILE",
    "print": "PRINT",
    "true": "BOOL_LITERAL",
    "false": "BOOL_LITERAL",
}


def tokenize(source):
    """Return all tokens, including an EOF token, or raise LexicalError."""
    tokens = []
    index = 0
    line = 1
    column = 1

    while index < len(source):
        match = _TOKEN_RE.match(source, index)
        if match is None:
            char = source[index]
            raise LexicalError(
                "Unexpected character {!r}".format(char), line, column
            )

        value = match.group()
        kind = match.lastgroup
        token_line, token_column = line, column
        index = match.end()

        if kind == "WHITESPACE" or kind == "COMMENT":
            column += len(value)
            continue
        if kind == "NEWLINE":
            tokens.append(Token(kind, value, token_line, token_column))
            line += 1
            column = 1
            continue

        if kind == "IDENTIFIER":
            kind = _KEYWORDS.get(value, "IDENTIFIER")
            if kind == "BOOL_LITERAL":
                value = value == "true"
        elif kind == "NUMBER":
            if "." in value:
                kind, value = "FLOAT_LITERAL", float(value)
            else:
                kind, value = "INT_LITERAL", int(value)
        elif kind == "STRING":
            try:
                value = bytes(value[1:-1], "utf-8").decode("unicode_escape")
            except UnicodeDecodeError as error:
                raise LexicalError(
                    "Invalid string escape: {}".format(error),
                    token_line,
                    token_column,
                )
            kind = "STRING_LITERAL"
        elif kind == "OPERATOR":
            kind = value
        elif kind == "PUNCTUATION":
            kind = value

        tokens.append(Token(kind, value, token_line, token_column))
        column += len(match.group())

    tokens.append(Token("EOF", None, line, column))
    return tokens
