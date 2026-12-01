# Compilador da Linguagem L1

Este projeto implementa apenas o analisador léxico e o analisador sintático da linguagem definida em `Gramática.pdf`.

## Executar

```bash
python3 src/sintatico.py testes/exemplos_validos/apresentacao.l1
```

Para exibir o rastro das regras aplicadas:

```bash
python3 src/sintatico.py testes/exemplos_validos/apresentacao.l1 --rastro
```

Para ocultar a lista de tokens durante a apresentação:

```bash
python3 src/sintatico.py testes/exemplos_validos/apresentacao.l1 --sem-tokens
```

## Testar

```bash
python3 -m unittest discover -s testes -p 'teste_*.py' -v
```

Consulte `DOCUMENTACAO.md` para a documentação técnica completa.
