tabela_simbolos = []
escopos = {"GLOBAL": []}
rotinas = {}
rotinas_temp = {}
arrays = {}
records = {}

dicionario_constantes = {}
dicionario_tipos = {}
dicionario_variaveis = {}
dicionario_campos_record = {}
dicionario_rotinas = {}

lista_de_tipos = []


def add_tabela_simbolos(nome, classificacao, tipo, escopo, qtd, ordem):
    tabela_simbolos.append(
        {"nome": nome, "classificacao": classificacao, "tipo": tipo, "escopo": escopo, "qtd": qtd, "ordem": ordem})


def get_constantes(no):
    if no.filhos[0].filhos[1].tipo == "numero":
        if "." in str(no.filhos[0].filhos[1].valor):
            dicionario_constantes[no.filhos[0].filhos[0].valor] = {
                "tipo": "real"}
            add_tabela_simbolos(
                no.filhos[0].filhos[0].valor, "CONSTANTE", "real", "GLOBAL", None, None)
            dicionario_variaveis[no.filhos[0].filhos[0].valor+"_GLOBAL"] = {
                "tipo": "real"
            }
        else:
            dicionario_constantes[no.filhos[0].filhos[0].valor] = {
                "tipo": "integer"}
            add_tabela_simbolos(
                no.filhos[0].filhos[0].valor, "CONSTANTE", "integer", "GLOBAL", None, None)
            dicionario_variaveis[no.filhos[0].filhos[0].valor+"_GLOBAL"] = {
                "tipo": "integer"
            }
    elif no.filhos[0].filhos[1].tipo == "const_valor":
        dicionario_constantes[no.filhos[0].filhos[0].valor] = {
            "tipo": "string"}
        add_tabela_simbolos(no.filhos[0].filhos[0].valor,
                            "CONSTANTE", "string", "GLOBAL", None, None)
        dicionario_variaveis[no.filhos[0].filhos[0].valor+"_GLOBAL"] = {
            "tipo": "string"
        }
    if str(no.filhos[1].tipo) == "list_const" and "empty" not in str(no.filhos[1].valor):
        get_constantes(no.filhos[1])


def get_tipos(no):
    if no.filhos[0].filhos[1].tipo == "array":
        dicionario_tipos[no.filhos[0].filhos[0].valor] = {
            "tipo": "array",
            "tamanho": str(no.filhos[0].filhos[1].filhos[0].valor),
            "tipo_array": no.filhos[0].filhos[1].filhos[1].valor
        }
        add_tabela_simbolos(no.filhos[0].filhos[0].valor,
                            "TIPO", "array", "GLOBAL", no.filhos[0].filhos[1].filhos[0].valor, None)
    elif no.filhos[0].filhos[1].tipo == "record":
        dicionario_tipos[no.filhos[0].filhos[0].valor] = {
            "tipo": "record",
            "campos": [],
        }
        add_tabela_simbolos(no.filhos[0].filhos[0].valor,
                            "TIPO", "record", "GLOBAL", None, None)
        get_campos(no.filhos[0].filhos[1].filhos[0],
                   no.filhos[0].filhos[0].valor)
    if str(no.filhos[1].tipo) == "list_tipos" and "empty" not in str(no.filhos[1].valor):
        get_tipos(no.filhos[1])


def get_campos(no, escopo):
    dicionario_tipos[escopo]["campos"].append(
        {
            "Nome": no.filhos[0].valor,
            "Tipo_campo": no.filhos[1].valor
        }
    )
    add_tabela_simbolos(no.filhos[0].valor,
                        "CAMPO", no.filhos[1].valor, escopo, None, None)
    if str(no.filhos[2].tipo) == "lista_campos" and "empty" not in str(no.filhos[2].valor):
        get_campos(no.filhos[2].filhos[0], escopo)


