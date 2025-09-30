from semantico import arrays, records, rotinas
temp = 2
temps = {}
labels = {}
parametros = {}
end_retorno = ""
end_chamada = ""
# label retorno chamada funcao = temp0
# variavel de retorno = temp1
# temporario verificao = temp2


def analisar_def_const(no, file):
    for f in no.filhos:
        if "constante" in str(f.tipo):
            get_constante(f, file)
        elif "list_const" in str(f.tipo):
            get_list_const(f.filhos, file)


def analisar_def_tipos(no, file):
    for f in no.filhos:
        if "tipo" == str(f.tipo):
            get_tipo(f, file)
        elif "list_tipos" in str(f.tipo):
            get_list_tipos(f.filhos, file)


def analisar_def_var(no, file, id=""):
    for f in no.filhos:
        if "variavel" in str(f.tipo):
            get_variavel(f, file, id)
        elif "list_var" in str(f.tipo) and "empty" not in str(f.valor):
            get_list_var(f.filhos, file, id)


def analisar_def_rot(no, file):
    id = ""
    for f in no.filhos:
        if "ID" in str(f.tipo):
            id = get_rot_label(f, file)
        elif "param_rot" in str(f.tipo):
            get_param_rot(f.filhos, file, id)
        elif "def_var" in str(f.tipo) and "empty" not in str(f.valor):
            analisar_def_var(f, file, id)
        elif "bloco" in str(f.tipo):
            analisar_bloco(f, file, id)
        elif "def_rot" in str(f.tipo):
            analisar_def_rot(f, file)


def analisar_bloco(no, file, id=""):
    for f in no.filhos:
        if "atrib_comando" in str(f.tipo):
            get_atrib_comando(f, file, id)
        elif "while" in str(f.tipo):
            get_while(f, file, id)
        elif "if" in str(f.tipo):
            get_if(f, file, id)
        elif "return" in str(f.tipo):
            get_return(f, file, id)
        elif "read" in str(f.tipo):
            get_read(f, file, id)
        elif "write" in str(f.tipo):
            get_write(f, file, id)
        elif "lista_com" in str(f.tipo) and "empty" not in str(f.valor):
            get_lista_com(f, file, id)


def analisar_exp_mat(no, f, id=""):
    global temp
    f1 = no.filhos[0]
    f2 = no.filhos[1]
    f3 = no.filhos[2]
    if "valor_id" in str(f1.tipo):
        r_temp1 = get_valor_id(f1, f, id)
    elif "numero" in str(f1.tipo):
        temp += 1
        r_temp1 = "temp" + str(temp)
    if "valor_id" in str(f3.tipo):
        r_temp2 = get_valor_id(f3, f, id)
    elif "numero" in str(f3.tipo):
        temp += 1
        r_temp2 = "temp" + str(temp)
        f.write(str({
            "INSTRUCAO": "LOD", "VALOR1": r_temp2, "VALOR2": str(f3.valor).replace("NUMERO:", "").replace("\n", "")
        })+"\n")

    if "+" == f2.valor:
        f.write(
            str({"INSTRUCAO": "ADD", "VALOR1": r_temp1, "VALOR2": r_temp2})+"\n")
    elif "-" == f2.valor:
        f.write(
            str({"INSTRUCAO": "INV", "VALOR1": r_temp2, "VALOR2": ""})+"\n"
        )
        f.write(
            str({"INSTRUCAO": "ADD", "VALOR1": r_temp1, "VALOR2": r_temp2})+"\n")
    elif "*" == f2.valor:
        temp += 1
        f.write(
            str({"INSTRUCAO": "MOV", "VALOR1": "temp" +
                str(temp), "VALOR2": r_temp2})+"\n"
        )
        temp += 1
        f.write(
            str({"INSTRUCAO": "LOD", "VALOR1": "temp"+str(temp), "VALOR2": "1"})+"\n"
        )
        f.write(
            str({"INSTRUCAO": "INV", "VALOR1": "temp"+str(temp), "VALOR2": ""})+"\n"
        )
        temp += 1
        f.write(
            str({"INSTRUCAO": "LOD", "VALOR1": "temp"+str(temp), "VALOR2": "label_mult"})+"\n")
        f.write(
            str({"INSTRUCAO": "ADD", "VALOR1": r_temp1, "VALOR2": r_temp2})+"\n"
        )
        f.write(
            str({"INSTRUCAO": "ADD", "VALOR1": "temp" +
                str(temp-2), "VALOR2": "temp" + str(temp-1)})+"\n"
        )
        f.write(
            str({"INSTRUCAO": "JNZ", "VALOR1": "temp"+str(temp),
                "VALOR2": "temp"+str(temp-2)})+"\n"
        )

    elif "/" == f2.valor:
        f.write(
            str({"INSTRUCAO": "DIV", "VALOR1": r_temp1, "VALOR2": r_temp2})+"\n")
    return r_temp1


