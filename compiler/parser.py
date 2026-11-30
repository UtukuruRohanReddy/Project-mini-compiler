"""Recursive-descent parser for PyLite."""

from . import ast_nodes as ast


class ParseError(SyntaxError):
    """Syntax error with a source line and column."""

    def __init__(self, message, line, column):
        super().__init__(message)
        self.line = line
        self.column = column


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.current = 0

    def parse(self):
        statements = []
        self._skip_separators()
        while not self._check("EOF"):
            statements.append(self._statement())
            self._skip_separators()
        token = self._peek()
        return ast.Program(token.line, token.column, statements)

    def _statement(self):
        if self._check("TYPE"):
            return self._declaration()
        if self._match("PRINT"):
            token = self._previous()
            self._consume("(", "Expected '(' after print")
            self._skip_newlines()
            expression = self._expression()
            self._skip_newlines()
            self._consume(")", "Expected ')' after print expression")
            self._finish_statement("print statement")
            return ast.Print(token.line, token.column, expression)
        if self._match("IF"):
            return self._if_statement(self._previous())
        if self._match("WHILE"):
            return self._while_statement(self._previous())
        if self._match("{"):
            return self._block(self._previous())
        if self._check("IDENTIFIER"):
            name = self._advance()
            self._consume("=", "Expected '=' in assignment")
            expression = self._expression()
            self._finish_statement("assignment")
            return ast.Assignment(name.line, name.column, name.value, expression)

        token = self._peek()
        raise self._error(token, "Expected a declaration, assignment, print, if, while, or block")

    def _declaration(self):
        type_token = self._advance()
        name = self._consume("IDENTIFIER", "Expected a variable name after type")
        initializer = None
        if self._match("="):
            initializer = self._expression()
        self._finish_statement("variable declaration")
        return ast.VarDecl(
            type_token.line, type_token.column, type_token.value, name.value, initializer
        )

    def _if_statement(self, token):
        self._consume("(", "Expected '(' after if")
        self._skip_newlines()
        condition = self._expression()
        self._skip_newlines()
        self._consume(")", "Expected ')' after if condition")
        then_branch = self._required_block("Expected '{' before if body")
        self._skip_newlines()
        else_branch = None
        if self._match("ELSE"):
            else_branch = self._required_block("Expected '{' before else body")
        return ast.If(token.line, token.column, condition, then_branch, else_branch)

    def _while_statement(self, token):
        self._consume("(", "Expected '(' after while")
        self._skip_newlines()
        condition = self._expression()
        self._skip_newlines()
        self._consume(")", "Expected ')' after while condition")
        body = self._required_block("Expected '{' before while body")
        return ast.While(token.line, token.column, condition, body)

    def _required_block(self, message):
        self._skip_newlines()
        token = self._consume("{", message)
        return self._block(token)

    def _block(self, opening):
        statements = []
        self._skip_separators()
        while not self._check("}") and not self._check("EOF"):
            statements.append(self._statement())
            self._skip_separators()
        self._consume("}", "Expected '}' to close block")
        return ast.Block(opening.line, opening.column, statements)

    def _finish_statement(self, description):
        if self._match(";", "NEWLINE") or self._check("}", "EOF"):
            return
        token = self._peek()
        raise self._error(
            token,
            "Expected ';' or a newline after {}".format(description),
        )

    def _skip_newlines(self):
        while self._match("NEWLINE"):
            pass

    def _skip_separators(self):
        while self._match("NEWLINE", ";"):
            pass

    def _expression(self):
        return self._or()

    def _or(self):
        expression = self._and()
        while self._match("||"):
            operator = self._previous()
            self._skip_newlines()
            expression = ast.Binary(
                operator.line, operator.column, expression, operator.type, self._and()
            )
        return expression

    def _and(self):
        expression = self._equality()
        while self._match("&&"):
            operator = self._previous()
            self._skip_newlines()
            expression = ast.Binary(
                operator.line,
                operator.column,
                expression,
                operator.type,
                self._equality(),
            )
        return expression

    def _equality(self):
        expression = self._comparison()
        while self._match("==", "!="):
            operator = self._previous()
            self._skip_newlines()
            expression = ast.Binary(
                operator.line,
                operator.column,
                expression,
                operator.type,
                self._comparison(),
            )
        return expression

    def _comparison(self):
        expression = self._term()
        while self._match("<", "<=", ">", ">="):
            operator = self._previous()
            self._skip_newlines()
            expression = ast.Binary(
                operator.line,
                operator.column,
                expression,
                operator.type,
                self._term(),
            )
        return expression

    def _term(self):
        expression = self._factor()
        while self._match("+", "-"):
            operator = self._previous()
            self._skip_newlines()
            expression = ast.Binary(
                operator.line,
                operator.column,
                expression,
                operator.type,
                self._factor(),
            )
        return expression

    def _factor(self):
        expression = self._unary()
        while self._match("*", "/", "%"):
            operator = self._previous()
            self._skip_newlines()
            expression = ast.Binary(
                operator.line,
                operator.column,
                expression,
                operator.type,
                self._unary(),
            )
        return expression

    def _unary(self):
        if self._match("!", "-"):
            operator = self._previous()
            self._skip_newlines()
            return ast.Unary(
                operator.line, operator.column, operator.type, self._unary()
            )
        return self._primary()

    def _primary(self):
        if self._match("INT_LITERAL"):
            token = self._previous()
            return ast.Literal(token.line, token.column, token.value, "int")
        if self._match("FLOAT_LITERAL"):
            token = self._previous()
            return ast.Literal(token.line, token.column, token.value, "float")
        if self._match("STRING_LITERAL"):
            token = self._previous()
            return ast.Literal(token.line, token.column, token.value, "string")
        if self._match("BOOL_LITERAL"):
            token = self._previous()
            return ast.Literal(token.line, token.column, token.value, "bool")
        if self._match("IDENTIFIER"):
            token = self._previous()
            return ast.Variable(token.line, token.column, token.value)
        if self._match("("):
            self._skip_newlines()
            expression = self._expression()
            self._skip_newlines()
            self._consume(")", "Expected ')' after expression")
            return expression

        token = self._peek()
        raise self._error(token, "Expected an expression")

    def _match(self, *types):
        if self._check(*types):
            self._advance()
            return True
        return False

    def _consume(self, token_type, message):
        if self._check(token_type):
            return self._advance()
        raise self._error(self._peek(), message)

    def _check(self, *types):
        return self._peek().type in types

    def _advance(self):
        if not self._check("EOF"):
            self.current += 1
        return self._previous()

    def _peek(self):
        return self.tokens[self.current]

    def _previous(self):
        return self.tokens[self.current - 1]

    @staticmethod
    def _error(token, message):
        return ParseError(
            "{} at line {}, column {}".format(message, token.line, token.column),
            token.line,
            token.column,
        )


def parse(tokens):
    return Parser(tokens).parse()