def get_var(no, escopo):
    if no.valor == "empty":
        return
    if no.filhos[0].filhos[2].valor not in lista_de_tipos:
        raise Exception("Tipo não declarado: " + no.filhos[0].filhos[2].valor)
    if no.filhos[0].filhos[1].tipo == "lista_id" and "empty" not in str(no.filhos[0].filhos[1].valor):
        ids_vars = get_lista_id(no.filhos[0].filhos[1], [
                                no.filhos[0].filhos[0].valor])
    else:
        ids_vars = [no.filhos[0].filhos[0].valor]
    for i in ids_vars:
        if escopo == "GLOBAL":
            if i in dicionario_variaveis:
                raise Exception("Variável já declarada: " + i)
            add_tabela_simbolos(
                i, "VARIAVEL", no.filhos[0].filhos[2].valor, escopo, None, None)
            dicionario_variaveis[i] = {
                "tipo": no.filhos[0].filhos[2].valor,
                "escopo": escopo
            }
        else:
            if i+"_"+escopo in dicionario_variaveis:
                raise Exception("Variável já declarada: " + i)
            add_tabela_simbolos(
                i, "VARIAVEL", no.filhos[0].filhos[2].valor, escopo, None, None)
            dicionario_variaveis[i+"_"+escopo] = {
                "tipo": no.filhos[0].filhos[2].valor,
                "escopo": escopo
            }
    if str(no.filhos[1].tipo) == "list_var" and "empty" not in str(no.filhos[1].valor):
        get_var(no.filhos[1], escopo)


def get_parametros(no,  escopo):
    get_campos_param(no.filhos[0], escopo)


def get_campos_param(no, escopo, count=1):
    if no.valor == "empty":
        return
    elif no.filhos[1].valor not in lista_de_tipos:
        raise Exception("Tipo não declarado: " + no.filhos[1].valor)
    if no.filhos[0].tipo == "ID":
        add_tabela_simbolos(
            no.filhos[0].valor, "PARAMETRO", no.filhos[1].valor, escopo, None, count)
        dicionario_variaveis[no.filhos[0].valor+"_"+escopo] = {
            "tipo": no.filhos[1].valor,
            "escopo": escopo
        }
    if no.filhos[2].tipo == "lista_campos" and "empty" not in str(no.filhos[2].valor):
        get_campos_param(no.filhos[2].filhos[0], escopo, count+1)


def get_lista_id(no, ids_vars):
    if no.filhos[1].tipo == "lista_id" and "empty" in str(no.filhos[1].valor):
        ids_vars.append(no.filhos[0].valor)
    else:
        ids_vars.append(no.filhos[0].valor)
        get_lista_id(no.filhos[1], ids_vars)
    return ids_vars


def count_num_params(no, count=0):
    if no.valor == "empty":
        return count
    elif no.filhos[2].valor == "empty":
        return count+1
    else:
        count += 1
        return count_num_params(no.filhos[2].filhos[0], count)


def get_rotinas(no):
    if no.filhos[2].valor == "empty":
        add_tabela_simbolos(
            no.filhos[0].valor, "FUNCAO", "", "GLOBAL", count_num_params(no.filhos[1].filhos[0]), None)
        dicionario_variaveis[no.filhos[0].valor] = {
            "tipo": "", "escopo": "GLOBAL"}
        dicionario_rotinas[no.filhos[0].valor] = {
            "tipo": "", "params": []}
    else:
        add_tabela_simbolos(
            no.filhos[0].valor, "FUNCAO", no.filhos[2].filhos[0].valor, "GLOBAL", count_num_params(no.filhos[1].filhos[0]), None)
        dicionario_variaveis[no.filhos[0].valor] = {
            "tipo": no.filhos[2].filhos[0].valor, "escopo": "GLOBAL"}
        dicionario_rotinas[no.filhos[0].valor] = {
            "tipo": no.filhos[2].filhos[0].valor, "params": []}
    get_parametros(no.filhos[1], no.filhos[0].valor)
    for i in tabela_simbolos:
        if i["classificacao"] == "PARAMETRO" and i["escopo"] == no.filhos[0].valor:
            dicionario_rotinas[no.filhos[0].valor]["params"].append(
                {i["nome"]: {"tipo": i["tipo"]}})
    get_var(no.filhos[3], no.filhos[0].valor)
    get_bloco(no.filhos[4], no.filhos[0].valor)
    if "empty" not in str(no.filhos[5].valor):
        get_rotinas(no.filhos[5])


