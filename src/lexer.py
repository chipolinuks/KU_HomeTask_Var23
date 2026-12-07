"""лексер для учебного конфигурационного языка, использует библиотеку sly"""
from sly import Lexer

DELIM_LEN = 2

class ConfigLexer(Lexer):
    """лексер для разбора конфигурационного языка на токены"""

    tokens = {
        'CONST', 'BEGIN', 'END', 'CHR', 'LEN',
        'NUMBER', 'STRING', 'NAME',
        'LBRACE', 'RBRACE', 'DOT', 'SEMI',
        'COLON_EQ', 'ASSIGN', 'DOLLAR',
        'LPAREN', 'RPAREN',
        'PLUS', 'MINUS', 'TIMES', 'DIVIDE'
    }

    ignore = ' \t\r'

    @_(r'#=[\s\S]*?=#')
    def COMMENT(self, token):
        """игнорирование многострочных комментариев"""
        self.lineno += token.value.count('\n')

    @_(r'0[bB][01]+')
    def NUMBER(self, token):
        """токен двоичного числа"""
        return token

    @_(r'\[\[[\s\S]*?\]\]')
    def STRING(self, token):
        """токен строки в двойных квадратных скобках"""
        token.value = token.value[DELIM_LEN:-DELIM_LEN]
        return token

    @_(r'[_a-zA-Z][_a-zA-Z0-9]*')
    def NAME(self, token):
        """токен имени или ключевого слова"""
        keywords = {
            'const': 'CONST',
            'begin': 'BEGIN',
            'end': 'END',
            'chr': 'CHR',
            'len': 'LEN'
        }
        token.type = keywords.get(token.value, 'NAME')
        return token

    COLON_EQ = r':='
    ASSIGN = r'='
    LBRACE = r'\{'
    RBRACE = r'\}'
    DOT = r'\.'
    SEMI = r';'
    DOLLAR = r'\$'
    LPAREN = r'\('
    RPAREN = r'\)'
    PLUS = r'\+'
    MINUS = r'-'
    TIMES = r'\*'
    DIVIDE = r'/'

    @_(r'\n+')
    def ignore_newline(self, token):
        """подсчет номеров строк при пропуске переносов"""
        self.lineno += len(token.value)

    def error(self, token):
        """обработка и вывод лексических ошибок"""
        print(f"ошибка на строке {self.lineno}: "
              f"неожиданный символ '{token.value[0]}'")
        self.index += 1