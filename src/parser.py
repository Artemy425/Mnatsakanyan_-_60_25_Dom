from dataclasses import dataclass
from pathlib import Path

from lark import Lark, Tree, Token


@dataclass
class NumberValue:

    value: str


def create_parser() -> Lark:

    grammar_path = Path(__file__).with_name("grammar.lark")
    grammar = grammar_path.read_text(encoding="utf-8")

    return Lark(grammar, parser="lalr")


def evaluate_value(
    node: Tree | Token,
    constants: dict
):

    if isinstance(node, Token):
        return node

    if node.data == "number":
        return NumberValue(str(node.children[0]))

    if node.data == "string":
        value = str(node.children[0])
        return value[1:-1]

    if node.data == "list":
        return [
            evaluate_value(item, constants)
            for item in node.children
            if item is not None
        ]

    if node.data == "struct":
        result = {}

        for pair in node.children:
            if pair is None:
                continue

            name = str(pair.children[0])
            result[name] = evaluate_value(
                pair.children[1], constants
            )

        return result

    if node.data == "const_ref":
        name = str(node.children[0])

        if name not in constants:
            raise ValueError(
                f"Неизвестная константа: {name}"
            )

        return constants[name]

    raise ValueError(f"Неизвестный тип узла: {node.data}")


def process_tree(tree: Tree) -> list:

    constants = {}
    results = []

    for statement in tree.children:
        if not isinstance(statement, Tree):
            continue

        if statement.data == "define_stmt":
            name = str(statement.children[0])

            if name in constants:
                raise ValueError(
                    f"Константа {name} уже объявлена"
                )

            constants[name] = evaluate_value(
                statement.children[1], constants
            )
        else:
            results.append(
                evaluate_value(statement, constants)
            )

    return results


def parse_source(source: str) -> list:

    parser = create_parser()
    tree = parser.parse(source)

    return process_tree(tree)