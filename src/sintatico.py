import argparse
import sys

try:
    from lexico import AnalisadorLexico, ErroLexico
except ImportError:
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from lexico import AnalisadorLexico, ErroLexico


class ErroSintatico(Exception):
    def __init__(self, mensagem, linha, coluna):
        super().__init__(mensagem)
        self.mensagem = mensagem
        self.linha = linha
        self.coluna = coluna

    def __str__(self):
        return f"Erro sintático na linha {self.linha}, coluna {self.coluna}: {self.mensagem}"


class AnalisadorSintatico:
    def __init__(self, tokens, mostrar_rastro=False):
        self.tokens = tokens
        self.posicao = 0
        self.rastro = []
        self.mostrar_rastro = mostrar_rastro

    def analisar(self):
        self.registrar_producao("<programa> -> PROGRAM ID SEMI <bloco> DOT")
        self.analisar_programa()
        self.esperar("EOF", "fim do arquivo")
        return True

    def token_atual(self):
        return self.tokens[self.posicao]

    def avancar(self):
        token = self.token_atual()
        if token.tipo != "EOF":
            self.posicao += 1
        return token

    def verificar(self, tipo):
        return self.token_atual().tipo == tipo

    def verificar_algum(self, tipos):
        return self.token_atual().tipo in tipos

    def esperar(self, tipo, descricao):
        token = self.token_atual()
        if token.tipo != tipo:
            raise ErroSintatico(
                f"esperado {descricao}, encontrado '{token.lexema or token.tipo}'",
                token.linha,
                token.coluna,
            )
        return self.avancar()

    def erro(self, descricao):
        token = self.token_atual()
        raise ErroSintatico(
            f"esperado {descricao}, encontrado '{token.lexema or token.tipo}'",
            token.linha,
            token.coluna,
        )

    def registrar_producao(self, texto):
        self.rastro.append(texto)
        if self.mostrar_rastro:
            print(f"  Aplicada: {texto}")

    def exibir_rastro(self):
        print("Rastro de derivação:")
        for texto in self.rastro:
            print(f"  {texto}")

    def analisar_programa(self):
        self.esperar("PROGRAM", "palavra reservada 'program'")
        self.esperar("ID", "identificador")
        self.esperar("SEMI", "';'")
        self.analisar_bloco()
        self.esperar("DOT", "'.'")

    def analisar_bloco(self):
        self.registrar_producao("<bloco> -> <declaracoes-var-opt> <declaracoes-sub-opt> <comandos>")

        if self.verificar("VAR"):
            self.analisar_declaracoes_variaveis()
        else:
            self.registrar_producao("<declaracoes-var-opt> -> epsilon")

        while self.verificar_algum(("PROCEDURE", "FUNCTION")):
            self.analisar_declaracao_subrotina()

        if not self.verificar_algum(("PROCEDURE", "FUNCTION", "BEGIN")):
            self.registrar_producao("<declaracoes-sub-opt> -> epsilon")

        self.analisar_comandos()

    def analisar_declaracoes_variaveis(self):
        self.registrar_producao("<declaracoes-var> -> VAR <declaracao-var> SEMI <mais-declaracoes-var>")
        self.esperar("VAR", "palavra reservada 'var'")

        while True:
            self.analisar_declaracao_variavel()
            self.esperar("SEMI", "';'")
            if not self.verificar("ID"):
                break

    def analisar_declaracao_variavel(self):
        self.registrar_producao("<declaracao-var> -> <lista-id> COLON <tipo>")
        self.analisar_lista_identificadores()
        self.esperar("COLON", "':'")
        self.analisar_tipo()

    def analisar_lista_identificadores(self):
        self.registrar_producao("<lista-id> -> ID <lista-id-linha>")
        self.esperar("ID", "identificador")

        while self.verificar("COMMA"):
            self.registrar_producao("<lista-id-linha> -> COMMA ID <lista-id-linha>")
            self.avancar()
            self.esperar("ID", "identificador")

        self.registrar_producao("<lista-id-linha> -> epsilon")

    def analisar_tipo(self):
        if self.verificar("INT"):
            self.registrar_producao("<tipo> -> INT")
            self.avancar()
            return

        if self.verificar("BOOL"):
            self.registrar_producao("<tipo> -> BOOL")
            self.avancar()
            return

        self.erro("tipo 'int' ou 'bool'")

    def analisar_declaracao_subrotina(self):
        if self.verificar("PROCEDURE"):
            self.registrar_producao("<declaracao-sub> -> PROCEDURE ...")
            self.avancar()
            self.esperar("ID", "identificador")
            self.esperar("LPAREN", "'('")
            self.analisar_parametros_opcionais()
            self.esperar("RPAREN", "')'")
            self.analisar_bloco()
            self.esperar("SEMI", "';'")
            return

        if self.verificar("FUNCTION"):
            self.registrar_producao("<declaracao-sub> -> FUNCTION ...")
            self.avancar()
            self.esperar("ID", "identificador")
            self.esperar("LPAREN", "'('")
            self.analisar_parametros_opcionais()
            self.esperar("RPAREN", "')'")
            self.esperar("COLON", "':'")
            self.analisar_tipo()
            self.analisar_bloco()
            self.esperar("SEMI", "';'")
            return

        self.erro("palavra reservada 'procedure' ou 'function'")

    def analisar_parametros_opcionais(self):
        if self.verificar("RPAREN"):
            self.registrar_producao("<parametros-opt> -> epsilon")
            return

        self.registrar_producao("<parametros-opt> -> <parametros>")
        self.analisar_parametros()

    def analisar_parametros(self):
        self.analisar_parametro()

        while self.verificar("COMMA"):
            self.registrar_producao("<parametros-linha> -> COMMA ID COLON <tipo> <parametros-linha>")
            self.avancar()
            self.analisar_parametro()

        self.registrar_producao("<parametros-linha> -> epsilon")

    def analisar_parametro(self):
        self.registrar_producao("<parametros> -> ID COLON <tipo>")
        self.esperar("ID", "identificador")
        self.esperar("COLON", "':'")
        self.analisar_tipo()

    def analisar_comandos(self):
        self.registrar_producao("<comandos> -> BEGIN <lista-comandos> END")
        self.esperar("BEGIN", "palavra reservada 'begin'")
        self.analisar_comando()

        while self.verificar("SEMI"):
            self.avancar()
            if self.verificar("END"):
                self.avancar()
                return
            self.analisar_comando()

        self.esperar("END", "palavra reservada 'end'")

    def analisar_comando(self):
        if self.verificar("ID"):
            self.registrar_producao("<comando> -> ID <comando-id>")
            nome = self.avancar().lexema
            self.analisar_comando_identificador(nome)
            return

        if self.verificar("IF"):
            self.registrar_producao("<comando> -> IF <expressao> THEN <comando> <else-opt>")
            self.avancar()
            self.analisar_expressao()
            self.esperar("THEN", "palavra reservada 'then'")
            self.analisar_comando()

            if self.verificar("ELSE"):
                self.avancar()
                self.registrar_producao("<else-opt> -> ELSE <comando>")
                self.analisar_comando()
            else:
                self.registrar_producao("<else-opt> -> epsilon")
            return

        if self.verificar("WHILE"):
            self.registrar_producao("<comando> -> WHILE <expressao> DO <comando>")
            self.avancar()
            self.analisar_expressao()
            self.esperar("DO", "palavra reservada 'do'")
            self.analisar_comando()
            return

        if self.verificar("BEGIN"):
            self.registrar_producao("<comando> -> <comandos>")
            self.analisar_comandos()
            return

        if self.verificar("PRINT"):
            self.registrar_producao("<comando> -> PRINT LPAREN <item-impressao> RPAREN")
            self.avancar()
            self.esperar("LPAREN", "'('")
            self.analisar_item_impressao()
            self.esperar("RPAREN", "')'")
            return

        if self.verificar("RETURN"):
            self.registrar_producao("<comando> -> RETURN <expressao>")
            self.avancar()
            self.analisar_expressao()
            return

        if self.verificar("BREAK"):
            self.registrar_producao("<comando> -> BREAK")
            self.avancar()
            return

        if self.verificar("CONTINUE"):
            self.registrar_producao("<comando> -> CONTINUE")
            self.avancar()
            return

        token = self.token_atual()
        raise ErroSintatico(
            f"comando inválido iniciado por '{token.lexema or token.tipo}'",
            token.linha,
            token.coluna,
        )

    def analisar_comando_identificador(self, nome):
        if self.verificar("ASSIGN"):
            self.registrar_producao("<comando-id> -> ASSIGN <expressao>")
            self.avancar()
            self.analisar_expressao()
            return

        if self.verificar("LPAREN"):
            self.registrar_producao("<comando-id> -> LPAREN <argumentos-opt> RPAREN")
            self.avancar()
            self.analisar_argumentos_opcionais()
            self.esperar("RPAREN", "')'")
            return

        token = self.token_atual()
        raise ErroSintatico(
            f"esperado ':=' ou '(' após o identificador '{nome}', encontrado '{token.lexema or token.tipo}'",
            token.linha,
            token.coluna,
        )

    def analisar_argumentos_opcionais(self):
        if self.verificar("RPAREN"):
            self.registrar_producao("<argumentos-opt> -> epsilon")
            return

        self.registrar_producao("<argumentos-opt> -> <argumentos>")
        self.analisar_argumentos()

    def analisar_argumentos(self):
        self.analisar_expressao()

        while self.verificar("COMMA"):
            self.registrar_producao("<argumentos-linha> -> COMMA <expressao> <argumentos-linha>")
            self.avancar()
            self.analisar_expressao()

        self.registrar_producao("<argumentos-linha> -> epsilon")

    def analisar_item_impressao(self):
        token = self.token_atual()
        tipos_validos = ("ID", "NUM", "STRING", "TRUE", "FALSE")

        if token.tipo in tipos_validos:
            self.registrar_producao("<item-impressao> -> " + token.tipo)
            self.avancar()
            return

        self.erro("identificador, número, texto ou literal booleano")

    def analisar_expressao(self):
        self.registrar_producao("<expressao> -> <expressao-arit> <relacional-opt>")
        self.analisar_expressao_aritmetica()

        if self.verificar_algum(("EQ", "NE", "GT", "GE", "LT", "LE")):
            self.registrar_producao("<relacional-opt> -> <operador-relacional> <expressao-arit>")
            self.analisar_operador_relacional()
            self.analisar_expressao_aritmetica()
        else:
            self.registrar_producao("<relacional-opt> -> epsilon")

    def analisar_operador_relacional(self):
        tipos = ("EQ", "NE", "GT", "GE", "LT", "LE")
        if self.verificar_algum(tipos):
            token = self.avancar()
            self.registrar_producao("<operador-relacional> -> " + token.tipo)
            return
        self.erro("operador relacional")

    def analisar_expressao_aritmetica(self):
        self.registrar_producao("<expressao-arit> -> <termo> <expressao-arit-linha>")
        self.analisar_termo()

        while self.verificar_algum(("PLUS", "MINUS")):
            self.registrar_producao("<expressao-arit-linha> -> <op-add> <termo> <expressao-arit-linha>")
            self.analisar_operador_adicao()
            self.analisar_termo()

        self.registrar_producao("<expressao-arit-linha> -> epsilon")

    def analisar_operador_adicao(self):
        if self.verificar("PLUS"):
            self.registrar_producao("<op-add> -> PLUS")
            self.avancar()
            return

        if self.verificar("MINUS"):
            self.registrar_producao("<op-add> -> MINUS")
            self.avancar()
            return

        self.erro("operador '+' ou '-'")

    def analisar_termo(self):
        self.registrar_producao("<termo> -> <fator> <termo-linha>")
        self.analisar_fator()

        while self.verificar_algum(("TIMES", "DIV")):
            self.registrar_producao("<termo-linha> -> <op-mult> <fator> <termo-linha>")
            self.analisar_operador_multiplicacao()
            self.analisar_fator()

        self.registrar_producao("<termo-linha> -> epsilon")

    def analisar_operador_multiplicacao(self):
        if self.verificar("TIMES"):
            self.registrar_producao("<op-mult> -> TIMES")
            self.avancar()
            return

        if self.verificar("DIV"):
            self.registrar_producao("<op-mult> -> DIV")
            self.avancar()
            return

        self.erro("operador '*' ou '/'")

    def analisar_fator(self):
        token = self.token_atual()

        if token.tipo == "PLUS":
            self.registrar_producao("<fator> -> PLUS <fator>")
            self.avancar()
            self.analisar_fator()
            return

        if token.tipo == "MINUS":
            self.registrar_producao("<fator> -> MINUS <fator>")
            self.avancar()
            self.analisar_fator()
            return

        if token.tipo == "ID":
            self.registrar_producao("<fator> -> ID <fator-id>")
            self.avancar()

            if self.verificar("LPAREN"):
                self.avancar()
                self.analisar_argumentos_opcionais()
                self.esperar("RPAREN", "')'")
            else:
                self.registrar_producao("<fator-id> -> epsilon")
            return

        if token.tipo == "NUM":
            self.registrar_producao("<fator> -> NUM")
            self.avancar()
            return

        if token.tipo == "TRUE":
            self.registrar_producao("<fator> -> TRUE")
            self.avancar()
            return

        if token.tipo == "FALSE":
            self.registrar_producao("<fator> -> FALSE")
            self.avancar()
            return

        if token.tipo == "LPAREN":
            self.registrar_producao("<fator> -> LPAREN <expressao> RPAREN")
            self.avancar()
            self.analisar_expressao()
            self.esperar("RPAREN", "')'")
            return

        raise ErroSintatico(
            f"esperado fator em expressão, encontrado '{token.lexema or token.tipo}'",
            token.linha,
            token.coluna,
        )


