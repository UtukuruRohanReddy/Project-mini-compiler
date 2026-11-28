"""Semantic analysis and symbol-table construction."""

from . import ast_nodes as ast


class SemanticError(Exception):
    def __init__(self, message, line, column):
        super().__init__(message)
        self.line = line
        self.column = column


class SemanticAnalyzer:
    def __init__(self):
        self.scopes = [{"name": "global", "symbols": {}}]
        self.symbol_table = []
        self.errors = []

    def analyze(self, program):
        self._visit_program(program)
        return self.symbol_table

    def _visit_program(self, node):
        for statement in node.statements:
            self._visit(statement)

    def _visit_block(self, node):
        scope = {"name": "block", "symbols": {}}
        self.scopes.append(scope)
        for statement in node.statements:
            self._visit(statement)
        self.scopes.pop()

    def _visit(self, node):
        if isinstance(node, ast.VarDecl):
            scope = self.scopes[-1]
            if node.name in scope["symbols"]:
                raise SemanticError(
                    "Redeclaration of variable '{}'".format(node.name),
                    node.line,
                    node.column,
                )
            initializer_type = None
            if node.initializer is not None:
                initializer_type = self._expression_type(node.initializer)
                if not self._assignable(node.var_type, initializer_type):
                    raise SemanticError(
                        "Cannot assign {} to variable '{}' of type {}".format(
                            initializer_type, node.name, node.var_type
                        ),
                        node.line,
                        node.column,
                    )
            scope["symbols"][node.name] = {
                "type": node.var_type,
                "initialized": node.initializer is not None,
            }
            self.symbol_table.append(
                {
                    "name": node.name,
                    "type": node.var_type,
                    "scope": scope["name"],
                    "initialized": node.initializer is not None,
                    "line": node.line,
                }
            )
        elif isinstance(node, ast.Assignment):
            symbol = self._lookup(node.name)
            if symbol is None:
                raise SemanticError(
                    "Undeclared variable '{}'".format(node.name),
                    node.line,
                    node.column,
                )
            value_type = self._expression_type(node.expression)
            if not self._assignable(symbol["type"], value_type):
                raise SemanticError(
                    "Cannot assign {} to variable '{}' of type {}".format(
                        value_type, node.name, symbol["type"]
                    ),
                    node.line,
                    node.column,
                )
            symbol["initialized"] = True
            for row in self.symbol_table:
                if row["name"] == node.name:
                    row["initialized"] = True
        elif isinstance(node, ast.Print):
            self._expression_type(node.expression)
        elif isinstance(node, ast.If):
            condition_type = self._expression_type(node.condition)
            if condition_type != "bool":
                raise SemanticError(
                    "if condition must be bool, got {}".format(condition_type),
                    node.line,
                    node.column,
                )
            self._visit_block(node.then_branch)
            if node.else_branch is not None:
                self._visit_block(node.else_branch)
        elif isinstance(node, ast.While):
            condition_type = self._expression_type(node.condition)
            if condition_type != "bool":
                raise SemanticError(
                    "while condition must be bool, got {}".format(condition_type),
                    node.line,
                    node.column,
                )
            self._visit_block(node.body)
        elif isinstance(node, ast.Block):
            self._visit_block(node)

    def _lookup(self, name):
        for scope in reversed(self.scopes):
            if name in scope["symbols"]:
                return scope["symbols"][name]
        return None

    def _expression_type(self, node):
        if isinstance(node, ast.Literal):
            return node.literal_type
        if isinstance(node, ast.Variable):
            symbol = self._lookup(node.name)
            if symbol is None:
                raise SemanticError(
                    "Undeclared variable '{}'".format(node.name),
                    node.line,
                    node.column,
                )
            if not symbol["initialized"]:
                raise SemanticError(
                    "Variable '{}' is used before initialization".format(node.name),
                    node.line,
                    node.column,
                )
            return symbol["type"]
        if isinstance(node, ast.Unary):
            operand_type = self._expression_type(node.operand)
            if node.operator == "!":
                if operand_type != "bool":
                    raise SemanticError(
                        "Unary ! requires bool operand",
                        node.line,
                        node.column,
                    )
                return "bool"
            if operand_type not in ("int", "float"):
                raise SemanticError(
                    "Unary - requires numeric operand",
                    node.line,
                    node.column,
                )
            return operand_type
        if isinstance(node, ast.Binary):
            left = self._expression_type(node.left)
            right = self._expression_type(node.right)
            if node.operator in ("&&", "||"):
                if left != "bool" or right != "bool":
                    raise SemanticError(
                        "{} requires bool operands".format(node.operator),
                        node.line,
                        node.column,
                    )
                return "bool"
            if node.operator in ("==", "!="):
                if left != right and not (
                    left in ("int", "float") and right in ("int", "float")
                ):
                    raise SemanticError(
                        "Cannot compare {} and {}".format(left, right),
                        node.line,
                        node.column,
                    )
                return "bool"
            if node.operator in ("<", ">", "<=", ">="):
                if left not in ("int", "float") or right not in ("int", "float"):
                    raise SemanticError(
                        "Relational operators require numeric operands",
                        node.line,
                        node.column,
                    )
                return "bool"
            if node.operator in ("+", "-", "*", "/", "%"):
                if node.operator == "+" and left == "string" and right == "string":
                    return "string"
                if left not in ("int", "float") or right not in ("int", "float"):
                    raise SemanticError(
                        "Arithmetic operator {} requires numeric operands".format(
                            node.operator
                        ),
                        node.line,
                        node.column,
                    )
                if node.operator == "/" or "float" in (left, right):
                    return "float"
                return "int"
            raise SemanticError(
                "Unknown operator '{}'".format(node.operator),
                node.line,
                node.column,
            )
        raise SemanticError(
            "Unknown expression type",
            getattr(node, "line", 1),
            getattr(node, "column", 1),
        )

    @staticmethod
    def _assignable(target, source):
        if target == source:
            return True
        return target == "float" and source == "int"


def analyze(program):
    return SemanticAnalyzer().analyze(program)
