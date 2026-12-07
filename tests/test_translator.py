"""
тесты для транслятора
проверяют все конструкции языка и примеры из разных предметных областей
"""
import json
import sys
import subprocess
import os

MAIN_SCRIPT = os.path.join('src', 'main.py')
TESTS_DIR = 'tests'
EXAMPLE_GAME = os.path.join(TESTS_DIR, 'example_game.cfg')
EXAMPLE_SERVER = os.path.join(TESTS_DIR, 'example_server.cfg')
EXAMPLE_MENU = os.path.join(TESTS_DIR, 'example_menu.cfg')
EXIT_OK = 0
EXIT_ERROR = 1


def run_translator(input_file):
    """запуск транслятора и возврат кортежа код выхода и вывод"""
    env = os.environ.copy()
    env['PYTHONIOENCODING'] = 'utf-8'

    result = subprocess.run(
        [sys.executable, MAIN_SCRIPT, '-i', input_file],
        capture_output=True,
        env=env
    )
    stdout = result.stdout.decode('utf-8', errors='replace') \
        if result.stdout else ''
    stderr = result.stderr.decode('utf-8', errors='replace') \
        if result.stderr else ''
    return result.returncode, stdout, stderr


def test_simple_const_and_string():
    """тест константы и строки"""
    content = 'const x = [[hello]];\n$(x)\n'
    path = os.path.join(TESTS_DIR, 'tmp_simple.cfg')
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    code, out, _ = run_translator(path)
    os.remove(path)
    assert code == EXIT_OK
    assert json.loads(out) == 'hello'


def test_binary_number():
    """тест двоичного числа"""
    content = 'const n = 0b1010;\n$(n)\n'
    path = os.path.join(TESTS_DIR, 'tmp_bin.cfg')
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    code, out, _ = run_translator(path)
    os.remove(path)
    assert code == EXIT_OK
    assert json.loads(out) == 10


def test_array_with_dots():
    """тест массива с точками-разделителями"""
    content = '{ 0b1. 0b10. 0b11 }\n'
    path = os.path.join(TESTS_DIR, 'tmp_arr.cfg')
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    code, out, _ = run_translator(path)
    os.remove(path)
    assert code == EXIT_OK
    assert json.loads(out) == [1, 2, 3]


def test_dict_begin_end():
    """тест словаря begin end"""
    content = 'begin\n    a := 0b1;\n    b := 0b10\nend\n'
    path = os.path.join(TESTS_DIR, 'tmp_dict.cfg')
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    code, out, _ = run_translator(path)
    os.remove(path)
    assert code == EXIT_OK
    assert json.loads(out) == {'a': 1, 'b': 2}


def test_comment_ignored():
    """тест игнорирования многострочных комментариев"""
    content = '#= это комментарий =#\n0b101\n'
    path = os.path.join(TESTS_DIR, 'tmp_comment.cfg')
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    code, out, _ = run_translator(path)
    os.remove(path)
    assert code == EXIT_OK
    assert json.loads(out) == 5


def test_postfix_addition():
    """тест постфиксного сложения"""
    content = 'const a = 0b1010;\nconst b = 0b101;\n$(a b +)\n'
    path = os.path.join(TESTS_DIR, 'tmp_add.cfg')
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    code, out, _ = run_translator(path)
    os.remove(path)
    assert code == EXIT_OK
    assert json.loads(out) == 15


def test_postfix_subtraction():
    """тест постфиксного вычитания"""
    content = 'const a = 0b1100;\nconst b = 0b10;\n$(a b -)\n'
    path = os.path.join(TESTS_DIR, 'tmp_sub.cfg')
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    code, out, _ = run_translator(path)
    os.remove(path)
    assert code == EXIT_OK
    assert json.loads(out) == 10


def test_postfix_multiplication():
    """тест постфиксного умножения"""
    content = 'const a = 0b1010;\nconst b = 0b10;\n$(a b *)\n'
    path = os.path.join(TESTS_DIR, 'tmp_mul.cfg')
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    code, out, _ = run_translator(path)
    os.remove(path)
    assert code == EXIT_OK
    assert json.loads(out) == 20


