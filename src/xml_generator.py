
import xml.etree.ElementTree as ET

from .parser import ConfigValue, NumberValue


def create_element(
    parent: ET.Element,
    tag: str,
    name: str | None
) -> ET.Element:
    """Создаёт XML-элемент с необязательным именем."""

    attributes = {}

    if name is not None:
        attributes["name"] = name

    return ET.SubElement(parent, tag, attributes)


def append_list(
    parent: ET.Element,
    value: list[ConfigValue],
    name: str | None
) -> None:
    """Добавляет массив и рекурсивно записывает его элементы."""

    element = create_element(parent, "list", name)

    for item in value:
        append_value(element, item)


def append_struct(
    parent: ET.Element,
    value: dict[str, ConfigValue],
    name: str | None
) -> None:
    """Добавляет структуру и записывает её поля."""

    element = create_element(parent, "struct", name)

    for key, item in value.items():
        append_value(element, item, name=key)


def append_value(
    parent: ET.Element,
    value: ConfigValue,
    name: str | None = None
) -> None:
    """Преобразует значение конфигурации в XML-элемент."""

    if isinstance(value, NumberValue):
        element = create_element(parent, "number", name)
        element.text = value.value

    elif isinstance(value, str):
        element = create_element(parent, "string", name)
        element.text = value

    elif isinstance(value, list):
        append_list(parent, value, name)

    elif isinstance(value, dict):
        append_struct(parent, value, name)

    else:
        raise TypeError(
            f"Неподдерживаемый тип: {type(value)}"
        )


def generate_xml(values: list[ConfigValue]) -> str:
    """Генерирует XML-документ из списка значений конфигурации."""

    root = ET.Element("configuration")

    for value in values:
        append_value(root, value)

    ET.indent(root, space="    ")

    return ET.tostring(
        root,
        encoding="unicode",
        xml_declaration=True
    )
