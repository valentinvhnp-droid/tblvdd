print("^ = E, ~ = Negação, v = OU, -> = Implicação, <-> = Bicondicional, V = Verdadeiro, F = Falso")
#Recebe
def pegar_variaveis(sentenca):
    variaveis = [] #listaa

    for letra in sentenca:
        if letra.isalpha() and letra != "v" and letra != "V" and letra != "F":
            if letra not in variaveis:
                variaveis.append(letra)

    variaveis.sort()
    return variaveis

#qnt linha
def gerar_combinacoes(quantidade):
    combinacoes = []

    for numero in range(2 ** quantidade):
        linha = []

        for posicao in range(quantidade):
            divisor = 2 ** (quantidade - posicao - 1)
            valor = (numero // divisor) % 2

            if valor == 0:
                linha.append(False)
            else:
                linha.append(True)

        combinacoes.append(linha)

    return combinacoes


def trocar_variaveis(sentenca, variaveis, valores):
    nova = ""

    for letra in sentenca:
        achou = False

        for i in range(len(variaveis)):
            if letra == variaveis[i]:
                if valores[i]:
                    nova += "1"
                else:
                    nova += "0"
                achou = True

        if not achou:
            nova += letra

    return nova

#verfc (()
def tem_parenteses_por_fora(expressao):
    if len(expressao) < 2:
        return False

    if expressao[0] != "(" or expressao[-1] != ")":
        return False

    contador = 0

    for i in range(len(expressao)):
        if expressao[i] == "(":
            contador += 1
        elif expressao[i] == ")":
            contador -= 1

        if contador == 0 and i != len(expressao) - 1:
            return False

    return True

#->^~<-> e tal
def procurar_operador(expressao, operador):
    contador = 0
    i = 0

    while i <= len(expressao) - len(operador):
        if expressao[i] == "(":
            contador += 1
        elif expressao[i] == ")":
            contador -= 1

        if contador == 0 and expressao[i:i + len(operador)] == operador:
            return i

        i += 1

    return -1

#core
def calcular(expressao):
    expressao = expressao.replace(" ", "")#espaço

    while tem_parenteses_por_fora(expressao):
        expressao = expressao[1:-1]

    posicao = procurar_operador(expressao, "<->")
    if posicao != -1:
        esquerda = expressao[:posicao]
        direita = expressao[posicao + 3:]
        return calcular(esquerda) == calcular(direita)

    posicao = procurar_operador(expressao, "->")
    if posicao != -1:
        esquerda = expressao[:posicao]
        direita = expressao[posicao + 2:]
        return (not calcular(esquerda)) or calcular(direita)

    posicao = procurar_operador(expressao, "v")
    if posicao != -1:
        esquerda = expressao[:posicao]
        direita = expressao[posicao + 1:]
        return calcular(esquerda) or calcular(direita)

    posicao = procurar_operador(expressao, "^")
    if posicao != -1:
        esquerda = expressao[:posicao]
        direita = expressao[posicao + 1:]
        return calcular(esquerda) and calcular(direita)

    if expressao[0] == "~":
        return not calcular(expressao[1:])
#casos base
    if expressao == "1":
        return True

    if expressao == "V":
        return True

    if expressao == "F":
        return False

    return False

#VtrueFalse
def mostrar(valor):
    if valor:
        return "V"
    return "F"


def imprimir_tabela(sentenca):
    variaveis = pegar_variaveis(sentenca)
    combinacoes = gerar_combinacoes(len(variaveis))

    for variavel in variaveis:
        print(variavel, end=" | ")

    print(sentenca)

    for valores in combinacoes:
        for valor in valores:
            print(mostrar(valor), end=" | ")

        expressao = trocar_variaveis(sentenca, variaveis, valores)
        resultado = calcular(expressao)
        print(mostrar(resultado))


sentenca = input("Digite a sentenca: ")
imprimir_tabela(sentenca)