def get_bloco(no, escopo):
    for i in no.filhos:
        if i.tipo == "atrib_comando":
            analisar_atrib_comando(i, escopo)
        elif i.tipo == "while":
            analisar_while(i, escopo)
        elif i.tipo == "if":
            analisar_if(i, escopo)
        elif i.tipo == "lista_com":
            analisar_lista_com(i, escopo)


def analisar_lista_com(no, escopo):
    if no.valor == "empty":
        return
    if no.filhos[0].tipo == "atrib_comando":
        analisar_atrib_comando(no.filhos[0], escopo)
    elif no.filhos[0].tipo == "while":
        analisar_while(no.filhos[0], escopo)
    elif no.filhos[0].tipo == "if":
        analisar_if(no.filhos[0], escopo)
    elif no.filhos[0].tipo == "read":
        analisar_read(no.filhos[0], escopo)
    if str(no.filhos[1].tipo) == "lista_com" and "empty" not in str(no.filhos[1].valor):
        analisar_lista_com(no.filhos[1], escopo)


def analisar_atrib_comando(no, escopo):
    tipo_id = get_type(no.filhos[0].valor, escopo)
    if no.filhos[1].tipo == "chamada_funcao":
        analisar_chamada_funcao(no, escopo)
    elif no.filhos[2].tipo == "atrib" and no.filhos[2].filhos[0].tipo == "numero":
        id = str(no.filhos[2].filhos[0].valor).replace("NUMERO: ", "")
        if "." in id and tipo_id != "real":
            raise Exception(
                "Tipo da variável é integer: " + no.filhos[0].valor)
        if not "." in id and tipo_id == "real":
            raise Exception(
                "Tipo da variável é real: " + no.filhos[0].valor)
        elif tipo_id == "string":
            raise Exception(
                "Tipo da variável é string: " + no.filhos[0].valor)
    elif no.filhos[2].tipo == "atrib" and no.filhos[2].filhos[0].tipo == "const_valor":
        id = str(no.filhos[2].filhos[0].valor)
        if tipo_id != "string":
            raise Exception(
                "Tipo da variável é string: " + no.filhos[0].valor)
    elif no.filhos[2].tipo == "atrib" and no.filhos[2].filhos[0].tipo == "valor_id" and no.filhos[2].filhos[0].filhos[1].tipo == "acesso_indice":
        tipo_para_comparar = get_type(no.filhos[0].valor, escopo)
        tipo_array = get_type(no.filhos[2].filhos[0].filhos[0].valor, escopo)
        if dicionario_tipos[tipo_array]["tipo"] != "array":
            raise Exception(
                "Tipo da variável é array: " +
                no.filhos[2].filhos[0].filhos[0].valor
            )
        if tipo_para_comparar != dicionario_tipos[tipo_array]["tipo_array"]:
            raise Exception(
                "Tipo da variável é " + tipo_para_comparar +
                " e não " + dicionario_tipos[tipo_array]["tipo_array"]
            )
        analisar_array(no.filhos[2].filhos[0], escopo)
    elif no.filhos[2].tipo == "atrib" and no.filhos[2].filhos[0].tipo == "valor_id" and no.filhos[2].filhos[0].filhos[1].tipo == "chamada_funcao":
        tipo_para_comparar = get_type(no.filhos[0].valor, escopo)
        tipo_funcao = dicionario_rotinas[no.filhos[2]
                                         .filhos[0].filhos[0].valor]["tipo"]
        if tipo_para_comparar != tipo_funcao:
            raise Exception(
                "Tipo da variável é " + tipo_para_comparar +
                " e não " + tipo_funcao
            )
        analisar_chamada_funcao(no.filhos[2].filhos[0], escopo)
    elif no.filhos[2].tipo == "atrib" and no.filhos[2].filhos[0].tipo == "valor_id" and no.filhos[2].filhos[0].filhos[1].tipo == "acesso_campo":
        tipo_para_comparar = get_type(no.filhos[0].valor, escopo)
        tipo_record = analisar_record(
            no.filhos[2].filhos[0].filhos[0].valor, no.filhos[2].filhos[0].filhos[1].filhos[0].valor, escopo)
        if dicionario_tipos[tipo_record]["tipo"] != "record":
            raise Exception(
                "Tipo da variável é record: " +
                no.filhos[2].filhos[0].filhos[0].valor
            )
        if tipo_para_comparar != tipo_record:
            raise Exception(
                "Tipo da variável é " + tipo_para_comparar +
                " e não " + tipo_record
            )
    elif no.filhos[2].filhos[0].tipo == "exp_mat":
        tipo_para_comparar = get_type(no.filhos[0].valor, escopo)
        analisar_exp_mat(no.filhos[2].filhos[0], escopo, tipo_para_comparar)


