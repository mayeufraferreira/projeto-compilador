import re


EXPRESSOES_REGULARES = {
    "PALAVRAS_RESERVADAS": {
        "program": r"^program$", "var": r"^var$", "int": r"^int$",
        "bool": r"^bool$", "procedure": r"^procedure$", "function": r"^function$",
        "begin": r"^begin$", "end": r"^end$", "if": r"^if$",
        "else": r"^else$", "while": r"^while$", "then": r"^then$",
        "do": r"^do$", "return": r"^return$", "break": r"^break$",
        "continue": r"^continue$", "print": r"^print$", "true": r"^true$",
        "false": r"^false$",
    },
    "ID": r"^[A-Za-z][A-Za-z0-9_]*$",
    "NUM": r"^[0-9]+$",
    "STRING": r'^"[^"]*"$',
    "ASSIGN": r"^:=$",
    "EQ": r"^==$",
    "NE": r"^!=$",
    "GE": r"^>=$",
    "LE": r"^<=$",
    "GT": r"^>$",
    "LT": r"^<$",
    "PLUS": r"^\+$",
    "MINUS": r"^-$",
    "TIMES": r"^\*$",
    "DIV": r"^/$",
    "LPAREN": r"^\($",
    "RPAREN": r"^\)$",
    "COMMA": r"^,$",
    "COLON": r"^:$",
    "SEMI": r"^;$",
    "DOT": r"^\.$",
}


TIPOS_PALAVRAS_RESERVADAS = {
    "program": "PROGRAM",
    "var": "VAR",
    "int": "INT",
    "bool": "BOOL",
    "procedure": "PROCEDURE",
    "function": "FUNCTION",
    "begin": "BEGIN",
    "end": "END",
    "if": "IF",
    "else": "ELSE",
    "while": "WHILE",
    "then": "THEN",
    "do": "DO",
    "return": "RETURN",
    "break": "BREAK",
    "continue": "CONTINUE",
    "print": "PRINT",
    "true": "TRUE",
    "false": "FALSE",
}


class ErroLexico(Exception):
    def __init__(self, mensagem, linha, coluna):
        super().__init__(mensagem)
        self.mensagem = mensagem
        self.linha = linha
        self.coluna = coluna

    def __str__(self):
        return f"Erro léxico na linha {self.linha}, coluna {self.coluna}: {self.mensagem}"


class Token:
    def __init__(self, tipo, lexema, linha, coluna, atributo=""):
        self.tipo = tipo
        self.lexema = lexema
        self.linha = linha
        self.coluna = coluna
        self.atributo = atributo


class EntradaTabela:
    def __init__(self, nome, linha, coluna, indice):
        self.nome = nome
        self.indice = indice
        self.ocorrencias = []
        self.linhas = []
        self.adicionar_ocorrencia(linha, coluna)

    def adicionar_ocorrencia(self, linha, coluna):
        ocorrencia = (linha, coluna)
        if ocorrencia not in self.ocorrencias:
            self.ocorrencias.append(ocorrencia)
        if linha not in self.linhas:
            self.linhas.append(linha)


class TabelaSimbolos:
    def __init__(self):
        self.entradas = {}

    def inserir(self, nome, linha, coluna):
        if nome in self.entradas:
            entrada = self.entradas[nome]
            entrada.adicionar_ocorrencia(linha, coluna)
            return entrada.indice

        indice = len(self.entradas) + 1
        self.entradas[nome] = EntradaTabela(nome, linha, coluna, indice)
        return indice

    def obter_indice(self, nome):
        entrada = self.entradas.get(nome)
        if entrada is None:
            return None
        return entrada.indice

    def exibir(self):
        print("+--------+--------------+----------------------------------+")
        print("| Indice | Simbolo      | Linha                            |")
        print("+--------+--------------+----------------------------------+")

        if len(self.entradas) == 0:
            print("| -      | Nenhum       | -                                |")
            print("+--------+--------------+----------------------------------+")
            return

        for entrada in self.entradas.values():
            linhas = ", ".join(str(linha) for linha in entrada.linhas)
            print(f"| {str(entrada.indice):<6} | {entrada.nome:<12} | {linhas:<32} |")

        print("+--------+--------------+----------------------------------+")


