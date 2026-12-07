"""главный модуль для запуска транслятора, принимает входной файл ключом -i, выводит JSON в stdout"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config_parser import ConfigParser, process_program, to_json
from lexer import ConfigLexer

EXIT_OK = 0
EXIT_ERROR = 1


def parse_args(argv):
    """разбор аргументов командной строки поиск ключа -i"""
    input_file = None
    i = 1
    while i < len(argv):
        if argv[i] == '-i' and i + 1 < len(argv):
            input_file = argv[i + 1]
            break
        i += 1
    return input_file


def main():
    """точка входа чтение файла парсинг и вывод JSON"""
    input_file = parse_args(sys.argv)
    if not input_file:
        print("usage: python main.py -i <file>", file=sys.stderr)
        sys.exit(EXIT_ERROR)

    with open(input_file, 'r', encoding='utf-8') as f:
        data = f.read()

    lexer = ConfigLexer()
    parser = ConfigParser()

    try:
        ast = parser.parse(lexer.tokenize(data))
        if ast is None:
            print("parse failed", file=sys.stderr)
            sys.exit(EXIT_ERROR)
        result = process_program(ast)
        print(to_json(result))
    except Exception as e:
        print(f"error: {e}", file=sys.stderr)
        sys.exit(EXIT_ERROR)


if __name__ == '__main__':
    main()