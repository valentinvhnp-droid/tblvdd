print("~ = Negação, ^ = E, v = OU, -> = Implicação, <-> = Bicondicional, V = Verdadeiro, F = Falso")

# ================================================================
# PARTE 1 - TABELA-VERDADE (baseado no código original)
# ================================================================

def pegar_variaveis(sentenca):
    variaveis = []  # lista

    for letra in sentenca:
        if letra.isalpha() and letra != "v" and letra != "V" and letra != "F":
            if letra not in variaveis:
                variaveis.append(letra)

    variaveis.sort()
    return variaveis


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


def calcular(expressao):
    expressao = expressao.replace(" ", "")  # espaço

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

    # casos base
    if expressao == "1":
        return True

    if expressao == "V":
        return True

    if expressao == "F":
        return False

    return False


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


# ================================================================
# PARTE 2 - SIMPLIFICAÇÃO POR MANIPULAÇÃO SINTÁTICA
# ================================================================
#
# A ideia: transformar a sentença (que é um texto) em uma ARVORE.
# Cada "nó" da árvore é uma lista com 3 posições: [operador, esquerda, direita]
#
# - Se for uma variável (ou V/F), o nó é [None, "p", None]  (folha da árvore)
# - Se for uma negação, o nó é ["~", subarvore, None]
# - Se for ^, v, ->, <->, o nó é [operador, subarvore_esquerda, subarvore_direita]
#
# Depois, percorremos a árvore aplicando as regras de equivalência lógica
# (De Morgan, dupla negação, idempotência, absorção, etc.) até não dar mais
# para simplificar. No final, transformamos a árvore de volta em texto.

def montar_arvore(expressao):
    expressao = expressao.replace(" ", "")

    while tem_parenteses_por_fora(expressao):
        expressao = expressao[1:-1]

    posicao = procurar_operador(expressao, "<->")
    if posicao != -1:
        esquerda = expressao[:posicao]
        direita = expressao[posicao + 3:]
        return ["<->", montar_arvore(esquerda), montar_arvore(direita)]

    posicao = procurar_operador(expressao, "->")
    if posicao != -1:
        esquerda = expressao[:posicao]
        direita = expressao[posicao + 2:]
        return ["->", montar_arvore(esquerda), montar_arvore(direita)]

    posicao = procurar_operador(expressao, "v")
    if posicao != -1:
        esquerda = expressao[:posicao]
        direita = expressao[posicao + 1:]
        return ["v", montar_arvore(esquerda), montar_arvore(direita)]

    posicao = procurar_operador(expressao, "^")
    if posicao != -1:
        esquerda = expressao[:posicao]
        direita = expressao[posicao + 1:]
        return ["^", montar_arvore(esquerda), montar_arvore(direita)]

    if expressao[0] == "~":
        return ["~", montar_arvore(expressao[1:]), None]

    # folha: variável, V ou F
    return [None, expressao, None]


def arvore_para_string(arvore):
    operador = arvore[0]

    if operador is None:
        return arvore[1]

    if operador == "~":
        sub = arvore_para_string(arvore[1])
        return "~" + sub

    esquerda = arvore_para_string(arvore[1])
    direita = arvore_para_string(arvore[2])
    return "(" + esquerda + operador + direita + ")"


def copiar_arvore(arvore):
    if arvore is None:
        return None
    return [arvore[0], copiar_arvore(arvore[1]), copiar_arvore(arvore[2])]


def arvores_iguais(a, b):
    if a[0] != b[0]:
        return False
    if a[0] is None:
        return a[1] == b[1]
    if a[0] == "~":
        return arvores_iguais(a[1], b[1])
    return arvores_iguais(a[1], b[1]) and arvores_iguais(a[2], b[2])


def eh_negacao_de(a, b):
    # verifica se a == ~b OU se b == ~a
    if a[0] == "~" and arvores_iguais(a[1], b):
        return True
    if b[0] == "~" and arvores_iguais(b[1], a):
        return True
    return False


def folha(valor):
    return [None, valor, None]