def analisar_while(no, escopo):
    analisar_exp_logica(no.filhos[0], escopo)
    get_bloco(no.filhos[1], escopo)


def analisar_if(no, escopo):
    analisar_exp_logica(no.filhos[0], escopo)
    get_bloco(no.filhos[1], escopo)
    if str(no.filhos[2].tipo) == "else" and "empty" not in str(no.filhos[2].valor):
        get_bloco(no.filhos[2].filhos[0], escopo)


def analisar_exp_logica(no, escopo):
    if no.filhos[0].tipo != "numero":
        if no.filhos[0].filhos[0].valor not in dicionario_variaveis and no.filhos[0].filhos[0].valor+"_"+escopo not in dicionario_variaveis:
            raise Exception("Variável não declarada: " +
                            no.filhos[0].filhos[0].valor)
    if no.filhos[2].tipo != "numero":
        if no.filhos[2].filhos[0].valor not in dicionario_variaveis and no.filhos[2].filhos[0].valor+"_"+escopo not in dicionario_variaveis:
            raise Exception("Variável não declarada: " +
                            no.filhos[2].filhos[0].valor)


def analisar_exp_mat(no, escopo, tipo_para_analisar):
    if no.filhos[0].tipo == "numero":
        if "." in str(no.filhos[0].valor) and tipo_para_analisar != "real":
            raise Exception(
                "Tipo da variável é integer: " + no.filhos[0].valor)
        if not "." in str(no.filhos[0].valor) and tipo_para_analisar == "real":
            raise Exception(
                "Tipo da variável é real: " + no.filhos[0].valor)
        elif tipo_para_analisar == "string":
            raise Exception(
                "Tipo da variável é string: " + no.filhos[0].valor)
    elif no.filhos[0].tipo == "valor_id":
        if no.filhos[0].filhos[1].tipo == "acesso_indice":
            tipo_array = get_type(
                no.filhos[0].filhos[0].valor, escopo)
            if dicionario_tipos[tipo_array]["tipo"] != "array":
                raise Exception(
                    "Tipo da variável é array: " +
                    no.filhos[0].filhos[0].valor
                )
            if tipo_para_analisar != dicionario_tipos[tipo_array]["tipo_array"]:
                raise Exception(
                    "Tipo da variável é " + tipo_para_analisar +
                    " e não " + dicionario_tipos[tipo_array]["tipo_array"]
                )
            analisar_array(no.filhos[0], escopo)
        elif no.filhos[0].filhos[1].tipo == "chamada_funcao":
            if no.filhos[0].filhos[0].valor not in dicionario_rotinas:
                raise Exception(
                    "Função não declarada: " +
                    no.filhos[0].filhos[0].valor
                )
            if tipo_para_analisar != dicionario_rotinas[no.filhos[0].filhos[0].valor]["tipo"]:
                raise Exception(
                    "Tipo da variável é " + tipo_para_analisar +
                    " e não " +
                    dicionario_rotinas[no.filhos[0].filhos[0].valor]["tipo"]
                )
            analisar_chamada_funcao(no.filhos[0], escopo)
        elif no.filhos[0].filhos[1].tipo == "acesso_campo":
            tipo_record = analisar_record(
                no.filhos[0].filhos[0].valor, no.filhos[0].filhos[1].filhos[0].valor, escopo)
            if dicionario_tipos[tipo_record]["tipo"] != "record":
                raise Exception(
                    "Tipo da variável é record: " +
                    no.filhos[0].filhos[0].valor
                )
            if tipo_para_analisar != tipo_record:
                raise Exception(
                    "Tipo da variável é " + tipo_para_analisar +
                    " e não " + tipo_record
                )
        elif no.filhos[0].filhos[0].valor not in dicionario_variaveis and no.filhos[0].filhos[0].valor+"_"+escopo not in dicionario_variaveis:
            raise Exception("Variável não declarada: " +
                            no.filhos[0].filhos[0].valor)
        elif get_type(no.filhos[0].filhos[0].valor, escopo) != tipo_para_analisar:
            print(no)
            raise Exception("Tipo da variável não é o mesmo da expressão: " +
                            no.filhos[0].filhos[0].valor, get_type(no.filhos[0].filhos[0].valor, escopo), tipo_para_analisar)
    if no.filhos[2].tipo == "numero":
        if "." in str(no.filhos[2].valor) and tipo_para_analisar != "real":
            raise Exception(
                "Tipo da variável é integer: " + no.filhos[0].valor)
        if not "." in str(no.filhos[2].valor) and tipo_para_analisar == "real":
            raise Exception(
                "Tipo da variável é real: " + no.filhos[0].valor)
        elif tipo_para_analisar == "string":
            raise Exception(
                "Tipo da variável é string: " + no.filhos[0].valor)
    elif no.filhos[2].tipo == "valor_id":
        if no.filhos[2].filhos[1].tipo == "acesso_indice":
            tipo_array = get_type(
                no.filhos[2].filhos[0].valor, escopo)
            if dicionario_tipos[tipo_array]["tipo"] != "array":
                raise Exception(
                    "Tipo da variável é array: " +
                    no.filhos[2].filhos[0].valor
                )
            if tipo_para_analisar != dicionario_tipos[tipo_array]["tipo_array"]:
                raise Exception(
                    "Tipo da variável é " + tipo_para_analisar +
                    " e não " + dicionario_tipos[tipo_array]["tipo_array"]
                )
            analisar_array(no.filhos[2], escopo)
        elif no.filhos[2].filhos[1].tipo == "acesso_campo":
            tipo_record = analisar_record(
                no.filhos[2].filhos[0].valor, no.filhos[2].filhos[1].filhos[0].valor, escopo)
            if dicionario_tipos[tipo_record]["tipo"] != "record":
                raise Exception(
                    "Tipo da variável é record: " +
                    no.filhos[2].filhos[0].valor
                )
            if tipo_para_analisar != tipo_record:
                raise Exception(
                    "Tipo da variável é " + tipo_para_analisar +
                    " e não " + tipo_record
                )
        elif no.filhos[2].filhos[0].valor not in dicionario_variaveis and no.filhos[2].filhos[0].valor+"_"+escopo not in dicionario_variaveis:
            raise Exception("Variável não declarada: " +
                            no.filhos[2].filhos[0].valor)
        elif get_type(no.filhos[2].filhos[0].valor, escopo) != tipo_para_analisar:
            raise Exception("Tipo da variável não é o mesmo da expressão: " +
                            no.filhos[2].filhos[0].valor)