def analisar_else(no, f, id=""):
    if no.valor == "empty":
        pass
    elif "bloco" in str(no.filhos[0].tipo):
        analisar_bloco(no.filhos[0], f, id)


def get_constante(no, f):
    global temp
    if "ID" in str(no.filhos[0].tipo):
        temp += 1
        temps[str(no.filhos[0].valor)] = "temp" + str(temp)
        f.write(str({"INSTRUCAO": "LOD", "VALOR1": "temp" +
                     str(temp), "VALOR2": str(no.filhos[1].valor).replace("NUMERO:", "").replace("\n", "")})+"\n")


def get_list_const(no, f):
    global temp
    if "ID" in str(no[0].filhos[0].tipo):
        temp += 1
        temps[str(no[0].filhos[0].valor)] = "temp" + str(temp)
        f.write(str({"INSTRUCAO": "LOD", "VALOR1": "temp" +
                     str(temp), "VALOR2": str(no[0].filhos[1].valor).replace("NUMERO:", "").replace("\n", "")})+"\n")
    if "list_const" in str(no[1].tipo) and "empty" not in str(no[1].valor):
        get_list_const(no[1].filhos, f)


def get_tipo(no, f):
    global temp
    if "ID" in str(no.filhos[0].tipo):
        temp += 1
        temps[str(no.filhos[0].valor)] = "temp" + str(temp)
        f.write(str({"INSTRUCAO": "LOD", "VALOR1": "temp" + str(temp),
                "VALOR2": str(no.filhos[0].valor)})+"\n")
    if "record" in str(no.filhos[1].tipo):
        get_campos(no.filhos[1].filhos[0], f)


def get_list_tipos(no, f):
    global temp
    if "ID" in str(no[0].filhos[0].tipo):
        temp += 1
        temps[str(no[0].filhos[0].valor)] = "temp" + str(temp)
        f.write(str({"INSTRUCAO": "LOD", "VALOR1": "temp" + str(temp),
                "VALOR2": str(no[0].filhos[0].valor)})+"\n")
    if "record" in str(no[0].filhos[1].tipo):
        get_campos(no[0].filhos[1].filhos[0], f)
    if "list_tipos" in str(no[1].tipo) and "empty" not in str(no[1].valor):
        get_list_tipos(no[1].filhos, f)


def get_campos(no, f):
    global temp
    if "ID" in str(no.filhos[0].tipo):
        temp += 1
        temps[str(no.filhos[0].valor)] = "temp" + str(temp)
        f.write(str({"INSTRUCAO": "LOD", "VALOR1": "temp" + str(temp),
                "VALOR2": str(no.filhos[0].valor)})+"\n")
    if "lista_campos" in str(no.filhos[2].tipo) and "empty" not in str(no.filhos[2].valor):
        get_campos(no.filhos[2].filhos[0], f)


def get_variavel(no, f, id=""):
    global temp
    if "ID" in str(no.filhos[0].tipo):
        temp += 1
        if id == "":
            temps[str(no.filhos[0].valor)] = "temp" + str(temp)
            f.write(str({"INSTRUCAO": "LOD", "VALOR1": "temp" + str(temp),
                    "VALOR2": str(no.filhos[0].valor)})+"\n")
        else:
            temps[str(no.filhos[0].valor)+"_"+id] = "temp" + str(temp)
            f.write(str({"INSTRUCAO": "LOD", "VALOR1": "temp" + str(temp),
                    "VALOR2": str(no.filhos[0].valor)+"_"+id})+"\n")
    if "lista_id" in str(no.filhos[1].tipo) and "empty" not in str(no.filhos[1].valor):
        get_lista_id(no.filhos[1], f, id)


