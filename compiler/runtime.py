"""Runtime interpreter for analyzed PyLite AST and generated TAC."""

from . import ast_nodes as ast


class PyLiteRuntimeError(Exception):
    def __init__(self, message, line, column):
        super().__init__(message)
        self.line = line
        self.column = column


class Runtime:
    def __init__(self, max_loop_iterations=10000):
        self.output = []
        self.scopes = [{}]
        self.loop_iterations = 0
        self.max_loop_iterations = max_loop_iterations

    def execute(self, program):
        for statement in program.statements:
            self._execute_statement(statement)
        return self.output

    def _execute_statement(self, node):
        if isinstance(node, ast.VarDecl):
            value = self._evaluate(node.initializer) if node.initializer is not None else None
            self.scopes[-1][node.name] = value
        elif isinstance(node, ast.Assignment):
            value = self._evaluate(node.expression)
            for scope in reversed(self.scopes):
                if node.name in scope:
                    scope[node.name] = value
                    return
            raise PyLiteRuntimeError(
                "Undeclared variable '{}'".format(node.name),
                node.line,
                node.column,
            )
        elif isinstance(node, ast.Print):
            self.output.append(self._format_value(self._evaluate(node.expression)))
        elif isinstance(node, ast.Block):
            self.scopes.append({})
            try:
                for statement in node.statements:
                    self._execute_statement(statement)
            finally:
                self.scopes.pop()
        elif isinstance(node, ast.If):
            if self._evaluate(node.condition):
                self._execute_statement(node.then_branch)
            elif node.else_branch is not None:
                self._execute_statement(node.else_branch)
        elif isinstance(node, ast.While):
            while self._evaluate(node.condition):
                self.loop_iterations += 1
                if self.loop_iterations > self.max_loop_iterations:
                    raise PyLiteRuntimeError(
                        "Loop exceeded the maximum of {} iterations".format(
                            self.max_loop_iterations
                        ),
                        node.line,
                        node.column,
                    )
                self._execute_statement(node.body)

    def _evaluate(self, node):
        if isinstance(node, ast.Literal):
            return node.value
        if isinstance(node, ast.Variable):
            for scope in reversed(self.scopes):
                if node.name in scope:
                    return scope[node.name]
            raise PyLiteRuntimeError(
                "Undeclared variable '{}'".format(node.name),
                node.line,
                node.column,
            )
        if isinstance(node, ast.Unary):
            value = self._evaluate(node.operand)
            if node.operator == "!":
                return not value
            return -value
        if isinstance(node, ast.Binary):
            left = self._evaluate(node.left)
            if node.operator == "&&":
                return bool(left and self._evaluate(node.right))
            if node.operator == "||":
                return bool(left or self._evaluate(node.right))
            right = self._evaluate(node.right)
            try:
                if node.operator == "+":
                    return left + right
                if node.operator == "-":
                    return left - right
                if node.operator == "*":
                    return left * right
                if node.operator == "/":
                    if right == 0:
                        raise PyLiteRuntimeError(
                            "Division by zero", node.line, node.column
                        )
                    return left / right
                if node.operator == "%":
                    if right == 0:
                        raise PyLiteRuntimeError(
                            "Modulo by zero", node.line, node.column
                        )
                    return left % right
                if node.operator == "==":
                    return left == right
                if node.operator == "!=":
                    return left != right
                if node.operator == "<":
                    return left < right
                if node.operator == "<=":
                    return left <= right
                if node.operator == ">":
                    return left > right
                if node.operator == ">=":
                    return left >= right
            except ZeroDivisionError:
                raise PyLiteRuntimeError(
                    "Division by zero", node.line, node.column
                )
            raise PyLiteRuntimeError(
                "Unknown operator '{}'".format(node.operator),
                node.line,
                node.column,
            )
        raise PyLiteRuntimeError(
            "Unknown expression",
            getattr(node, "line", 1),
            getattr(node, "column", 1),
        )

    @staticmethod
    def _format_value(value):
        if value is None:
            return "null"
        if isinstance(value, bool):
            return "true" if value else "false"
        return str(value)


def execute(program, max_loop_iterations=10000):
    runtime = Runtime(max_loop_iterations=max_loop_iterations)
    runtime.execute(program)
    return runtime.output