def analisar_read(no, escopo):
    if no.filhos[1].tipo == "acesso_campo":
        id = str(no.filhos[0].valor).replace("ID: ", "").strip()
        campo = str(no.filhos[1].filhos[0].valor)
        analisar_record(id, campo, escopo)


def analisar_array(no, escopo):
    if no.filhos[1].filhos[0].tipo == "numero":
        indice = int(str(no.filhos[1].filhos[0].valor).replace("NUMERO: ", ""))
        if no.filhos[0].valor in dicionario_variaveis:
            tipo = dicionario_variaveis[no.filhos[0].valor]["tipo"]
            tamanho = int(dicionario_tipos[tipo]["tamanho"])
        elif no.filhos[0].valor+"_"+escopo in dicionario_variaveis:
            tipo = dicionario_variaveis[no.filhos[0].valor+"_"+escopo]["tipo"]
            tamanho = int(dicionario_tipos[tipo]["tamanho"])
        if indice >= tamanho or indice < 1:
            raise Exception("Índice inválido: " +
                            no.filhos[0].valor)


def analisar_record(id, campo, escopo):
    if id in dicionario_variaveis:
        if dicionario_variaveis[id]["tipo"] not in dicionario_tipos:
            raise Exception("Variável não é do tipo record: " + id)
        tipo = dicionario_tipos[dicionario_variaveis[id]["tipo"]]["tipo"]
        if tipo != "record":
            raise Exception("Variável não é do tipo record: " + id)
        campos = dicionario_tipos[dicionario_variaveis[id]["tipo"]]["campos"]
        campos_list = []
        for i in campos:
            campos_list.append(i["Nome"])
        if campo not in campos_list:
            raise Exception("Campo " + campo +
                            " não pertence ao record: " + id)
        else:
            for i in campos:
                if i["Nome"] == campo:
                    return i["Tipo_campo"]
    if id+"_"+escopo in dicionario_variaveis:
        if dicionario_variaveis[id+"_"+escopo]["tipo"] not in dicionario_tipos:
            raise Exception(
                "Variável não é do tipo record: " + id+"_"+escopo)
        tipo = dicionario_tipos[dicionario_variaveis[id +
                                                     "_"+escopo]["tipo"]]["tipo"]
        if tipo != "record":
            raise Exception(
                "Variável não é do tipo record: " + id+"_"+escopo)
        campos = dicionario_tipos[dicionario_variaveis[id +
                                                       "_"+escopo]["tipo"]]["campos"]
        campos_list = []
        for i in campos:
            campos_list.append(i["Nome"])
        if campo not in campos_list:
            raise Exception("Campo " + campo +
                            " não pertence ao record: " + id+"_"+escopo)
        else:
            for i in campos:
                if i["Nome"] == campo:
                    return i["Tipo_campo"]


