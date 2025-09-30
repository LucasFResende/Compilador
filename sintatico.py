from ply import yacc
from lexico import tokens

# Classe para representar a árvore sintática


class NoArvore:
    def __init__(self, tipo, filhos=None, valor=None):
        self.tipo = tipo
        self.filhos = filhos if filhos else []
        self.valor = valor

    def __repr__(self):
        return self.to_string()

    def to_string(self, nivel=0):
        s = "  " * nivel + \
            f"{self.tipo}: {self.valor if self.valor is not None else ''}\n"
        for filho in self.filhos:
            if isinstance(filho, NoArvore):
                s += filho.to_string(nivel + 1)
            else:
                s += "  " * (nivel + 1) + str(filho) + "\n"
        return s


def p_programa(p):
    'programa : declaracoes BEGIN bloco'
    p[0] = NoArvore("programa", [p[1], p[3]])


def p_declaracoes(p):
    'declaracoes : def_const def_tipos def_var def_rot'
    p[0] = NoArvore("declaracoes", [p[1], p[2], p[3], p[4]])


def p_def_const(p):
    '''def_const : CONST constante OP_PONTO_VIRGULA list_const
                 | empty'''
    if len(p) > 2:
        p[0] = NoArvore("def_const", [p[2], p[4]])
        return
    else:
        p[0] = NoArvore("def_const", valor="empty")
        return


def p_list_const(p):
    '''list_const : constante OP_PONTO_VIRGULA list_const
            | empty'''
    if len(p) > 2:
        p[0] = NoArvore("list_const", [p[1], p[3]])
    else:
        p[0] = NoArvore("list_const", valor="empty")


def p_constante(p):
    'constante : ID OP_IGUAL_IGUAL const_valor'
    p[0] = NoArvore("constante", [NoArvore("ID", valor=p[1]), p[3]])


def p_const_valor(p):
    '''const_valor : CONST_VALOR
                   | exp_mat'''
    if isinstance(p[1], NoArvore):
        p[0] = p[1]
    else:
        p[0] = NoArvore("const_valor",  valor=p[1])


def p_def_tipos(p):
    '''def_tipos : TYPE tipo OP_PONTO_VIRGULA list_tipos
                 | empty'''
    if len(p) > 2:
        p[0] = NoArvore("def_tipos", [p[2], p[4]])
    else:
        p[0] = NoArvore("def_tipos", valor="empty")


def p_list_tipos(p):
    '''list_tipos : tipo OP_PONTO_VIRGULA list_tipos
           | empty'''
    if len(p) > 2:
        p[0] = NoArvore("list_tipos", [p[1], p[3]])
    else:
        p[0] = NoArvore("list_tipos", valor="empty")


def p_tipo(p):
    'tipo : id OP_IGUAL_IGUAL tipo_dado'
    p[0] = NoArvore("tipo", [p[1], p[3]])


def p_tipo_dado(p):
    '''tipo_dado : INTEGER
                 | REAL
                 | STRING
                 | ARRAY OP_ABRE_COLCHETES numero OP_FECHA_COLCHETES OF tipo_dado
                 | RECORD campos END
                 | ID'''

    if len(p) == 2:
        p[0] = NoArvore("tipo_dado", valor=p[1])
    elif p[1] == "array":
        p[0] = NoArvore("array", [p[3], p[6]])
    elif p[1] == "record":
        p[0] = NoArvore("record", [p[2]])
    else:
        p[0] = NoArvore("tipo_dado", valor=p[1])


def p_campos(p):
    'campos : ID OP_DOIS_PONTOS tipo_dado lista_campos'
    p[0] = NoArvore("campos", [NoArvore("ID", valor=p[1]), p[3], p[4]])


def p_lista_campos(p):
    '''lista_campos : OP_PONTO_VIRGULA campos
                    | empty'''
    if len(p) > 2:
        p[0] = NoArvore("lista_campos", [p[2]])
    else:
        p[0] = NoArvore("lista_campos", valor="empty")


def p_def_var(p):
    '''def_var : VAR variavel list_var
               | empty'''
    if len(p) > 2:
        p[0] = NoArvore("def_var", [p[2], p[3]])
    else:
        p[0] = NoArvore("def_var", valor="empty")


def p_list_var(p):
    '''list_var : OP_PONTO_VIRGULA variavel list_var
                | empty'''
    if len(p) > 2:
        p[0] = NoArvore("list_var", [p[2], p[3]])
    else:
        p[0] = NoArvore("list_var", valor="empty")


def p_variavel(p):
    'variavel : id lista_id OP_DOIS_PONTOS tipo_dado'
    p[0] = NoArvore("variavel", [p[1], p[2], p[4]])


def p_lista_id(p):
    '''lista_id : OP_VIRGULA id lista_id
                | empty'''
    if len(p) > 2:
        p[0] = NoArvore("lista_id", [p[2], p[3]])
    else:
        p[0] = NoArvore("lista_id", valor="empty")


def p_def_rot(p):
    '''def_rot : DEF id param_rot tipo_ret def_var bloco def_rot
               | empty'''
    if len(p) > 2:
        p[0] = NoArvore("def_rot", [p[2], p[3], p[4], p[5], p[6], p[7]])
    else:
        p[0] = NoArvore("def_rot", valor="empty")