def quebrar_texto(texto, largura):
    texto = str(texto)
    if texto == "":
        return [""]

    partes = []
    inicio = 0
    while inicio < len(texto):
        partes.append(texto[inicio:inicio + largura])
        inicio += largura
    return partes


def exibir_tabela_ascii(cabecalhos, linhas, larguras=None):
    colunas = len(cabecalhos)

    if larguras is None:
        larguras = []
        for indice in range(colunas):
            maior_texto = len(cabecalhos[indice])
            for linha in linhas:
                texto = str(linha[indice])
                tamanho = len(texto)
                if tamanho > maior_texto:
                    maior_texto = tamanho
            larguras.append(maior_texto)

    borda = "+"
    for largura in larguras:
        borda += "-" * (largura + 2) + "+"

    print(borda)
    linha_cabecalho = "|"
    indice = 0
    while indice < colunas:
        texto = cabecalhos[indice]
        linha_cabecalho += " " + texto.ljust(larguras[indice]) + " |"
        indice += 1
    print(linha_cabecalho)
    print(borda)

    for linha in linhas:
        linhas_celulas = []
        altura = 1

        for indice in range(colunas):
            linhas_atuais = quebrar_texto(linha[indice], larguras[indice])
            linhas_celulas.append(linhas_atuais)
            if len(linhas_atuais) > altura:
                altura = len(linhas_atuais)

        for nivel in range(altura):
            linha_formatada = "|"
            for indice in range(colunas):
                texto = ""
                if nivel < len(linhas_celulas[indice]):
                    texto = linhas_celulas[indice][nivel]
                linha_formatada += " " + texto.ljust(larguras[indice]) + " |"
            print(linha_formatada)

    print(borda)