# ---------------------------------------------------------------
# cada função abaixo representa UMA regra de equivalência lógica.
# ela recebe um nó da árvore (já com os filhos simplificados) e
# devolve uma NOVA árvore se a regra puder ser aplicada, ou None
# se a regra não se aplicar a esse nó.
# ---------------------------------------------------------------

def regra_dupla_negacao(arvore):
    # ~~A = A
    if arvore[0] == "~" and arvore[1][0] == "~":
        return arvore[1][1]
    return None


def regra_negacao_constante(arvore):
    # ~V = F   e   ~F = V
    if arvore[0] == "~" and arvore[1][0] is None:
        if arvore[1][1] == "V":
            return folha("F")
        if arvore[1][1] == "F":
            return folha("V")
    return None


def regra_implicacao(arvore):
    # (A -> B) = (~A v B)
    if arvore[0] == "->":
        return ["v", ["~", arvore[1], None], arvore[2]]
    return None


def regra_bicondicional(arvore):
    # (A <-> B) = (A^B) v (~A^~B)
    if arvore[0] == "<->":
        parte1 = ["^", arvore[1], arvore[2]]
        parte2 = ["^", ["~", arvore[1], None], ["~", arvore[2], None]]
        return ["v", parte1, parte2]
    return None


def regra_morgan_e(arvore):
    # ~(A^B) = ~A v ~B
    if arvore[0] == "~" and arvore[1][0] == "^":
        a = arvore[1][1]
        b = arvore[1][2]
        return ["v", ["~", a, None], ["~", b, None]]
    return None


def regra_morgan_ou(arvore):
    # ~(AvB) = ~A ^ ~B
    if arvore[0] == "~" and arvore[1][0] == "v":
        a = arvore[1][1]
        b = arvore[1][2]
        return ["^", ["~", a, None], ["~", b, None]]
    return None


def regra_idempotencia(arvore):
    # AvA = A      A^A = A
    if arvore[0] in ("v", "^") and arvores_iguais(arvore[1], arvore[2]):
        return arvore[1]
    return None


def regra_identidade(arvore):
    # AvF = A      A^V = A
    if arvore[0] == "v":
        if arvore[2][0] is None and arvore[2][1] == "F":
            return arvore[1]
        if arvore[1][0] is None and arvore[1][1] == "F":
            return arvore[2]
    if arvore[0] == "^":
        if arvore[2][0] is None and arvore[2][1] == "V":
            return arvore[1]
        if arvore[1][0] is None and arvore[1][1] == "V":
            return arvore[2]
    return None


def regra_dominacao(arvore):
    # AvV = V      A^F = F
    if arvore[0] == "v":
        if (arvore[2][0] is None and arvore[2][1] == "V") or (arvore[1][0] is None and arvore[1][1] == "V"):
            return folha("V")
    if arvore[0] == "^":
        if (arvore[2][0] is None and arvore[2][1] == "F") or (arvore[1][0] is None and arvore[1][1] == "F"):
            return folha("F")
    return None


def regra_complementacao(arvore):
    # Av~A = V      A^~A = F
    if arvore[0] == "v" and eh_negacao_de(arvore[1], arvore[2]):
        return folha("V")
    if arvore[0] == "^" and eh_negacao_de(arvore[1], arvore[2]):
        return folha("F")
    return None


def regra_absorcao(arvore):
    # Av(A^B) = A      A^(AvB) = A
    if arvore[0] == "v" and arvore[2][0] == "^":
        if arvores_iguais(arvore[1], arvore[2][1]) or arvores_iguais(arvore[1], arvore[2][2]):
            return arvore[1]
    if arvore[0] == "v" and arvore[1][0] == "^":
        if arvores_iguais(arvore[2], arvore[1][1]) or arvores_iguais(arvore[2], arvore[1][2]):
            return arvore[2]
    if arvore[0] == "^" and arvore[2][0] == "v":
        if arvores_iguais(arvore[1], arvore[2][1]) or arvores_iguais(arvore[1], arvore[2][2]):
            return arvore[1]
    if arvore[0] == "^" and arvore[1][0] == "v":
        if arvores_iguais(arvore[2], arvore[1][1]) or arvores_iguais(arvore[2], arvore[1][2]):
            return arvore[2]
    return None