def get_lista_id(no, f, id=""):
    global temp
    if "ID" in str(no.filhos[0].tipo):
        temp += 1
        if id == "":
            temps[str(no.filhos[0].valor)] = "temp" + str(temp)
            f.write(str({"INSTRUCAO": "LOD", "VALOR1": "temp" + str(temp),
                    "VALOR2": str(no.filhos[0].valor)})+"\n")
        else:
            temps[str(no.filhos[0].valor)+"_"+id] = "temp" + str(temp)
            f.write(str({"INSTRUCAO": "LOD", "VALOR1": "temp" + str(temp),
                    "VALOR2": str(no.filhos[0].valor)+"_"+id})+"\n")
    if "lista_id" in str(no.filhos[1].tipo) and "empty" not in str(no.filhos[1].valor):
        get_lista_id(no.filhos[1], f, id)


def get_list_var(no, f, id_rot=""):
    global temp
    id = ""
    if "ID" in str(no[0].filhos[0].tipo):
        id = str(no[0].filhos[0].valor)
        temp += 1
        if id_rot == "":
            temps[str(no[0].filhos[0].valor)] = "temp" + str(temp)
            f.write(str({"INSTRUCAO": "LOD", "VALOR1": "temp" + str(temp),
                    "VALOR2": str(no[0].filhos[0].valor)})+"\n")
        else:
            temps[str(no[0].filhos[0].valor)+"_"+id_rot] = "temp" + str(temp)
            f.write(str({"INSTRUCAO": "LOD", "VALOR1": "temp" + str(temp),
                    "VALOR2": str(no[0].filhos[0].valor)+"_"+id_rot})+"\n")
    if str(no[0].filhos[2].valor) in arrays:
        count = arrays[no[0].filhos[2].valor]
        for i in range(count):
            temp += 1
            temps[id+"_"+str(i)] = "temp" + str(temp)
            f.write(str({"INSTRUCAO": "LOD", "VALOR1": "temp" + str(temp),
                    "VALOR2": id+"_"+str(i)})+"\n")
    if str(no[0].filhos[2].valor) in records:
        record = records[no[0].filhos[2].valor]["campos"]
        for i in record:
            temp += 1
            temps[id+"_"+i] = "temp" + str(temp)
            f.write(str({"INSTRUCAO": "LOD", "VALOR1": "temp" + str(temp),
                    "VALOR2": id+"_"+i})+"\n")
    if "list_var" in str(no[1].tipo) and "empty" not in str(no[1].valor):
        get_list_var(no[1].filhos, f, id_rot)


def get_rot_label(no, f):
    global temp
    if "ID" in str(no.tipo):
        temp += 1
        labels[str(no.valor)] = "temp"+str(temp)
        f.write(str({"INSTRUCAO": "LOD", "VALOR1": "temp" + str(temp),
                "VALOR2": "label_"+str(no.valor).replace("\n", "")})+"\n")
        return no.valor


def get_param_rot(no, f, id):
    global temp
    if "ID" in str(no[0].filhos[0].tipo):
        temp += 1
        temps[str(no[0].filhos[0].valor)+"_"+id] = "temp" + str(temp)
        f.write(str({"INSTRUCAO": "LOD", "VALOR1": "temp" + str(temp),
                "VALOR2": str(no[0].filhos[0].valor)+"_"+id})+"\n")
    if "lista_campos" in str(no[0].filhos[2].tipo) and "empty" not in str(no[0].filhos[2].valor):
        get_param_rot(no[0].filhos[2].filhos, f, id)


def get_atrib_comando(no, f, id=""):
    global temp
    if "empty" in str(no.filhos[2].valor):
        pass
    elif "NUMERO:" in str(no.filhos[2].filhos[0].valor):
        temp += 1
        f.write(str({"INSTRUCAO": "LOD", "VALOR1": "temp" + str(temp), "VALOR2": str(
            no.filhos[2].filhos[0].valor).replace("NUMERO:", "").replace("\n", "")})+"\n")
        valor_temp = temps[no.filhos[0].valor+"_"+id]
        f.write(str({"INSTRUCAO": "MOV", "VALOR1": valor_temp,
                "VALOR2": "temp" + str(temp)})+"\n")
    elif "exp_mat" in str(no.filhos[2].filhos[0].tipo):
        analisar_exp_mat(no.filhos[2].filhos[0], f, id)
        if id == "":
            f.write(str({
                "INSTRUCAO": "MOV", "VALOR1": temps[no.filhos[0].valor], "VALOR2": "temp" + str(temp)
            })+"\n")
        else:
            f.write(str({
                "INSTRUCAO": "MOV", "VALOR1": temps[no.filhos[0].valor+"_"+id], "VALOR2": "temp" + str(temp)
            })+"\n")
    elif "valor_id" in str(no.filhos[2].filhos[0].tipo):
        r_temp = get_valor_id(no.filhos[2].filhos[0], f, id)
        if id == "":
            f.write(str({
                "INSTRUCAO": "MOV", "VALOR1": temps[no.filhos[0].valor], "VALOR2": r_temp
            })+"\n")
        else:
            f.write(str({
                "INSTRUCAO": "MOV", "VALOR1": temps[no.filhos[0].valor+"_"+id], "VALOR2": r_temp
            })+"\n")


