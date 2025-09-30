import sintatico
import semantico
import gerador_codigo_inter

if __name__ == '__main__':
    import sys
    codigo = sys.stdin.read()
    parser = sintatico.parser
    resultado = parser.parse(codigo)
    with open("arvore.txt", "w") as f:
        f.write(str(resultado))
    semantico.analisadorSemantico(resultado)
    gerador_codigo_inter.inicio_gerador(resultado)
