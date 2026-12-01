import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "src"))

from lexico import AnalisadorLexico, ErroLexico


class TesteLexico(unittest.TestCase):
    def test_tokens_basicos(self):
        analisador = AnalisadorLexico("program exemplo; var valor: int;")
        tokens = analisador.analisar()
        tipos = []
        for token in tokens:
            tipos.append(token.tipo)

        self.assertIn("PROGRAM", tipos)
        self.assertIn("ID", tipos)
        self.assertIn("SEMI", tipos)
        self.assertIn("VAR", tipos)
        self.assertIn("INT", tipos)

    def test_operadores_de_dois_caracteres(self):
        analisador = AnalisadorLexico(":= == != >= <=")
        tokens = analisador.analisar()
        tipos = []
        for token in tokens:
            tipos.append(token.tipo)

        self.assertEqual(tipos, ["ASSIGN", "EQ", "NE", "GE", "LE", "EOF"])

    def test_texto_e_booleanos(self):
        analisador = AnalisadorLexico('print("ola", true, false)')
        tokens = analisador.analisar()
        tipos = []
        for token in tokens:
            tipos.append(token.tipo)

        self.assertIn("STRING", tipos)
        self.assertIn("TRUE", tipos)
        self.assertIn("FALSE", tipos)

    def test_tabela_de_simbolos(self):
        analisador = AnalisadorLexico("var valor, limite: int;")
        analisador.analisar()

        self.assertIn("valor", analisador.tabela_simbolos.entradas)
        self.assertIn("limite", analisador.tabela_simbolos.entradas)

    def test_identificadores_sao_case_sensitive(self):
        analisador = AnalisadorLexico("contador Contador contador")
        tokens = analisador.analisar()

        indices = []
        for token in tokens:
            if token.tipo == "ID":
                indices.append(token.atributo)

        self.assertEqual(indices, ["1", "2", "1"])
        self.assertIn("contador", analisador.tabela_simbolos.entradas)
        self.assertIn("Contador", analisador.tabela_simbolos.entradas)

    def test_palavra_reservada_em_caixa_alta_e_id(self):
        analisador = AnalisadorLexico("if IF If")
        tokens = analisador.analisar()

        tipos = []
        for token in tokens:
            if token.tipo != "EOF":
                tipos.append(token.tipo)

        self.assertEqual(tipos, ["IF", "ID", "ID"])

    def test_atributos_de_numero_texto_e_reservada(self):
        analisador = AnalisadorLexico('contador := 2; print("fim")')
        tokens = analisador.analisar()

        tipos_e_atributos = {}
        for token in tokens:
            tipos_e_atributos[token.tipo] = token.atributo

        self.assertEqual(tipos_e_atributos["ID"], "1")
        self.assertEqual(tipos_e_atributos["NUM"], "2")
        self.assertEqual(tipos_e_atributos["STRING"], '"fim"')
        self.assertEqual(tipos_e_atributos["ASSIGN"], "")

    def test_tabela_registra_ocorrencias(self):
        analisador = AnalisadorLexico("begin valor := valor + 1 end")
        analisador.analisar()
        entrada = analisador.tabela_simbolos.entradas["valor"]

        self.assertEqual(len(entrada.ocorrencias), 2)

    def test_caractere_invalido_informa_linha_e_coluna(self):
        analisador = AnalisadorLexico("program teste;\nbegin\n  valor := @\nend.")

        with self.assertRaises(ErroLexico) as contexto:
            analisador.analisar()

        self.assertEqual(contexto.exception.linha, 3)
        self.assertEqual(contexto.exception.coluna, 12)

    def test_texto_nao_fechado(self):
        analisador = AnalisadorLexico('print("texto)')

        with self.assertRaises(ErroLexico):
            analisador.analisar()


if __name__ == "__main__":
    unittest.main()
