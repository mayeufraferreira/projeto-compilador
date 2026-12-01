# Documentação do Compilador L1

## 1. Objetivo

Este projeto implementa o front-end inicial da linguagem L1: análise léxica e análise sintática. A fonte da linguagem é o documento `Gramática.pdf`, que descreve uma gramática livre de contexto em BNF.

A implementação não realiza análise semântica, geração de tabela de símbolos completa, código intermediário ou código final. Os identificadores são registrados pelo lexer para preparar a próxima etapa sem antecipar verificações semânticas.

## 2. Estrutura

- `docs/`: Gramática, README e esta documentação.
- `src/lexico.py`: tokens, expressões regulares, tabela de símbolos e scanner.
- `src/sintatico.py`: parser descendente recursivo, CLI e rastro de derivação.
- `testes/`: arquivos-fonte válidos e inválidos e testes `unittest`.

A separação entre scanner e parser evita misturar reconhecimento de caracteres com as decisões da gramática. O módulo léxico entrega tokens com tipo, lexema, linha e coluna. O módulo sintático consume esses tokens pela posição atual, sem depender dos caracteres originais.

## 3. Convenção Léxica

As palavras reservadas são reconhecidas exatamente em letras minúsculas. As formas `Program`, `VAR` ou `IF` não são reservadas nesta implementação e tornam-se identificadores. Identificadores diferenciam maiúsculas e minúsculas: `Contador` e `contador` recebem índices diferentes na tabela de símbolos.

Expressões regulares principais:

| Categoria | Expressão regular |
|---|---|
| Identificador | `^[A-Za-z][A-Za-z0-9_]*$` |
| Número | `^[0-9]+$` |
| Texto | `^"[^"]*"$` |
| Atribuição | `^:=$` |
| Igualdade | `^==$` |
| Diferente | `^!=$` |
| Maior ou igual | `^>=$` |
| Menor ou igual | `^<=$` |

Outros operadores são `>`, `<`, `+`, `-`, `*` e `/`. Delimitadores: `(`, `)`, `,`, `:`, `;` e `.`.

As palavras reservadas possuem expressões individuais como `^program$`, `^begin$`, `^if$` e similares, todas reunidas em `EXPRESSOES_REGULARES["PALAVRAS_RESERVADAS"]`.

Espaços e quebras de linha são ignorados. Quebras de linha alteram os contadores de linha e coluna. Comentários iniciados por `{` são descartados até o fechamento por `}`.

## 4. Ordem de Reconhecimento

Os operadores de dois caracteres são testados antes dos operadores unitários:

1. `:=`, `==`, `!=`, `>=`, `<=`.
2. Identificadores ou números.
3. Operadores unitários e delimitadores.
4. Caractere inválido.

Essa ordem evita que `==` seja dividido em dois operadores `=` ou que `:=` seja dividido em `:` e `=`.

## 4.1 Formato da Lista de Tokens

A lista exibida no terminal usa o formato clássico `<TIPO, atributo>`:

- `<ID, indice>` para identificadores. O índice é reutilizado quando o mesmo símbolo ocorre novamente.
- `<NUM, 2>` para números literais.
- `<STRING, "fim">` para textos literais.
- `<IF, >`, `<ASSIGN, >`, `<PLUS, >`, `<TIMES, >` e `<SEMI, >` para palavras reservadas, operadores e pontuação.

Internamente, cada objeto `Token` continua armazenando tipo, lexema, linha e coluna. A coluna foi mantida para diagnóstico, mas a apresentação da lista mostra somente número sequencial, token e linha.

## 5. Tabela de Símbolos

Nesta entrega inicial, a tabela guarda identificadores encontrados pelo scanner. Cada entrada contém:

- nome do identificador;
- lista de ocorrências `(linha, coluna)`.

Variáveis, parâmetros, funções e procedimentos ainda não recebem classificação semântica. Os campos previstos para uma fase futura são classe, tipo, escopo, quantidade de parâmetros e tipos dos parâmetros, conforme a especificação da Gramática e o material de tabela de símbolos.

A tabela é exibida no ponto de entrada antes da análise sintática. Na saída do terminal, ela contém exatamente `Indice`, `Simbolo` e `Linha`. O símbolo preserva maiúsculas e minúsculas e cada linha guarda todas as linhas de ocorrência em que o identificador aparece. Listas longas são quebradas somente após uma vírgula, nunca dentro de um número.

O terminal é dividido nas seguintes seções:

1. `LISTA DE TOKENS`.
2. `TABELA DE SIMBOLOS`.
3. `RESULTADO DA ANALISE SINTATICA`.

Cada seção usa tabelas ASCII alinhadas e bordas `+---+`. O resumo final informa o arquivo analisado, o total de tokens reconhecidos, o total de identificadores e o status da análise. Os identificadores são diferenciados por maiúsculas e minúsculas.