def analisar_chamada_funcao(no, escopo):
    if no.filhos[0].valor not in dicionario_rotinas:
        raise Exception("Função não declarada: " + no.filhos[0].valor)
    count = count_params(no.filhos[1].filhos[0], escopo)
    if len(dicionario_rotinas[no.filhos[0].valor]["params"]) != count:
        raise Exception("Quantidade de parâmetros incorreta",
                        len(dicionario_rotinas[no.filhos[0].valor]["params"]), count)
    analisar_params_funcao(no.filhos[1].filhos[0], escopo, no.filhos[0].valor)


def count_params(no, escopo, count=0):
    if no.tipo == "valor_id":
        return count+1
    if "empty" in str(no.filhos[2].valor):
        return count+1
    else:
        count += 1
        return count_params(no.filhos[2].filhos[0], escopo, count)


def analisar_params_funcao(no, escopo, id_funcao):
    if no.tipo == "valor_id":
        tipo_param = dicionario_variaveis[no.filhos[0].valor +
                                          "_"+id_funcao]["tipo"]
        tipo_atrib = dicionario_variaveis[no.filhos[0].valor +
                                          "_"+escopo]["tipo"]
        if tipo_atrib != tipo_param:
            raise Exception("Tipo do parâmetro " + no.filhos[0].valor +
                            " é diferente do atributo " + no.filhos[1].filhos[1].valor)
        return
    if no.filhos[0].valor+"_"+id_funcao not in dicionario_variaveis:
        raise Exception("Variável não declarada: " + no.filhos[0].valor)
    elif no.filhos[1].tipo == "valor_id":
        if no.filhos[1].filhos[0].valor+"_"+id_funcao not in dicionario_variaveis and no.filhos[1].filhos[0].valor not in dicionario_variaveis \
                and no.filhos[1].filhos[0].valor+"_"+escopo not in dicionario_variaveis:
            raise Exception("Variável não declarada: " +
                            no.filhos[1].filhos[0].valor)
        elif no.filhos[1].filhos[1].valor in dicionario_variaveis:
            tipo_param = dicionario_variaveis[no.filhos[0].valor +
                                              "_"+id_funcao]["tipo"]
            tipo_atrib = dicionario_variaveis[no.filhos[1].filhos[1].valor]["tipo"]
            if tipo_param != tipo_atrib:
                raise Exception("Tipo do parâmetro " + no.filhos[0].valor +
                                " é diferente do tipo da variável " + no.filhos[1].filhos[1].valor)
        elif no.filhos[1].filhos[1].valor+"_"+escopo in dicionario_variaveis:
            tipo_param = dicionario_variaveis[no.filhos[0].valor +
                                              "_"+id_funcao]["tipo"]
            tipo_atrib = dicionario_variaveis[no.filhos[1]
                                              .filhos[1].valor+"_"+escopo]["tipo"]
            if tipo_param != tipo_atrib:
                raise Exception("Tipo do parâmetro " + no.filhos[0].valor +
                                " é diferente do tipo da variável " +
                                no.filhos[1]
                                .filhos[1].valor+"_"+escopo)
    elif no.filhos[1].tipo == "numero":
        tipo_param = dicionario_variaveis[no.filhos[0].valor +
                                          "_"+id_funcao]["tipo"]
        if "." in str(no.filhos[1].valor) and tipo_param != "real":
            raise Exception(
                "Tipo da variável é integer: " + no.filhos[1].valor)
        elif "." not in str(no.filhos[1].valor) and tipo_param == "real":
            raise Exception(
                "Tipo da variável é real: " + no.filhos[1].valor)
        elif tipo_param == "string":
            raise Exception(
                "Tipo da variável é string: " + no.filhos[1].valor)
    if no.filhos[2].valor != "empty":
        analisar_params_funcao(no.filhos[2].filhos[0], escopo, id_funcao)