def p_tipo_ret(p):
    '''tipo_ret : OP_DOIS_PONTOS_DOIS_PONTOS tipo_dado
                | empty'''
    if len(p) > 2:
        p[0] = NoArvore("tipo_ret", [p[2]])
    else:
        p[0] = NoArvore("tipo_ret", valor="empty")


def p_param_rot(p):
    '''param_rot : OP_ABRE_PARENTESES campos OP_FECHA_PARENTESES
                 | empty'''
    if len(p) > 2:
        p[0] = NoArvore("param_rot", [p[2]])
    else:
        p[0] = NoArvore("param_rot", valor="empty")


def p_bloco(p):
    'bloco : OP_DOIS_PONTOS comando lista_com END'
    p[0] = NoArvore("bloco", [p[2], p[3]])


def p_lista_com(p):
    '''lista_com : OP_PONTO_VIRGULA comando lista_com
                 | empty'''
    if len(p) > 2:
        p[0] = NoArvore("lista_com", [p[2], p[3]])
    else:
        p[0] = NoArvore("lista_com", valor="empty")


def p_comando(p):
    '''comando : id nome atrib
               | WHILE exp_logica DO bloco
               | IF exp_logica THEN bloco else
               | RETURN exp_logica
               | WRITE exp_mat
               | READ id nome'''
    if p[1] == "while":
        p[0] = NoArvore("while", [p[2], p[4]])
    elif p[1] == "if":
        p[0] = NoArvore("if", [p[2], p[4], p[5]])
    elif p[1] == "return":
        p[0] = NoArvore("return", [p[2]])
    elif p[1] == "write":
        p[0] = NoArvore("write", [p[2]])
    elif p[1] == "read":
        p[0] = NoArvore("read", [NoArvore("ID", valor=p[2]), p[3]])
    else:
        p[0] = NoArvore("atrib_comando", [p[1], p[2], p[3]])


def p_atrib(p):
    '''atrib : OP_ATRIBUICAO exp_mat
             | empty'''
    if len(p) > 2:
        p[0] = NoArvore("atrib", [p[2]])
    else:
        p[0] = NoArvore("atrib", valor="empty")


def p_else(p):
    '''else : ELSE bloco
             | empty'''
    if len(p) > 2:
        p[0] = NoArvore("else", [p[2]])
    else:
        p[0] = NoArvore("else", valor="empty")


def p_parametro(p):
    '''parametro : id OP_ATRIBUICAO valor lista_param
                 | id OP_LOG_IGUAL valor lista_param'''
    p[0] = NoArvore("parametro", [p[1], p[3], p[4]])


def p_lista_param(p):
    '''lista_param : OP_VIRGULA parametro
                   | empty'''
    if len(p) > 2:
        p[0] = NoArvore("lista_param", [p[2]])
    else:
        p[0] = NoArvore("lista_param", valor="empty")


def p_op_logico(p):
    '''op_logico : OP_LOG_MAIOR
                 | OP_LOG_MENOR
                 | OP_LOG_IGUAL
                 | OP_EXCLAMACAO
                 | OP_LOG_MAIOR_IGUAL
                 | OP_LOG_MENOR_IGUAL'''
    p[0] = NoArvore("op_logico", valor=p[1])


def p_exp_logica(p):
    '''exp_logica : exp_mat op_logico exp_logica
                  | exp_mat'''
    if len(p) > 2:
        p[0] = NoArvore("exp_logica", [p[1], p[2], p[3]])
    else:
        p[0] = p[1]


def p_exp_mat(p):
    '''exp_mat : valor op_mat exp_mat
               | valor'''
    if len(p) > 2:
        p[0] = NoArvore("exp_mat", [p[1], p[2], p[3]])
    else:
        p[0] = p[1]


def p_op_mat(p):
    '''op_mat : OP_MAT_MAIS
              | OP_MAT_MENOS
              | OP_MAT_VEZES
              | OP_MAT_DIVIDE'''
    p[0] = NoArvore("op_mat", valor=p[1])


def p_valor(p):
    '''valor : id nome
             | numero'''
    if len(p) > 2:
        p[0] = NoArvore("valor_id", [p[1], p[2]])
    else:
        p[0] = NoArvore("numero", valor=p[1])


def p_nome(p):
    '''nome : OP_PONTO id nome
            | OP_ABRE_COLCHETES valor OP_FECHA_COLCHETES
            | OP_ABRE_PARENTESES parametro OP_FECHA_PARENTESES
            | OP_ABRE_PARENTESES exp_mat OP_FECHA_PARENTESES
            | empty'''
    if len(p) == 4 and p[1] == '.':
        p[0] = NoArvore("acesso_campo", [p[2], p[3]])
    elif len(p) == 4 and p[1] == '[':
        p[0] = NoArvore("acesso_indice", [p[2]])
    elif len(p) == 4 and p[1] == '(':
        p[0] = NoArvore("chamada_funcao", [p[2]])
    else:
        p[0] = NoArvore("nome", valor="empty")


def p_id(p):
    '''id : ID'''
    p[0] = NoArvore("ID", valor=p[1])


def p_numero(p):
    '''numero : NUMERO'''
    p[0] = NoArvore("NUMERO", valor=p[1])


def p_empty(p):
    '''empty :'''
    p[0] = NoArvore("empty")


errossintaticos = []


def p_error(p):
    errossintaticos.append(p)
    print("ERRO: ", p)


parser = yacc.yacc()