def test_postfix_division():
    """тест постфиксного деления"""
    content = 'const a = 0b10100;\nconst b = 0b10;\n$(a b /)\n'
    path = os.path.join(TESTS_DIR, 'tmp_div.cfg')
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    code, out, _ = run_translator(path)
    os.remove(path)
    assert code == EXIT_OK
    assert json.loads(out) == 10


def test_chr_function():
    """тест функции chr"""
    content = 'const code = 0b1000001;\n$(code chr)\n'
    path = os.path.join(TESTS_DIR, 'tmp_chr.cfg')
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    code, out, _ = run_translator(path)
    os.remove(path)
    assert code == EXIT_OK
    assert json.loads(out) == 'A'


def test_len_function():
    """тест функции len"""
    content = 'const s = [[hello]];\n$(s len)\n'
    path = os.path.join(TESTS_DIR, 'tmp_len.cfg')
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    code, out, _ = run_translator(path)
    os.remove(path)
    assert code == EXIT_OK
    assert json.loads(out) == 5


def test_nested_dict():
    """тест вложенного словаря"""
    content = 'begin\n    inner := begin\n        x := 0b1\n    end\nend\n'
    path = os.path.join(TESTS_DIR, 'tmp_nested.cfg')
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    code, out, _ = run_translator(path)
    os.remove(path)
    assert code == EXIT_OK
    assert json.loads(out) == {'inner': {'x': 1}}


def test_nested_array():
    """тест вложенного массива"""
    content = '{ { 0b1. 0b10 }. { 0b11. 0b100 } }\n'
    path = os.path.join(TESTS_DIR, 'tmp_nest_arr.cfg')
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    code, out, _ = run_translator(path)
    os.remove(path)
    assert code == EXIT_OK
    assert json.loads(out) == [[1, 2], [3, 4]]


def test_example_game():
    """тест примера конфигурации игрового персонажа"""
    code, out, err = run_translator(EXAMPLE_GAME)
    assert code == EXIT_OK, f'ошибка: {err}'
    data = json.loads(out)
    assert data['name'] == 'Arthur'
    assert data['class'] == 'Warrior'
    assert data['hp'] == 328
    assert data['damage'] == 50
    assert data['skills'] == ['Strike', 'Block', 'Dash']
    assert data['name_len'] == 6
    assert data['symbol'] == 'A'


def test_example_server():
    """тест примера конфигурации веб-сервера"""
    code, out, err = run_translator(EXAMPLE_SERVER)
    assert code == EXIT_OK, f'ошибка: {err}'
    data = json.loads(out)
    assert data['host'] == '0.0.0.0'
    assert data['port'] == 824
    assert data['workers'] == 4
    assert data['logging']['level'] == 'info'
    assert data['logging']['max_size'] == 976
    assert data['ssl']['enabled'] == 1
    assert data['host_len'] == 7


def test_example_menu():
    """тест примера конфигурации меню ресторана"""
    code, out, err = run_translator(EXAMPLE_MENU)
    assert code == EXIT_OK, f'ошибка: {err}'
    data = json.loads(out)
    assert data['restaurant'] == 'Forest Glade'
    assert data['currency'] == 'RUB'
    assert data['currency_len'] == 3
    assert len(data['categories']) == 2
    assert data['categories'][0]['name'] == 'Soups'
    assert data['categories'][0]['dishes'][0]['price'] == 15
    assert data['categories'][1]['dishes'][0]['price'] == 60


def test_missing_file():
    """тест ошибки при отсутствии файла"""
    code, _, err = run_translator('nonexistent.cfg')
    assert code == EXIT_ERROR


def test_syntax_error():
    """тест синтаксической ошибки"""
    content = 'const x = ;\n'
    path = os.path.join(TESTS_DIR, 'tmp_err.cfg')
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    code, _, err = run_translator(path)
    os.remove(path)
    assert code == EXIT_ERROR