def regra_absorcao_negada(arvore):
    # Av(~A^B) = AvB        A^(~AvB) = A^B
    if arvore[0] == "v" and arvore[2][0] == "^":
        b_esq, b_dir = arvore[2][1], arvore[2][2]
        if eh_negacao_de(arvore[1], b_esq):
            return ["v", arvore[1], b_dir]
        if eh_negacao_de(arvore[1], b_dir):
            return ["v", arvore[1], b_esq]
    if arvore[0] == "v" and arvore[1][0] == "^":
        a_esq, a_dir = arvore[1][1], arvore[1][2]
        if eh_negacao_de(arvore[2], a_esq):
            return ["v", arvore[2], a_dir]
        if eh_negacao_de(arvore[2], a_dir):
            return ["v", arvore[2], a_esq]
    if arvore[0] == "^" and arvore[2][0] == "v":
        b_esq, b_dir = arvore[2][1], arvore[2][2]
        if eh_negacao_de(arvore[1], b_esq):
            return ["^", arvore[1], b_dir]
        if eh_negacao_de(arvore[1], b_dir):
            return ["^", arvore[1], b_esq]
    if arvore[0] == "^" and arvore[1][0] == "v":
        a_esq, a_dir = arvore[1][1], arvore[1][2]
        if eh_negacao_de(arvore[2], a_esq):
            return ["^", arvore[2], a_dir]
        if eh_negacao_de(arvore[2], a_dir):
            return ["^", arvore[2], a_esq]
    return None


def regra_fatoracao(arvore):
    # (A^B) v (A^~B) = A        (A^B) v (~A^B) = B
    if arvore[0] == "v" and arvore[1][0] == "^" and arvore[2][0] == "^":
        a1, b1 = arvore[1][1], arvore[1][2]
        a2, b2 = arvore[2][1], arvore[2][2]

        if arvores_iguais(a1, a2) and eh_negacao_de(b1, b2):
            return a1
        if eh_negacao_de(a1, a2) and arvores_iguais(b1, b2):
            return b1
        if arvores_iguais(a1, b2) and eh_negacao_de(b1, a2):
            return a1
        if eh_negacao_de(b1, b2) and arvores_iguais(a1, a2):
            return a1

    # versão dual: (AvB) ^ (Av~B) = A     (AvB) ^ (~AvB) = B
    if arvore[0] == "^" and arvore[1][0] == "v" and arvore[2][0] == "v":
        a1, b1 = arvore[1][1], arvore[1][2]
        a2, b2 = arvore[2][1], arvore[2][2]

        if arvores_iguais(a1, a2) and eh_negacao_de(b1, b2):
            return a1
        if eh_negacao_de(a1, a2) and arvores_iguais(b1, b2):
            return b1

    return None


# lista de todas as regras, com o nome (em português) que aparece no passo a passo
REGRAS = [
    (regra_dupla_negacao, "Dupla Negação (~~A = A)"),
    (regra_negacao_constante, "Negação de V/F"),
    (regra_implicacao, "Equivalência da Implicação (A->B = ~A v B)"),
    (regra_bicondicional, "Equivalência do Bicondicional"),
    (regra_morgan_e, "Lei de De Morgan (negação da conjunção)"),
    (regra_morgan_ou, "Lei de De Morgan (negação da disjunção)"),
    (regra_idempotencia, "Idempotência (AvA=A ou A^A=A)"),
    (regra_identidade, "Identidade / elemento neutro"),
    (regra_dominacao, "Dominação / elemento absorvente"),
    (regra_complementacao, "Complementação (Av~A=V ou A^~A=F)"),
    (regra_absorcao, "Absorção"),
    (regra_absorcao_negada, "Absorção com negação"),
    (regra_fatoracao, "Fatoração / Distributiva"),
]


# lista global onde guardamos cada passo da simplificação, para mostrar depois
passos_da_simplificacao = []


