import argparse
import sys
from pathlib import Path

from lark.exceptions import LarkError

from .parser import parse_source
from .xml_generator import generate_xml


def main() -> int:
    """Запускает транслятор конфигурационного языка."""

    argument_parser = argparse.ArgumentParser(
        description="Транслятор конфигурации в XML"
    )

    argument_parser.add_argument(
        "-o",
        "--output",
        required=True,
        help="Путь к выходному XML-файлу"
    )

    args = argument_parser.parse_args()

    source = sys.stdin.read()

    try:
        values = parse_source(source)
        xml_text = generate_xml(values)

        output_path = Path(args.output)
        output_path.write_text(
            xml_text,
            encoding="utf-8"
        )

    except LarkError as error:
        print(
            f"Ошибка синтаксиса: {error}",
            file=sys.stderr
        )
        return 1

    except (ValueError, OSError, TypeError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1

    print(f"XML успешно сохранён: {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
