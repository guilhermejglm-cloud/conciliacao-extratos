import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from conciliacao import conciliar, para_centavos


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

    def test_interno_nao_e_usado_duas_vezes(self):
        extrato = [item(1, 5000), item(1, 5000)]
        conciliados, pend_e, _ = conciliar(extrato, [item(1, 5000)])
        self.assertEqual(len(conciliados), 1)
        self.assertEqual(len(pend_e), 1)


if __name__ == "__main__":
    unittest.main()