def simplificar_arvore(arvore):
    # caso base: folha (variável, V ou F) -- nada para simplificar
    if arvore[0] is None:
        return arvore

    # Antes de simplificar os filhos, tentamos aplicar as regras que comparam
    # os dois lados (complementação, idempotência, absorção, fatoração) na
    # forma ORIGINAL. Isso é importante porque, por exemplo, em ~(p^q)v(p^q),
    # se simplificarmos o lado esquerdo primeiro (De Morgan), ele deixa de ser
    # "sintaticamente" a negação do lado direito, e perderíamos a chance de
    # simplificar para V.
    resultado_estrutural = tentar_regras_estruturais(arvore)
    if resultado_estrutural is not None:
        antes = arvore_para_string(arvore)
        nome_da_regra, nova_arvore = resultado_estrutural
        nova_arvore = simplificar_arvore(nova_arvore)
        depois = arvore_para_string(nova_arvore)
        passos_da_simplificacao.append((nome_da_regra, antes, depois))
        return nova_arvore

    # simplifica os filhos da árvore (de baixo para cima)
    nova_esquerda = simplificar_arvore(arvore[1])

    if arvore[0] == "~":
        arvore = ["~", nova_esquerda, None]
    else:
        nova_direita = simplificar_arvore(arvore[2])
        arvore = [arvore[0], nova_esquerda, nova_direita]

    # agora tenta aplicar todas as regras no próprio nó (já com os filhos
    # simplificados), repetindo enquanto alguma regra ainda funcionar
    mudou = True
    while mudou:
        mudou = False

        for regra, nome_da_regra in REGRAS:
            resultado = regra(arvore)

            if resultado is not None:
                antes = arvore_para_string(arvore)

                arvore = resultado

                # depois de aplicar a regra, o nó pode ter ganhado filhos novos
                # (ex: De Morgan cria dois "~" novos), então simplificamos de novo
                if arvore[0] is not None:
                    arvore[1] = simplificar_arvore(arvore[1])
                    if arvore[0] != "~":
                        arvore[2] = simplificar_arvore(arvore[2])

                depois = arvore_para_string(arvore)
                passos_da_simplificacao.append((nome_da_regra, antes, depois))

                mudou = True
                break

    return arvore


# regras "estruturais" que comparam os dois lados de v/^ e por isso devem
# ser testadas ANTES de simplificarmos os filhos (ver explicação acima)
REGRAS_ESTRUTURAIS = [
    (regra_complementacao, "Complementação (Av~A=V ou A^~A=F)"),
    (regra_idempotencia, "Idempotência (AvA=A ou A^A=A)"),
    (regra_absorcao, "Absorção"),
    (regra_absorcao_negada, "Absorção com negação"),
    (regra_fatoracao, "Fatoração / Distributiva"),
]


def tentar_regras_estruturais(arvore):
    for regra, nome_da_regra in REGRAS_ESTRUTURAIS:
        resultado = regra(arvore)
        if resultado is not None:
            return (nome_da_regra, resultado)
    return None


def simplificar_sentenca(sentenca):
    sentenca = sentenca.replace(" ", "")

    passos_da_simplificacao.clear()

    arvore = montar_arvore(sentenca)
    arvore_simplificada = simplificar_arvore(arvore)

    resultado = arvore_para_string(arvore_simplificada)

    return resultado


def imprimir_passo_a_passo():
    if len(passos_da_simplificacao) == 0:
        print("(a sentença já estava simplificada, nenhuma regra foi aplicada)")
        return

    contador = 1
    for nome_da_regra, antes, depois in passos_da_simplificacao:
        print(f"Passo {contador}: {nome_da_regra}")
        print(f"   {antes}   =   {depois}")
        contador += 1


# ================================================================
# PROGRAMA PRINCIPAL
# ================================================================

sentenca = input("Digite a sentença: ")

print("\n----- TABELA-VERDADE -----")
imprimir_tabela(sentenca)

print("\n----- SIMPLIFICAÇÃO (MANIPULAÇÃO SINTÁTICA) -----")
sentenca_simplificada = simplificar_sentenca(sentenca)

imprimir_passo_a_passo()

print("\nSentença original:      ", sentenca)
print("Sentença simplificada:  ", sentenca_simplificada)

print("\n----- TABELA-VERDADE DA SENTENÇA SIMPLIFICADA (para confirmar que é equivalente) -----")
imprimir_tabela(sentenca_simplificada)