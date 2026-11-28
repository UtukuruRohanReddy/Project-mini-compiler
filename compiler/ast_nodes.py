"""Dataclass-based abstract syntax tree definitions."""

from dataclasses import dataclass, fields, is_dataclass


@dataclass
class Node:
    line: int
    column: int

    def to_dict(self):
        result = {"node": self.__class__.__name__}
        for field in fields(self):
            value = getattr(self, field.name)
            result[field.name] = _serialize(value)
        return result


@dataclass
class Program(Node):
    statements: list


@dataclass
class Block(Node):
    statements: list


@dataclass
class VarDecl(Node):
    var_type: str
    name: str
    initializer: object = None


@dataclass
class Assignment(Node):
    name: str
    expression: object


@dataclass
class Print(Node):
    expression: object


@dataclass
class If(Node):
    condition: object
    then_branch: Block
    else_branch: object = None


@dataclass
class While(Node):
    condition: object
    body: Block


@dataclass
class Literal(Node):
    value: object
    literal_type: str


@dataclass
class Variable(Node):
    name: str


@dataclass
class Unary(Node):
    operator: str
    operand: object


@dataclass
class Binary(Node):
    left: object
    operator: str
    right: object


def _serialize(value):
    if isinstance(value, Node):
        return value.to_dict()
    if isinstance(value, list):
        return [_serialize(item) for item in value]
    return value