def formatar_token(token):
    atributo = token.atributo
    return f"<{token.tipo}, {atributo}>"


def quebrar_linhas_por_virgulas(linhas, largura):
    texto = ", ".join(str(linha) for linha in linhas)
    partes = []
    inicio = 0

    while inicio < len(texto):
        fim = inicio + largura
        if fim >= len(texto):
            partes.append(texto[inicio:].strip())
            break

        ultima_virgula = texto.rfind(",", inicio, fim)
        if ultima_virgula > inicio:
            fim = ultima_virgula

        partes.append(texto[inicio:fim].strip().rstrip(",").strip())
        inicio = fim
        while inicio < len(texto) and texto[inicio] in (" ", ","):
            inicio += 1

    return partes


def exibir_lista_tokens(tokens):
    print("1. LISTA DE TOKENS")
    print()

    cabecalhos = ["#", "Token", "Linha"]
    linhas = []
    numero = 1
    for token in tokens:
        if token.tipo == "EOF":
            continue
        linha = [numero, formatar_token(token), token.linha]
        linhas.append(linha)
        numero += 1

    exibir_tabela_ascii(cabecalhos, linhas, [4, 24, 5])


def exibir_tabela_simbolos(tabela_simbolos):
    print("2. TABELA DE SIMBOLOS")
    print()

    cabecalhos = ["Indice", "Simbolo", "Linha"]
    linhas = []

    for entrada in tabela_simbolos.entradas.values():
        linhas_da_celula = quebrar_linhas_por_virgulas(entrada.linhas, 34)
        for indice in range(len(linhas_da_celula)):
            if indice == 0:
                linhas.append([entrada.indice, entrada.nome, linhas_da_celula[indice]])
            else:
                linhas.append(["", "", linhas_da_celula[indice]])

    if len(linhas) == 0:
        linhas.append(["-", "Nenhum", "-"])

    exibir_tabela_ascii(cabecalhos, linhas, [6, 18, 34])


