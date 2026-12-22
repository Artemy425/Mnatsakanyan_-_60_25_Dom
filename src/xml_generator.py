import xml.etree.ElementTree as ET

from .parser import NumberValue


def append_value(parent, value, tag="item", name=None):

    attributes = {}

    if name is not None:
        attributes["name"] = name

    if isinstance(value, NumberValue):
        element = ET.SubElement(
            parent, "number", attributes
        )
        element.text = value.value

    elif isinstance(value, str):
        element = ET.SubElement(
            parent, "string", attributes
        )
        element.text = value

    elif isinstance(value, list):
        element = ET.SubElement(
            parent, "list", attributes
        )

        for item in value:
            append_value(element, item)

    elif isinstance(value, dict):
        element = ET.SubElement(
            parent, "struct", attributes
        )

        for key, item in value.items():
            append_value(element, item, name=key)

    else:
        raise TypeError(
            f"Неподдерживаемый тип: {type(value)}"
        )


def generate_xml(values: list) -> str:

    root = ET.Element("configuration")

    for value in values:
        append_value(root, value)

    ET.indent(root, space="    ")

    return ET.tostring(
        root,
        encoding="unicode",
        xml_declaration=True
    )