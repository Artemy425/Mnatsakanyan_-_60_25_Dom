
import pytest
from lark.exceptions import UnexpectedInput

from src.parser import NumberValue, parse_source


def test_number():
    result = parse_source("1e2")

    assert result == [NumberValue("1e2")]


def test_string():
    result = parse_source("'Hello world'")

    assert result == ["Hello world"]


def test_empty_string():
    result = parse_source("''")

    assert result == [""]


def test_list():
    result = parse_source("list(1e2, 2e2, 3e2)")

    assert result == [
        [
            NumberValue("1e2"),
            NumberValue("2e2"),
            NumberValue("3e2"),
        ]
    ]


def test_empty_list():
    result = parse_source("list()")

    assert result == [[]]


def test_struct():
    result = parse_source(
        "struct { name = 'Computer', price = 1e3 }"
    )

    assert result == [
        {
            "name": "Computer",
            "price": NumberValue("1e3"),
        }
    ]


def test_nested_struct():
    source = (
        "struct {"
        " computer = struct {"
        "   cpu = 'Intel',"
        "   cores = 8e0"
        " },"
        " ram = list(8e0, 16e0)"
        "}"
    )

    result = parse_source(source)

    assert result[0]["computer"]["cpu"] == "Intel"
    assert result[0]["computer"]["cores"] == NumberValue("8e0")
    assert result[0]["ram"] == [
        NumberValue("8e0"),
        NumberValue("16e0"),
    ]


def test_constant():
    source = "(define price 1e3) |price|"

    result = parse_source(source)

    assert result == [NumberValue("1e3")]


def test_constant_inside_list():
    source = "(define size 2e3) list(|size|, 3e3)"

    result = parse_source(source)

    assert result == [
        [
            NumberValue("2e3"),
            NumberValue("3e3"),
        ]
    ]


def test_undefined_constant():
    with pytest.raises(ValueError, match="Неизвестная константа"):
        parse_source("|unknown|")


def test_duplicate_constant():
    source = "(define size 1e2) (define size 2e2)"

    with pytest.raises(ValueError, match="уже объявлена"):
        parse_source(source)


def test_invalid_number():
    with pytest.raises(UnexpectedInput):
        parse_source("123")


def test_invalid_syntax():
    with pytest.raises(UnexpectedInput):
        parse_source("list(1e2, 2e2")


def test_line_comment():
    source = '" Это комментарий\n1e2'

    result = parse_source(source)

    assert result == [NumberValue("1e2")]


def test_block_comment():
    source = "--[[ Это\nмногострочный комментарий ]] 1e2"

    result = parse_source(source)

    assert result == [NumberValue("1e2")]


def test_comments_between_values():
    source = "1e2 --[[ комментарий ]] 2e2"

    result = parse_source(source)

    assert result == [
        NumberValue("1e2"),
        NumberValue("2e2"),
    ]
def test_line_comment_only_at_line_start():
    source = '" Это комментарий\n1e2'
    result = parse_source(source)

    assert result == [NumberValue("1e2")]


def test_quote_in_middle_of_line_is_not_comment():
    source = '1e2 " Это не комментарий'

    with pytest.raises(UnexpectedInput):
        parse_source(source)