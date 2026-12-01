import io
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "src"))

from lexico import AnalisadorLexico, ErroLexico
from sintatico import AnalisadorSintatico, ErroSintatico, compilar, formatar_token


PASTA_TESTES = Path(__file__).resolve().parent


def analisar_arquivo(caminho):
    codigo_fonte = caminho.read_text(encoding="utf-8")
    analisador_lexico = AnalisadorLexico(codigo_fonte)
    tokens = analisador_lexico.analisar()
    analisador_sintatico = AnalisadorSintatico(tokens)
    return analisador_sintatico.analisar()


class TesteSintatico(unittest.TestCase):
    def test_programa_completo_valido(self):
        caminho = PASTA_TESTES / "exemplos_validos" / "apresentacao.l1"
        resultado = analisar_arquivo(caminho)
        self.assertTrue(resultado)

    def test_precedencia_multiplicacao(self):
        codigo = "program exemplo; begin valor := 1 + 2 * 3 end."
        analisador_lexico = AnalisadorLexico(codigo)
        tokens = analisador_lexico.analisar()
        analisador_sintatico = AnalisadorSintatico(tokens)
        self.assertTrue(analisador_sintatico.analisar())

    def test_falta_parentese(self):
        caminho = PASTA_TESTES / "erros_sintaticos" / "falta_parentese.l1"
        codigo = caminho.read_text(encoding="utf-8")
        analisador_lexico = AnalisadorLexico(codigo)
        tokens = analisador_lexico.analisar()

        with self.assertRaises(ErroSintatico) as contexto:
            AnalisadorSintatico(tokens).analisar()

        self.assertGreater(contexto.exception.linha, 0)

    def test_falta_ponto(self):
        caminho = PASTA_TESTES / "erros_sintaticos" / "falta_ponto.l1"
        codigo = caminho.read_text(encoding="utf-8")
        analisador_lexico = AnalisadorLexico(codigo)
        tokens = analisador_lexico.analisar()

        with self.assertRaises(ErroSintatico):
            AnalisadorSintatico(tokens).analisar()

    def test_saida_formatada_tem_tres_secoes(self):
        caminho = PASTA_TESTES / "exemplos_validos" / "apresentacao.l1"
        saida = io.StringIO()

        with redirect_stdout(saida):
            resultado = compilar(caminho)

        texto = saida.getvalue()
        self.assertTrue(resultado)
        self.assertIn("1. LISTA DE TOKENS", texto)
        self.assertIn("2. TABELA DE SIMBOLOS", texto)
        self.assertIn("3. RESULTADO DA ANALISE SINTATICA", texto)
        self.assertIn("Arquivo analisado", texto)
        self.assertIn("Total de tokens", texto)
        self.assertIn("Identificadores", texto)
        self.assertIn("Analise concluida com sucesso", texto)

    def test_sem_tokens_oculta_lista(self):
        caminho = PASTA_TESTES / "exemplos_validos" / "apresentacao.l1"
        saida = io.StringIO()

        with redirect_stdout(saida):
            resultado = compilar(caminho, False, False)

        texto = saida.getvalue()
        self.assertTrue(resultado)
        self.assertNotIn("1. LISTA DE TOKENS", texto)
        self.assertIn("2. TABELA DE SIMBOLOS", texto)
        self.assertIn("3. RESULTADO DA ANALISE SINTATICA", texto)

    def test_resultado_sintatico_mostra_erro_resumido(self):
        caminho = PASTA_TESTES / "erros_sintaticos" / "falta_parentese.l1"
        saida = io.StringIO()

        with redirect_stdout(saida):
            resultado = compilar(caminho)

        texto = saida.getvalue()
        self.assertFalse(resultado)
        self.assertIn("Erro sintático", texto)
        self.assertIn("linha 4", texto)

    def test_cobertura_ampla_das_construcoes_da_gramatica(self):
        codigo = '''program completo;
var n, limite: int; ativo: bool;
procedure iniciar()
begin
  n := 0
end;
function soma(a: int, b: int): int
begin
  return a + b * 2
end;
begin
  iniciar();
  limite := soma(3, 4);
  ativo := true;
  while n != limite do begin
    if n >= limite then break else n := n - 1;
    continue
  end;
  print(n);
  print(10);
  print("fim")
end.
'''
        analisador_lexico = AnalisadorLexico(codigo)
        tokens = analisador_lexico.analisar()
        analisador_sintatico = AnalisadorSintatico(tokens)

        self.assertTrue(analisador_sintatico.analisar())

    def test_formatacao_classica_dos_tokens(self):
        codigo = 'if Contador := 2; print("fim")'
        analisador_lexico = AnalisadorLexico(codigo)
        tokens = analisador_lexico.analisar()

        formatados = []
        for token in tokens:
            if token.tipo != "EOF":
                formatados.append(formatar_token(token))

        self.assertIn("<IF, >", formatados)
        self.assertIn("<ID, 1>", formatados)
        self.assertIn("<ASSIGN, >", formatados)
        self.assertIn("<NUM, 2>", formatados)
        self.assertIn('<STRING, "fim">', formatados)

    def test_erros_lexicos_da_pasta(self):
        pasta = PASTA_TESTES / "erros_lexicos"

        for caminho in pasta.glob("*.l1"):
            codigo = caminho.read_text(encoding="utf-8")
            analisador_lexico = AnalisadorLexico(codigo)

            with self.assertRaises(ErroLexico):
                analisador_lexico.analisar()


if __name__ == "__main__":
    unittest.main()