def exibir_resultado_resumido(caminho, tokens, tabela_simbolos, status):
    print("3. RESULTADO DA ANALISE SINTATICA")
    print()

    total_tokens = 0
    for token in tokens:
        if token.tipo != "EOF":
            total_tokens += 1

    linhas = [
        ["Arquivo analisado", caminho],
        ["Total de tokens", total_tokens],
        ["Identificadores", len(tabela_simbolos.entradas)],
        ["Status", status],
    ]
    exibir_tabela_ascii(["Item", "Valor"], linhas, [24, 48])


def compilar(caminho, mostrar_rastro=False, mostrar_tokens=True):
    try:
        with open(caminho, "r", encoding="utf-8") as arquivo:
            codigo_fonte = arquivo.read()
    except FileNotFoundError:
        print(f"Erro: arquivo não encontrado: {caminho}")
        return False

    analisador_lexico = AnalisadorLexico(codigo_fonte)

    try:
        tokens = analisador_lexico.analisar()
    except ErroLexico as erro:
        if not mostrar_tokens:
            print("1. LISTA DE TOKENS")
            print("  Ocultada pela opção --sem-tokens.")
        else:
            print("1. LISTA DE TOKENS")
            print("  Nenhuma lista completa foi gerada devido ao erro léxico.")

        print()
        exibir_tabela_simbolos(analisador_lexico.tabela_simbolos)
        print()
        exibir_resultado_resumido(caminho, [], analisador_lexico.tabela_simbolos, str(erro))
        return False

    if mostrar_tokens:
        exibir_lista_tokens(tokens)
        print()

    exibir_tabela_simbolos(analisador_lexico.tabela_simbolos)
    print()

    try:
        analisador_sintatico = AnalisadorSintatico(tokens, mostrar_rastro)
        analisador_sintatico.analisar()
        exibir_resultado_resumido(
            caminho,
            tokens,
            analisador_lexico.tabela_simbolos,
            "Analise concluida com sucesso",
        )
        if mostrar_rastro:
            print()
            analisador_sintatico.exibir_rastro()
        return True
    except ErroSintatico as erro:
        exibir_resultado_resumido(
            caminho,
            tokens,
            analisador_lexico.tabela_simbolos,
            str(erro),
        )
        return False


def executar():
    analisador_argumentos = argparse.ArgumentParser(
        description="Analisadores léxico e sintático da linguagem L1",
    )
    analisador_argumentos.add_argument("arquivo", help="arquivo-fonte da linguagem L1")
    analisador_argumentos.add_argument(
        "--rastro",
        action="store_true",
        help="exibe as regras aplicadas durante o parsing",
    )
    analisador_argumentos.add_argument(
        "--sem-tokens",
        action="store_true",
        help="oculta a tabela da lista de tokens",
    )
    argumentos = analisador_argumentos.parse_args()
    mostrar_tokens = not argumentos.sem_tokens
    compilou = compilar(argumentos.arquivo, argumentos.rastro, mostrar_tokens)

    if compilou:
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(executar())
