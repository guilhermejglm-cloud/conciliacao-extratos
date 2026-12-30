import contextlib
import io
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from conciliacao import conciliar, formatar_valor, ler_csv, main, para_centavos


def item(dia, valor, descricao="teste"):
    return {"data": date(2026, 12, dia), "descricao": descricao,
            "valor_centavos": valor}


class TestParaCentavos(unittest.TestCase):
    def test_ponto_decimal(self):
        self.assertEqual(para_centavos("1500.00"), 150000)

    def test_virgula_e_milhar(self):
        self.assertEqual(para_centavos("1.500,00"), 150000)

    def test_negativo(self):
        self.assertEqual(para_centavos("-35,90"), -3590)
        self.assertEqual(para_centavos("-0.50"), -50)

    def test_formato_duvidoso_e_recusado(self):
        for texto in ("1.500", "1,500.00", "10.999", "10,5", "", "abc", "--5"):
            with self.subTest(texto=texto), self.assertRaises(ValueError):
                para_centavos(texto)


class TestFormatarValor(unittest.TestCase):
    def test_formato_brasileiro(self):
        self.assertEqual(formatar_valor(123456789), "R$ 1.234.567,89")
        self.assertEqual(formatar_valor(-5), "-R$ 0,05")


class TestLerCsv(unittest.TestCase):
    def ler(self, texto, encoding="utf-8"):
        with tempfile.TemporaryDirectory() as pasta:
            caminho = Path(pasta) / "teste.csv"
            caminho.write_text(texto, encoding=encoding)
            return ler_csv(caminho)

    def test_csv_salvo_pelo_excel(self):
        lidos = self.ler("data,descricao,valor\n2026-12-01,A,10.00\n", "utf-8-sig")
        self.assertEqual(lidos, [item(1, 1000, "A")])

    def test_erro_informa_a_linha(self):
        with self.assertRaisesRegex(ValueError, "linha 3"):
            self.ler("data,descricao,valor\n2026-12-01,A,10.00\n2026-12-02,B,1.500\n")

    def test_coluna_faltando(self):
        with self.assertRaisesRegex(ValueError, "faltam as colunas valor"):
            self.ler("data,descricao\n2026-12-01,A\n")


class TestConciliar(unittest.TestCase):
    def test_casa_valor_e_data(self):
        conciliados, pend_e, pend_i = conciliar([item(1, 10000)], [item(2, 10000)])
        self.assertEqual(len(conciliados), 1)
        self.assertEqual(pend_e, [])
        self.assertEqual(pend_i, [])

    def test_valor_diferente_nao_casa(self):
        conciliados, pend_e, pend_i = conciliar([item(1, 10000)], [item(1, 9999)])
        self.assertEqual(conciliados, [])
        self.assertEqual(len(pend_e), 1)
        self.assertEqual(len(pend_i), 1)

    def test_fora_da_janela_nao_casa(self):
        conciliados, _, _ = conciliar([item(1, 10000)], [item(10, 10000)])
        self.assertEqual(conciliados, [])

    def test_limite_da_janela(self):
        self.assertEqual(len(conciliar([item(1, 100)], [item(4, 100)])[0]), 1)
        self.assertEqual(len(conciliar([item(1, 100)], [item(5, 100)])[0]), 0)

    def test_prefere_a_data_mais_proxima(self):
        longe, perto = item(2, 100, "longe"), item(5, 100, "perto")
        conciliados, _, pend_i = conciliar([item(5, 100)], [longe, perto])
        self.assertEqual(conciliados[0][1], perto)
        self.assertEqual(pend_i, [longe])

    def test_ordem_do_arquivo_nao_muda_o_resultado(self):
        extrato = [item(2, 100, "x"), item(5, 100, "y")]
        internos = [item(4, 100, "a"), item(8, 100, "b")]
        direto = conciliar(extrato, internos)[0]
        invertido = conciliar(extrato[::-1], internos[::-1])[0]
        self.assertEqual(direto, invertido)

    def test_interno_nao_e_usado_duas_vezes(self):
        extrato = [item(1, 5000), item(1, 5000)]
        conciliados, pend_e, _ = conciliar(extrato, [item(1, 5000)])
        self.assertEqual(len(conciliados), 1)
        self.assertEqual(len(pend_e), 1)


class TestMain(unittest.TestCase):
    def rodar(self, argv):
        saida, erros = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(saida), contextlib.redirect_stderr(erros):
            codigo = main(argv)
        return codigo, saida.getvalue(), erros.getvalue()

    def test_dados_de_exemplo(self):
        codigo, saida, _ = self.rodar([])
        self.assertEqual(codigo, 0)
        self.assertIn("Conciliados: 5", saida)
        self.assertIn("R$ 1.800,00", saida)

    def test_um_arquivo_so_nao_mistura_com_o_exemplo(self):
        self.assertEqual(self.rodar(["extrato.csv"])[0], 2)

    def test_arquivo_inexistente(self):
        codigo, _, erros = self.rodar(["nao_existe.csv", "nao_existe.csv"])
        self.assertEqual(codigo, 1)
        self.assertIn("Não foi possível ler", erros)


if __name__ == "__main__":
    unittest.main()
