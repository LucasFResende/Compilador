import ply.lex as lex

reserved = {
    'if': 'IF',
    'else': 'ELSE',
    'while': 'WHILE',
    'const': 'CONST',
    'type': 'TYPE',
    'var': 'VAR',
    'def': 'DEF',
    'begin': 'BEGIN',
    'end': 'END',
    'do': 'DO',
    'then': 'THEN',
    'return': 'RETURN',
    'write': 'WRITE',
    'read': 'READ',
    'array': 'ARRAY',
    'of': 'OF',
    'record': 'RECORD',
    'integer': 'INTEGER',
    'real': 'REAL',
    'string': 'STRING',
}

tokens = ['OP_MAT_MAIS',       # +
          'OP_MAT_MENOS',      # -
          'OP_MAT_VEZES',      # *
          'OP_MAT_DIVIDE',     # /
          # Operadores de Execução
          'OP_DOIS_PONTOS',    # :
          'OP_PONTO_VIRGULA',  # ;
          'OP_VIRGULA',        # ,
          'OP_PONTO',          # .
          'OP_DOIS_PONTOS_DOIS_PONTOS',    # ::
          'OP_EXCLAMACAO',     # !
          # Operadores de Atribuição
          'OP_ATRIBUICAO',     # :=
          'OP_IGUAL_IGUAL',          # ==
          # Operadores Relacionais
          'OP_LOG_IGUAL',  # =
          'OP_LOG_MENOR',  # <
          'OP_LOG_MAIOR',  # >
          'OP_LOG_MENOR_IGUAL',  # <=
          'OP_LOG_MAIOR_IGUAL',  # >=
          # Operadores de Prioridade
          'OP_ABRE_PARENTESES',  # (
          'OP_FECHA_PARENTESES',  # )
          'OP_ABRE_COLCHETES',  # [
          'OP_FECHA_COLCHETES',  # ]
          # Identificadores
          'ID',  # id
          'NUMERO',  # numero
          'CONST_VALOR',

          ] + list(reserved.values())

# Regras de expressão regular (RegEx) para tokens simples
t_OP_MAT_MAIS = r'\+'
t_OP_MAT_MENOS = r'-'
t_OP_MAT_VEZES = r'\*'
t_OP_MAT_DIVIDE = r'/'

t_OP_DOIS_PONTOS = r'\:'
t_OP_PONTO_VIRGULA = r'\;'
t_OP_VIRGULA = r'\,'
t_OP_PONTO = r'\.'
t_OP_DOIS_PONTOS_DOIS_PONTOS = r'\:\:'
t_OP_EXCLAMACAO = r'\!'

t_OP_ATRIBUICAO = r'\:\='
t_OP_IGUAL_IGUAL = r'\=\='

t_OP_LOG_IGUAL = r'\='
t_OP_LOG_MENOR = r'\<'
t_OP_LOG_MAIOR = r'\>'
t_OP_LOG_MENOR_IGUAL = r'\<\='
t_OP_LOG_MAIOR_IGUAL = r'\>\='

t_OP_ABRE_PARENTESES = r'\('
t_OP_FECHA_PARENTESES = r'\)'
t_OP_ABRE_COLCHETES = r'\['
t_OP_FECHA_COLCHETES = r'\]'

t_IF = r'if'
t_ELSE = r'else'
t_WHILE = r'while'
t_CONST = r'const'
t_TYPE = r'type'
t_VAR = r'var'
t_DEF = r'def'
t_BEGIN = r'begin'
t_END = r'end'
t_DO = r'do'
t_THEN = r'then'
t_RETURN = r'return'
t_WRITE = r'write'
t_READ = r'read'
t_ARRAY = r'array'
t_OF = r'of'
t_RECORD = r'record'
t_INTEGER = r'integer'
t_REAL = r'real'

# Regras de expressão regular (RegEx) para tokens mais "complexos"


def t_CONST_VALOR(t):
    r'"[^"]*"'
    t.value = t.value.strip('"')
    return t


def t_ID(t):
    r'[a-zA-Z][a-zA-Z0-9_]*'
    t.type = reserved.get(t.value, 'ID')
    return t


def t_NUMERO(t):
    r'[0-9]+(\.[0-9]+)?'
    t.value = float(t.value) if '.' in t.value else int(t.value)
    return t


def t_newline(t):
    r'\n+'
    t.lexer.lineno += len(t.value)


# Regra de tratamento de erros
erroslexicos = []


def t_error(t):
    erroslexicos.append(t)
    t.lexer.skip(1)


lexer = lex.lex()