def get_type(id, escopo):
    if id in dicionario_variaveis:
        return dicionario_variaveis[id]["tipo"]
    elif id+"_"+escopo in dicionario_variaveis:
        return dicionario_variaveis[id+"_"+escopo]["tipo"]
    else:
        raise Exception("Variável não declarada: " + id)


def get_campos_record():
    for i in dicionario_tipos:
        if dicionario_tipos[i]["tipo"] == "record":
            for y in dicionario_tipos[i]["campos"]:
                dicionario_campos_record[y["Nome"]] = {"tipo": y["Tipo_campo"]}


def get_arrays():
    for i in dicionario_tipos:
        if dicionario_tipos[i]["tipo"] == "array":
            arrays[i] = int(dicionario_tipos[i]["tamanho"])


def get_records():
    campos = []
    for i in dicionario_tipos:
        if dicionario_tipos[i]["tipo"] == "record":
            for y in dicionario_tipos[i]["campos"]:
                campos.append(y["Nome"])
            records[i] = {"campos": campos}


def get_rotinas_dict():
    lista = []
    for i in dicionario_rotinas:
        for param in dicionario_rotinas[i]["params"]:
            if param[list(param.keys())[0]]["tipo"] in dicionario_tipos and dicionario_tipos[param[list(param.keys())[0]]["tipo"]]["tipo"]:
                param[list(param.keys())[
                      0]]["tipo"] += dicionario_tipos[param[list(param.keys())[0]]["tipo"]]["tipo_array"]
            lista.append(param)
        rotinas[i] = lista
        lista = []


def analisadorSemantico(arvore):
    declaracoes = arvore.filhos[0]
    consts = declaracoes.filhos[0]
    tipo = declaracoes.filhos[1]
    var = declaracoes.filhos[2]
    rots = declaracoes.filhos[3]
    bloco = arvore.filhos[1]

    get_constantes(consts)
    get_tipos(tipo)
    global lista_de_tipos
    lista_de_tipos = list(dicionario_tipos.keys()) + \
        ["integer", "real", "string"]
    get_var(var, "GLOBAL")
    get_campos_record()
    get_rotinas(rots)
    get_bloco(bloco, "GLOBAL")
    with open('tabela_simbolos.txt', 'w') as f:
        for i in tabela_simbolos:
            f.write(str(i))
            f.write('\n')
    get_arrays()
    get_records()
    get_rotinas_dict()
