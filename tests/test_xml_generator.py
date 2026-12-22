
import xml.etree.ElementTree as ET

import pytest

from src.parser import NumberValue
from src.xml_generator import generate_xml


def test_xml_number():
    result = generate_xml([NumberValue("1e2")])
    root = ET.fromstring(result)

    assert root.tag == "configuration"
    assert root.find("number").text == "1e2"


def test_xml_string():
    result = generate_xml(["Hello"])
    root = ET.fromstring(result)

    assert root.find("string").text == "Hello"


def test_xml_list():
    values = [[NumberValue("1e2"), NumberValue("2e2")]]

    result = generate_xml(values)
    root = ET.fromstring(result)

    assert root.find("list/number").text == "1e2"
    assert root.findall("list/number")[1].text == "2e2"


def test_xml_struct():
    values = [{"name": "Computer", "price": NumberValue("1e3")}]

    result = generate_xml(values)
    root = ET.fromstring(result)

    struct = root.find("struct")

    assert struct.find("string").attrib["name"] == "name"
    assert struct.find("string").text == "Computer"
    assert struct.find("number").attrib["name"] == "price"
    assert struct.find("number").text == "1e3"


def test_xml_nested_values():
    values = [
        {
            "computer": {
                "cpu": "Intel",
                "cores": NumberValue("8e0"),
            }
        }
    ]

    result = generate_xml(values)
    root = ET.fromstring(result)

    cpu = root.find(
        "struct/struct/string"
    )
    cores = root.find(
        "struct/struct/number"
    )

    assert cpu.text == "Intel"
    assert cores.text == "8e0"


def test_xml_escaping():
    result = generate_xml(["A & B < C"])
    root = ET.fromstring(result)

    assert root.find("string").text == "A & B < C"


def test_xml_empty_list():
    result = generate_xml([[]])
    root = ET.fromstring(result)

    assert root.find("list") is not None
    assert len(root.find("list")) == 0


def test_xml_empty_struct():
    result = generate_xml([{}])
    root = ET.fromstring(result)

    assert root.find("struct") is not None
    assert len(root.find("struct")) == 0


def test_xml_unsupported_type():
    with pytest.raises(TypeError, match="Неподдерживаемый тип"):
        generate_xml([True])