def get_valor_id(no, f, id=""):
    global temp
    if "chamada_funcao" in str(no.filhos[1].tipo):
        if "parametro" in str(no.filhos[1].filhos[0].tipo):
            params = rotinas[no.filhos[0].valor]
            if len(params) == 1:
                param = params[0]
                if id == "":
                    f.write(str(
                        {"INSTRUCAO": "MOV", "VALOR1": temps[list(param.keys())[0]+"_"+no.filhos[0].valor], "VALOR2": temps[no.filhos[1].filhos[0].filhos[1].filhos[0].valor]})+"\n")
                else:
                    f.write(str(
                        {"INSTRUCAO": "MOV", "VALOR1": temps[list(param.keys())[0]+"_"+no.filhos[0].valor], "VALOR2": temps[no.filhos[1].filhos[0].filhos[1].filhos[0].valor+"_"+id]})+"\n")
            elif len(params) > 1:
                para = no.filhos[1].filhos[0]
                if id == "":
                    f.write(str(
                        {"INSTRUCAO": "MOV", "VALOR1": temps[para.filhos[0].valor+"_"+no.filhos[0].valor], "VALOR2": temps[no.filhos[1].filhos[0].filhos[1].filhos[0].valor]})+"\n")
                else:
                    f.write(str(
                        {"INSTRUCAO": "MOV", "VALOR1": temps[para.filhos[0].valor+"_"+no.filhos[0].valor], "VALOR2": temps[no.filhos[1].filhos[0].filhos[1].filhos[0].valor+"_"+id]})+"\n")
                while "empty" not in str(para.filhos[2].valor):
                    para = para.filhos[2].filhos[0]
                    if id == "":
                        f.write(str(
                            {"INSTRUCAO": "MOV", "VALOR1": temps[para.filhos[0].valor+"_"+no.filhos[0].valor], "VALOR2": temps[para.filhos[1].filhos[0].valor]})+"\n")
                    else:
                        f.write(str(
                            {"INSTRUCAO": "MOV", "VALOR1": temps[para.filhos[0].valor+"_"+no.filhos[0].valor], "VALOR2": temps[para.filhos[1].filhos[0].valor+"_"+id]})+"\n")
        elif len(rotinas[no.filhos[0].valor]) == 1:
            param = rotinas[no.filhos[0].valor][0]
            if id == "":
                f.write(str(
                    {"INSTRUCAO": "MOV", "VALOR1": temps[list(param.keys())[0]+"_"+no.filhos[0].valor], "VALOR2": temps[no.filhos[1].filhos[0].filhos[0].valor]})+"\n")
            else:
                f.write(str(
                    {"INSTRUCAO": "MOV", "VALOR1": temps[list(param.keys())[0]+"_"+no.filhos[0].valor], "VALOR2": temps[no.filhos[1].filhos[0].filhos[0].valor+"_"+id]})+"\n")
        elif len(rotinas[no.filhos[0].valor]) > 1:
            pass
        f.write(str(
            {"INSTRUCAO": "JMP", "VALOR1": labels[no.filhos[0].valor], "VALOR2": ""})+"\n")
        temp += 1
        temps["retorno_"+id] = "temp" + str(temp)
        f.write(str({"INSTRUCAO": "LOD", "VALOR1": "temp0", "VALOR2": "label_retorno_" +
                id})+"\n")
        f.write(str({"INSTRUCAO": "MOV", "VALOR1": "temp" +
                str(temp), "VALOR2": "temp1"})+"\n")
        return "temp" + str(temp+1)

    else:
        if id == "":
            return temps[no.filhos[0].valor]
        else:
            return temps[no.filhos[0].valor+"_"+id]


