
from dataclasses import dataclass
from pathlib import Path
from typing import TypeAlias

from lark import Lark, Tree


@dataclass(frozen=True)
class NumberValue:
    """Представляет числовое значение без потери исходной записи."""

    value: str


ConfigValue: TypeAlias = (
    NumberValue
    | str
    | list["ConfigValue"]
    | dict[str, "ConfigValue"]
)


def create_parser() -> Lark:
    """Создаёт синтаксический анализатор из файла грамматики."""

    grammar_path = Path(__file__).with_name("grammar.lark")
    grammar = grammar_path.read_text(encoding="utf-8")

    return Lark(grammar, parser="lalr")


def evaluate_list(
    node: Tree,
    constants: dict[str, ConfigValue]
) -> list[ConfigValue]:
    """Преобразует узел массива в список значений."""

    return [
        evaluate_value(item, constants)
        for item in node.children
        if isinstance(item, Tree)
    ]


def evaluate_struct(
    node: Tree,
    constants: dict[str, ConfigValue]
) -> dict[str, ConfigValue]:
    """Преобразует узел структуры в словарь."""

    result = {}

    for pair in node.children:
        if not isinstance(pair, Tree):
            continue

        name = str(pair.children[0])
        value = evaluate_value(pair.children[1], constants)
        result[name] = value

    return result


def evaluate_constant(
    node: Tree,
    constants: dict[str, ConfigValue]
) -> ConfigValue:
    """Возвращает значение ранее объявленной константы."""

    name = str(node.children[0])

    if name not in constants:
        raise ValueError(f"Неизвестная константа: {name}")

    return constants[name]


def evaluate_value(
    node: Tree,
    constants: dict[str, ConfigValue]
) -> ConfigValue:
    """Преобразует узел синтаксического дерева в значение."""

    if node.data == "number":
        return NumberValue(str(node.children[0]))

    if node.data == "string":
        value = str(node.children[0])
        return value[1:-1]

    if node.data == "list":
        return evaluate_list(node, constants)

    if node.data == "struct":
        return evaluate_struct(node, constants)

    if node.data == "const_ref":
        return evaluate_constant(node, constants)

    raise ValueError(f"Неизвестный тип узла: {node.data}")


def process_definition(
    statement: Tree,
    constants: dict[str, ConfigValue]
) -> None:
    """Обрабатывает объявление и сохраняет новую константу."""

    name = str(statement.children[0])

    if name in constants:
        raise ValueError(f"Константа {name} уже объявлена")

    constants[name] = evaluate_value(
        statement.children[1], constants
    )


def process_tree(tree: Tree) -> list[ConfigValue]:
    """Обрабатывает все инструкции синтаксического дерева."""

    constants: dict[str, ConfigValue] = {}
    results: list[ConfigValue] = []

    for statement in tree.children:
        if not isinstance(statement, Tree):
            continue

        if statement.data == "define_stmt":
            process_definition(statement, constants)
        else:
            results.append(evaluate_value(statement, constants))

    return results


def parse_source(source: str) -> list[ConfigValue]:
    """Разбирает исходный текст конфигурации."""

    parser = create_parser()
    tree = parser.parse(source)

    return process_tree(tree)