class AnalisadorLexico:
    def __init__(self, codigo_fonte):
        self.codigo_fonte = codigo_fonte
        self.posicao = 0
        self.linha = 1
        self.coluna = 1
        self.tabela_simbolos = TabelaSimbolos()

    def analisar(self):
        tokens = []

        while self.posicao < len(self.codigo_fonte):
            caractere = self.codigo_fonte[self.posicao]

            if caractere.isspace():
                self.avancar()
                continue

            if caractere == "{":
                self.ignorar_comentario()
                continue

            if caractere == '"':
                token = self.ler_texto()
                tokens.append(token)
                continue

            token = self.ler_operador_duplo()
            if token is not None:
                tokens.append(token)
                continue

            token = self.ler_identificador_ou_numero()
            if token is not None:
                tokens.append(token)
                continue

            token = self.ler_operador_unitario_ou_delimitador()
            if token is not None:
                tokens.append(token)
                continue

            linha_inicial = self.linha
            coluna_inicial = self.coluna
            lexema_problematico = caractere
            self.avancar()
            raise ErroLexico(
                f"símbolo ou lexema inválido '{lexema_problematico}'",
                linha_inicial,
                coluna_inicial,
            )

        tokens.append(Token("EOF", "", self.linha, self.coluna))
        return tokens

    def avancar(self):
        caractere = self.codigo_fonte[self.posicao]
        self.posicao += 1

        if caractere == "\n":
            self.linha += 1
            self.coluna = 1
        else:
            self.coluna += 1

    def ignorar_comentario(self):
        linha_inicial = self.linha
        coluna_inicial = self.coluna
        self.avancar()

        while self.posicao < len(self.codigo_fonte):
            if self.codigo_fonte[self.posicao] == "}":
                self.avancar()
                return
            self.avancar()

        raise ErroLexico("comentário não fechado, esperado '}'", linha_inicial, coluna_inicial)

    def ler_texto(self):
        linha_inicial = self.linha
        coluna_inicial = self.coluna
        inicio = self.posicao
        self.avancar()

        while self.posicao < len(self.codigo_fonte):
            caractere = self.codigo_fonte[self.posicao]
            if caractere == '"':
                self.avancar()
                fim = self.posicao
                lexema = self.codigo_fonte[inicio:fim]

                if re.match(EXPRESSOES_REGULARES["STRING"], lexema):
                    valor_texto = lexema[1:-1]
                    return Token("STRING", valor_texto, linha_inicial, coluna_inicial, f'"{valor_texto}"')

            if caractere == "\n":
                break
            self.avancar()

        raise ErroLexico("literal de texto não fechado, esperado aspas finais", linha_inicial, coluna_inicial)

    def ler_operador_duplo(self):
        operadores = [":=", "==", "!=", ">=", "<="]
        for lexema in operadores:
            fim = self.posicao + len(lexema)
            if self.codigo_fonte[self.posicao:fim] == lexema:
                linha_inicial = self.linha
                coluna_inicial = self.coluna
                tipo = self.tipo_por_lexema(lexema)

                for caractere in lexema:
                    self.avancar()

                return Token(tipo, lexema, linha_inicial, coluna_inicial)

        return None

    def ler_identificador_ou_numero(self):
        caractere = self.codigo_fonte[self.posicao]
        if not (caractere.isalpha() or caractere == "_") and not caractere.isdigit():
            return None

        linha_inicial = self.linha
        coluna_inicial = self.coluna
        inicio = self.posicao

        while self.posicao < len(self.codigo_fonte):
            caractere_atual = self.codigo_fonte[self.posicao]
            if caractere_atual.isalnum() or caractere_atual == "_":
                self.avancar()
            else:
                break

        lexema = self.codigo_fonte[inicio:self.posicao]

        if re.match(EXPRESSOES_REGULARES["NUM"], lexema):
            return Token("NUM", lexema, linha_inicial, coluna_inicial, lexema)

        if re.match(EXPRESSOES_REGULARES["ID"], lexema):
            tabela_reservadas = EXPRESSOES_REGULARES["PALAVRAS_RESERVADAS"]
            if lexema in tabela_reservadas:
                tipo = TIPOS_PALAVRAS_RESERVADAS[lexema]
                return Token(tipo, lexema, linha_inicial, coluna_inicial, "")

            indice = self.tabela_simbolos.inserir(lexema, linha_inicial, coluna_inicial)
            return Token("ID", lexema, linha_inicial, coluna_inicial, str(indice))

        raise ErroLexico(
            f"lexema inválido '{lexema}'",
            linha_inicial,
            coluna_inicial,
        )

    def ler_operador_unitario_ou_delimitador(self):
        lexema = self.codigo_fonte[self.posicao]
        linha_inicial = self.linha
        coluna_inicial = self.coluna
        tipo = self.tipo_por_lexema(lexema)

        if tipo is None:
            return None

        self.avancar()
        return Token(tipo, lexema, linha_inicial, coluna_inicial)

    def tipo_por_lexema(self, lexema):
        tipos = {
            ">": "GT", "<": "LT", "+": "PLUS", "-": "MINUS",
            "*": "TIMES", "/": "DIV", "(": "LPAREN", ")": "RPAREN",
            ",": "COMMA", ":": "COLON", ";": "SEMI", ".": "DOT",
            ":=": "ASSIGN", "==": "EQ", "!=": "NE", ">=": "GE", "<=": "LE",
        }
        return tipos.get(lexema)
