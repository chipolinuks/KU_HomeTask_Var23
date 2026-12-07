"""главный модуль для запуска транслятора, принимает входной файл ключом -i, выводит JSON в stdout"""
import sys
import json
from config_parser import ConfigParser, process_program, to_json
from lexer import ConfigLexer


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
        print("использование: python main.py -i <файл>")
        sys.exit(1)

    with open(input_file, 'r', encoding='utf-8') as f:
        data = f.read()

    lexer = ConfigLexer()
    parser = ConfigParser()

    try:
        ast = parser.parse(lexer.tokenize(data))
        result = process_program(ast)
        print(to_json(result))
    except Exception as e:
        print(f"ошибка: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()