"""парсер и вычислитель, использует библиотеку sly"""
import json
from sly import Parser
from lexer import ConfigLexer

# константы для операций и функций
OP_ADD = '+'
OP_SUB = '-'
OP_MUL = '*'
OP_DIV = '/'
FUNC_CHR = 'chr'
FUNC_LEN = 'len'
ZERO = 0
MIN_OPERANDS = 2
MIN_ARGS = 1
JSON_INDENT = 2


class ConfigParser(Parser):
    """парсер конфигурационного языка на основе БНФ варианта 23"""

    tokens = ConfigLexer.tokens

    @_('program element')
    def program(self, p):
        """добавление элемента в программу"""
        p.program.append(p.element)
        return p.program

    @_('element')
    def program(self, p):
        """начало программы с одного элемента"""
        return [p.element]

    @_('CONST NAME ASSIGN value SEMI')
    def element(self, p):
        """объявление константы"""
        return ('const', p.NAME, p.value)

    @_('value')
    def element(self, p):
        """элемент как значение"""
        return p.value

    @_('NUMBER')
    def value(self, p):
        """числовое значение из двоичного представления"""
        return ('number', int(p.NUMBER, 2))

    @_('STRING')
    def value(self, p):
        """строковое значение"""
        return ('string', p.STRING)

    @_('LBRACE value_list RBRACE')
    def value(self, p):
        """массив значений"""
        return ('array', p.value_list)

    @_('BEGIN pair_list END')
    def value(self, p):
        """словарь пар имя-значение"""
        return ('dict', p.pair_list)

    @_('DOLLAR LPAREN rpn_tokens RPAREN')
    def value(self, p):
        """постфиксное выражение"""
        return ('expr', p.rpn_tokens)

    @_('value')
    def value_list(self, p):
        """начало списка значений массива"""
        return [p.value]

    @_('value_list DOT value')
    def value_list(self, p):
        """добавление значения в список через точку"""
        p.value_list.append(p.value)
        return p.value_list

    @_('pair')
    def pair_list(self, p):
        """начало списка пар словаря"""
        return [p.pair]

    @_('pair_list SEMI pair')
    def pair_list(self, p):
        """добавление пары в список через точку с запятой"""
        p.pair_list.append(p.pair)
        return p.pair_list

    @_('NAME COLON_EQ value')
    def pair(self, p):
        """пара имя-значение в словаре"""
        return (p.NAME, p.value)

    @_('rpn_tokens operand')
    def rpn_tokens(self, p):
        """добавление операнда к списку постфикса"""
        p.rpn_tokens.append(p.operand)
        return p.rpn_tokens

    @_('rpn_tokens PLUS')
    def rpn_tokens(self, p):
        """добавление операции сложения к списку постфикса"""
        p.rpn_tokens.append(('op', OP_ADD))
        return p.rpn_tokens

    @_('rpn_tokens MINUS')
    def rpn_tokens(self, p):
        """добавление операции вычитания к списку постфикса"""
        p.rpn_tokens.append(('op', OP_SUB))
        return p.rpn_tokens

    @_('rpn_tokens TIMES')
    def rpn_tokens(self, p):
        """добавление операции умножения к списку постфикса"""
        p.rpn_tokens.append(('op', OP_MUL))
        return p.rpn_tokens

    @_('rpn_tokens DIVIDE')
    def rpn_tokens(self, p):
        """добавление операции деления к списку постфикса"""
        p.rpn_tokens.append(('op', OP_DIV))
        return p.rpn_tokens

    @_('rpn_tokens CHR')
    def rpn_tokens(self, p):
        """добавление функции chr к списку постфикса"""
        p.rpn_tokens.append(('func', FUNC_CHR))
        return p.rpn_tokens

    @_('rpn_tokens LEN')
    def rpn_tokens(self, p):
        """добавление функции len к списку постфикса"""
        p.rpn_tokens.append(('func', FUNC_LEN))
        return p.rpn_tokens

    @_('operand')
    def rpn_tokens(self, p):
        """начало списка операндов"""
        return [p.operand]

    @_('NUMBER')
    def operand(self, p):
        """числовой операнд"""
        return ('num', int(p.NUMBER, 2))

    @_('STRING')
    def operand(self, p):
        """строковый операнд"""
        return ('str', p.STRING)

    @_('NAME')
    def operand(self, p):
        """именной операнд"""
        return ('name', p.NAME)

    def error(self, token):
        """обработка синтаксических ошибок парсера"""
        if token:
            print(f"синтаксическая ошибка на строке {token.lineno}: "
                  f"неожиданный токен '{token.value}'")
        else:
            print("синтаксическая ошибка: неожиданный конец файла")


def evaluate_expr(tokens, env):
    """вычисление постфиксного выражения через стек"""
    stack = []
    for token in tokens:
        kind = token[0]
        if kind == 'num':
            stack.append(token[1])
        elif kind == 'str':
            stack.append(token[1])
        elif kind == 'name':
            name = token[1]
            if name not in env:
                raise ValueError(f"неизвестная константа '{name}'")
            stack.append(env[name])
        elif kind == 'op':
            if len(stack) < MIN_OPERANDS:
                raise ValueError("недостаточно операндов")
            right = stack.pop()
            left = stack.pop()
            stack.append(apply_op(token[1], left, right))
        elif kind == 'func':
            if len(stack) < MIN_ARGS:
                raise ValueError("недостаточно аргументов")
            arg = stack.pop()
            stack.append(apply_func(token[1], arg))
    if len(stack) != MIN_ARGS:
        raise ValueError("выражение не вычислено до конца")
    return stack[0]


def apply_op(op, left, right):
    """применение бинарной арифметической операции"""
    if op == OP_ADD:
        return left + right
    if op == OP_SUB:
        return left - right
    if op == OP_MUL:
        return left * right
    if op == OP_DIV:
        if right == ZERO:
            raise ValueError("деление на ноль")
        return left // right
    raise ValueError(f"неизвестная операция '{op}'")


def apply_func(func, arg):
    """применение унарной функции chr или len"""
    if func == FUNC_CHR:
        return chr(int(arg))
    if func == FUNC_LEN:
        return len(arg)
    raise ValueError(f"неизвестная функция '{func}'")


def evaluate_ast(node, env):
    """рекурсивное вычисление узла AST с окружением констант"""
    kind = node[0]
    if kind == 'number':
        return node[1]
    if kind == 'string':
        return node[1]
    if kind == 'array':
        return [evaluate_ast(item, env) for item in node[1]]
    if kind == 'dict':
        return {name: evaluate_ast(val, env)
                for name, val in node[1]}
    if kind == 'expr':
        return evaluate_expr(node[1], env)
    raise ValueError(f"неизвестный узел '{kind}'")


def process_program(ast):
    """обход AST сбор констант и вычисление результата"""
    env = {}
    result = []
    for node in ast:
        if node[0] == 'const':
            name = node[1]
            value = evaluate_ast(node[2], env)
            env[name] = value
        else:
            result.append(evaluate_ast(node, env))
    if len(result) == MIN_ARGS:
        return result[0]
    return result


def to_json(data):
    """сериализация результата в JSON с отступами"""
    return json.dumps(data, ensure_ascii=False, indent=JSON_INDENT)