## 6. Análise Sintática

O analisador sintático é descendente recursivo e preditivo, com lookahead único, portanto pode ser classificado como LL(1). Cada não-terminal principal corresponde a um método:

- `analisar_programa`;
- `analisar_bloco`;
- `analisar_declaracoes_variaveis`;
- `analisar_declaracao_subrotina`;
- `analisar_comandos`;
- `analisar_comando`;
- `analisar_expressao`;
- `analisar_expressao_aritmetica`;
- `analisar_termo`;
- `analisar_fator`.

A gramática não apresenta recursão à esquerda direta, então não houve eliminação de recursão. A produção de `comando-id` já está fatorada: depois de um `ID`, o parser escolhe atribuição ou chamada pelo próximo token.

## 7. Precedência

A hierarquia da gramática determina a precedência:

- Expressão relacional externa;
- Adição e subtração;
- Multiplicação e divisão;
- Fator, identificador, chamado, literal ou parêntese.

Os operadores `*` e `/` ligam mais que `+` e `-`. Cada nível processa operadores com associatividade à esquerda. Os operadores unários `+` e `-` são resolvidos diretamente em `analisar_fator`.

## 8. Else Pendente

A convenção adotada associa `else` ao `if` interno ainda sem correspondência. Ela é implementada pela chamada recursiva de `analisar_comando` dentro do comando do `then` antes da consulta opcional por `ELSE` no nível externo.

## 9. Erros

Os erros léxicos reportam uma mensagem, linha e coluna. Comentários não fechados e literais de texto não fechados são casos especiais.

Os erros sintáticos reportam o elemento esperado, o token encontrado e a linha e coluna do token. A recuperação é interrompida no primeiro erro, no chamado modo pânico, evitando transformações silenciosas no programa-fonte.

## 10. Execução

Executar um programa válido:

```bash
python3 src/sintatico.py testes/exemplos_validos/apresentacao.l1
```

Executar com rastro das produções:

```bash
python3 src/sintatico.py testes/exemplos_validos/apresentacao.l1 --rastro
```

Ocultar a tabela de tokens:

```bash
python3 src/sintatico.py testes/exemplos_validos/apresentacao.l1 --sem-tokens
```

Demonstrar erro léxico:

```bash
python3 src/sintatico.py testes/erros_lexicos/simbolo_invalido.l1
```

Demonstrar erro sintático:

```bash
python3 src/sintatico.py testes/erros_sintaticos/falta_parentese.l1
```

## 11. Depuração

Adicione um breakpoint em `AnalisadorLexico.analisar` para acompanhar cada token. Use `analisar_fator`, `analisar_termo` e `analisar_expressao_aritmetica` para observar precedência. Use `esperar` para localizar divergências entre a gramática e o token atual.

A opção `--rastro` exibe as produções aplicadas pela derivação mais à esquerda.

## 12. Testes

Na raiz do projeto:

```bash
python3 -m unittest discover -s testes -p 'teste_*.py' -v
```

Os testes cobrem palavras reservadas, operadores, texto, booleanos, tabela de símbolos, ocorrências, erros léxicos e sintáticos, o programa completo de apresentação e as seções formatadas da saída. Também verificam que `--sem-tokens` oculta apenas a tabela de tokens.

## 13. Evolução Futura

O lexer pode entregar uma tabela com novos atributos sem mudar a sequência de tokens. O parser pode receber armazenamento adicional em cada nó ou produzir uma AST sem reconstruir os métodos. A fase semântica poderá consumir os identificadores e validar tipos, escopos, redeclarações, parâmetros e uso de `break` e `continue`.

O primeiro passo será separar os contextos sintático e semântico: continuar usando a gramática atual para reconhecimento e adicionar uma nova passagem sobre o resultado sintático para informações de significado.

## 14. Fundamentação

As decisões seguem os conceitos da análise léxica por padrões e expressões regulares, parser descendente, derivação mais à esquerda, FIRST/FOLLOW e modo pânico descritos pelos materiais da disciplina e pelas referências:

- AHO, A. V.; SETHI, R.; ULLMAN, J. D. *Compiladores: Princípios, Técnicas e Ferramentas*. 2ª edição. Pearson, 2008.
- PRICE, A. M.; TOSCANI, S. S. *Implementação de Linguagens de Programação: Compiladores*. 3ª edição. Bookman, 2008.
- DELAMARO, M. E. *Como Construir um Compilador Utilizando Ferramentas Java*. Novatec, 2004.
- LOUDEN, Kenneth C. *Compiladores: Princípios e Práticas*. Cengage Learning.
- COOPER, Keith. *Construindo Compiladores*. GEN LTC, 2013.
- SANTOS, Pedro Reis; LANGLOIS, Thibault. *Compiladores: Da Teoria à Prática*. FCA, 2014.
- SETZER, V. *A Construção de Um Compilador*. Campus, 1986.