def get_lista_com(no, f, id=""):
    if "atrib_comando" in str(no.filhos[0].tipo):
        get_atrib_comando(no.filhos[0], f, id)
    else:
        if "while" in str(no.filhos[0].tipo):
            get_while(no.filhos[0], f, id)
        if "if" in str(no.filhos[0].tipo):
            get_if(no.filhos[0], f, id)
        if "return" in str(no.filhos[0].tipo):
            get_return(no.filhos[0], f, id)
        if "read" in str(no.filhos[0].tipo):
            get_read(no.filhos[0], f, id)
        if "write" in str(no.filhos[0].tipo):
            get_write(no.filhos[0], f, id)
    if "lista_com" in str(no.filhos[1].tipo) and "empty" not in str(no.filhos[1].valor):
        get_lista_com(no.filhos[1], f, id)


def get_write(no, f, id=""):
    f.write(
        str({
            "INSTRUCAO": "STR", "VALOR1": temps[no.filhos[0].filhos[0].valor+"_"+id], "VALOR2": ""
        })+"\n"
    )


def get_read(no, f, id=""):
    valor = str(no.filhos[0].valor).replace("ID: ", "").replace(
        "\n", "")+"_" + no.filhos[1].filhos[0].valor
    f.write(
        str({
            "INSTRUCAO": "LOD", "VALOR1": temps[valor], "VALOR2": ""
        })+"\n"
    )


def get_while(no, f, id=""):
    global temp
    temp += 1
    f.write(
        str({
            "INSTRUCAO": "LOD", "VALOR1": "temp" + str(temp), "VALOR2": "label_while_" + id
        })+"\n"
    )
    exp_log = no.filhos[0]
    bloco = no.filhos[1]
    comandos = get_exp_log(exp_log, f, id)
    analisar_bloco(bloco, f, id)
    for comando in comandos:
        f.write(str(comando)+"\n")


def get_exp_log(no, f, id=""):
    global temp
    f1 = no.filhos[0]
    f2 = no.filhos[1]
    f3 = no.filhos[2]
    if "valor_id" in str(f1.tipo):
        r_temp1 = get_valor_id(f1, f, id)
    elif "numero" in str(f1.tipo):
        temp += 1
        r_temp1 = "temp" + str(temp)
        f.write(str({
            "INSTRUCAO": "LOD", "VALOR1": r_temp1, "VALOR2": str(f1.valor).replace("NUMERO:", "").replace("\n", "")
        })+"\n")
    if "valor_id" in str(f3.tipo):
        r_temp2 = get_valor_id(f3, f, id)
    elif "numero" in str(f3.tipo):
        temp += 1
        r_temp2 = "temp" + str(temp)
        f.write(str({
            "INSTRUCAO": "LOD", "VALOR1": r_temp2, "VALOR2": str(f3.valor).replace("NUMERO:", "").replace("\n", "")
        })+"\n")
    if "<" == f2.valor:
        return [{
            "INSTRUCAO": "MOV", "VALOR1": "temp2", "VALOR2": r_temp1
        }, {
            "INSTRUCAO": "LES", "VALOR1": "temp2", "VALOR2": r_temp2
        }, {
            "INSTRUCAO": "JNZ", "VALOR1": "temp" + str(temp-1), "VALOR2": "temp2"
        }]
    elif ">" == f2.valor:
        return [{
            "INSTRUCAO": "MOV", "VALOR1": "temp2", "VALOR2": r_temp2
        }, {
            "INSTRUCAO": "LES", "VALOR1": "temp2", "VALOR2": r_temp1
        }, {
            "INSTRUCAO": "JNZ", "VALOR1": "temp" + str(temp-1), "VALOR2": "temp2"
        }]
    elif "=" == f2.valor:
        return [{
            "INSTRUCAO": "MOV", "VALOR1": "temp2", "VALOR2": r_temp1
        }, {
            "INSTRUCAO": "EQL", "VALOR1": "temp2", "VALOR2": r_temp2
        }, {
            "INSTRUCAO": "JNZ", "VALOR1": "temp" + str(temp-1), "VALOR2": "temp2"
        }]
    elif "<=" in f2.valor:
        return [{
            "INSTRUCAO": "MOV", "VALOR1": "temp2", "VALOR2": r_temp1
        }, {
            "INSTRUCAO": "LES", "VALOR1": "temp2", "VALOR2": r_temp2
        },
            {
            "INSTRUCAO": "JNZ", "VALOR1": "temp" + str(temp-1), "VALOR2": "temp2"
        }, {
            "INSTRUCAO": "MOV", "VALOR1": "temp2", "VALOR2": r_temp1
        }, {
            "INSTRUCAO": "EQL", "VALOR1": "temp2", "VALOR2": r_temp2
        }, {
            "INSTRUCAO": "JNZ", "VALOR1": "temp" + str(temp-1), "VALOR2": "temp2"
        }]
    elif ">=" in f2.valor:
        return [{
            "INSTRUCAO": "MOV", "VALOR1": "temp2", "VALOR2": r_temp2
        }, {
            "INSTRUCAO": "LES", "VALOR1": "temp2", "VALOR2": r_temp1
        }, {
            "INSTRUCAO": "JNZ", "VALOR1": "temp" + str(temp-1), "VALOR2": "temp2"
        }, {
            "INSTRUCAO": "MOV", "VALOR1": "temp2", "VALOR2": r_temp1
        }, {
            "INSTRUCAO": "EQL", "VALOR1": "temp2", "VALOR2": r_temp2
        }, {
            "INSTRUCAO": "JNZ", "VALOR1": "temp" + str(temp-1), "VALOR2": "temp2"
        }]
    elif "!":
        temp += 1
        return [{
            "INSTRUCAO": "MOV", "VALOR1": "temp2", "VALOR2": r_temp1
        }, {
            "INSTRUCAO": "EQL", "VALOR1": "temp2", "VALOR2": r_temp2
        }, {
            "INSTRUCAO": "LOD", "VALOR1": "temp" + str(temp), "VALOR2": "1"
        }, {
            "INSTRUCAO": "EQL", "VALOR1": "temp2", "VALOR2": "temp" + str(temp)
        }, {
            "INSTRUCAO": "JNZ", "VALOR1": "temp" + str(temp-2), "VALOR2": "temp2"
        }]


