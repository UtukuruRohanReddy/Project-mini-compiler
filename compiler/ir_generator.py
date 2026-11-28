"""Three-address code generator."""


class IRGenerator:
    def __init__(self):
        self.instructions = []
        self.temp_count = 0
        self.label_count = 0

    def generate(self, program):
        for statement in program.statements:
            self._statement(statement)
        return self.instructions

    def _statement(self, node):
        from . import ast_nodes as ast

        if isinstance(node, ast.VarDecl):
            if node.initializer is not None:
                value = self._expression(node.initializer)
                self.instructions.append("{} := {}".format(node.name, value))
        elif isinstance(node, ast.Assignment):
            value = self._expression(node.expression)
            self.instructions.append("{} := {}".format(node.name, value))
        elif isinstance(node, ast.Print):
            value = self._expression(node.expression)
            self.instructions.append("PRINT {}".format(value))
        elif isinstance(node, ast.Block):
            for statement in node.statements:
                self._statement(statement)
        elif isinstance(node, ast.If):
            condition = self._expression(node.condition)
            else_label = self._new_label()
            end_label = self._new_label()
            self.instructions.append("ifFalse {} goto {}".format(condition, else_label))
            self._statement(node.then_branch)
            self.instructions.append("goto {}".format(end_label))
            self.instructions.append("{}:".format(else_label))
            if node.else_branch is not None:
                self._statement(node.else_branch)
            self.instructions.append("{}:".format(end_label))
        elif isinstance(node, ast.While):
            start_label = self._new_label()
            end_label = self._new_label()
            self.instructions.append("{}:".format(start_label))
            condition = self._expression(node.condition)
            self.instructions.append("ifFalse {} goto {}".format(condition, end_label))
            self._statement(node.body)
            self.instructions.append("goto {}".format(start_label))
            self.instructions.append("{}:".format(end_label))

    def _expression(self, node):
        from . import ast_nodes as ast

        if isinstance(node, ast.Literal):
            if isinstance(node.value, bool):
                return "true" if node.value else "false"
            if isinstance(node.value, str):
                return '"{}"'.format(node.value.replace('"', '\\"'))
            return str(node.value)
        if isinstance(node, ast.Variable):
            return node.name
        if isinstance(node, ast.Unary):
            operand = self._expression(node.operand)
            temp = self._new_temp()
            self.instructions.append("{} := {}{}".format(temp, node.operator, operand))
            return temp
        if isinstance(node, ast.Binary):
            left = self._expression(node.left)
            right = self._expression(node.right)
            temp = self._new_temp()
            self.instructions.append(
                "{} := {} {} {}".format(temp, left, node.operator, right)
            )
            return temp
        return "?"

    def _new_temp(self):
        self.temp_count += 1
        return "t{}".format(self.temp_count)

    def _new_label(self):
        self.label_count += 1
        return "L{}".format(self.label_count)


def generate(program):
    return IRGenerator().generate(program)