def get_return(no, f, id=""):

    if "valor_id" in str(no.filhos[0].tipo):
        f.write(
            str({"INSTRUCAO": "MOV", "VALOR1": "temp1",
                "VALOR2": temps[no.filhos[0].filhos[0].valor+"_"+id]})+"\n"
        )
        f.write(
            str({"INSTRUCAO": "JMP", "VALOR1": "temp0", "VALOR2": ""})+"\n"
        )
    elif "exp_mat" in str(no.filhos[0].tipo):
        r_temp = analisar_exp_mat(no.filhos[0], f, id)
        f.write(
            str({"INSTRUCAO": "MOV", "VALOR1": "temp1",
                "VALOR2": r_temp})+"\n"
        )
        f.write(
            str({"INSTRUCAO": "JMP", "VALOR1": "temp0", "VALOR2": ""})+"\n"
        )


def get_if(no, f, id=""):
    global temp
    temp += 1
    comando_else = str({
        "INSTRUCAO": "LOD", "VALOR1": "temp" + str(temp), "VALOR2": "label_else_" + id
    })+"\n"
    exp_log = no.filhos[0]
    comandos = get_exp_log(exp_log, f, id)
    for comando in comandos:
        f.write(str(comando)+"\n")
    bloco = no.filhos[1]
    analisar_bloco(bloco, f, id)
    f.write(comando_else)
    else_bloco = no.filhos[2]
    analisar_else(else_bloco, f, id)


def percorrer_arvore(arvore, file):
    for filho in arvore:
        if "declaracoes" in str(filho.tipo):
            for f in filho.filhos:
                if "def_const" in str(f.tipo):
                    analisar_def_const(f, file)
                elif "def_tipos" in str(f.tipo):
                    analisar_def_tipos(f, file)
                elif "def_var" in str(f.tipo):
                    analisar_def_var(f, file)
                elif "def_rot" in str(f.tipo):
                    analisar_def_rot(f, file)
        elif "bloco" in str(filho.tipo):
            analisar_bloco(filho, file)


def inicio_gerador(arvore):
    with open("codigo_intermediario.txt", "w") as f:
        percorrer_arvore(arvore.filhos, f)
