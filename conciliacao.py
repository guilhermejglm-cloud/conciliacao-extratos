"""Conciliação bancária simples: extrato x lançamentos internos.

Demonstração com dados fictícios, inspirada em um caso real de automação
financeira (30 extratos processados, de 3h para 5 min). Não é o código
original e não contém dado de cliente.

Regra central, determinística: um lançamento do extrato concilia com um
lançamento interno quando o valor é exatamente igual (em centavos) e as
datas estão a no máximo 3 dias de distância. Nada é "adivinhado": o que
não casa vai para revisão humana.
"""

import csv
import sys
from datetime import date
from pathlib import Path


def ler_csv(caminho):
    """Lê um CSV com colunas data, descricao, valor. Devolve lista de dicts."""
    lancamentos = []
    with open(caminho, newline="", encoding="utf-8") as arquivo:
        for linha in csv.DictReader(arquivo):
            lancamentos.append(
                {
                    "data": date.fromisoformat(linha["data"].strip()),
                    "descricao": linha["descricao"].strip(),
                    "valor_centavos": para_centavos(linha["valor"]),
                }
            )
    return lancamentos


def para_centavos(valor_texto):
    """Converte '1234.56' ou '-89,90' para centavos inteiros (sem float)."""
    texto = valor_texto.strip().replace(".", "").replace(",", ".") \
        if "," in valor_texto else valor_texto.strip()
    sinal = -1 if texto.startswith("-") else 1
    texto = texto.lstrip("-+")
    inteiro, _, centavos = texto.partition(".")
    centavos = (centavos + "00")[:2]
    return sinal * (int(inteiro or 0) * 100 + int(centavos))


def conciliar(extrato, internos, janela_dias=3):
    """Casa extrato com internos. Cada interno é usado no máximo uma vez.

    Devolve (conciliados, pendentes_extrato, pendentes_internos).
    """
    internos_livres = list(internos)
    conciliados = []
    pendentes_extrato = []

    for item in extrato:
        par = None
        for candidato in internos_livres:
            mesmo_valor = candidato["valor_centavos"] == item["valor_centavos"]
            perto_na_data = abs((candidato["data"] - item["data"]).days) <= janela_dias
            if mesmo_valor and perto_na_data:
                par = candidato
                break
        if par is None:
            pendentes_extrato.append(item)
        else:
            internos_livres.remove(par)
            conciliados.append((item, par))

    return conciliados, pendentes_extrato, internos_livres


def formatar_valor(centavos):
    sinal = "-" if centavos < 0 else ""
    centavos = abs(centavos)
    return f"{sinal}R$ {centavos // 100:,}.{centavos % 100:02d}".replace(",", ".")


def relatorio(conciliados, pendentes_extrato, pendentes_internos):
    linhas = [
        f"Conciliados: {len(conciliados)}",
        f"Pendentes no extrato (revisar): {len(pendentes_extrato)}",
        f"Pendentes internos (revisar): {len(pendentes_internos)}",
        "",
    ]
    for item in pendentes_extrato:
        linhas.append(
            f"EXTRATO  {item['data']}  {formatar_valor(item['valor_centavos']):>12}  {item['descricao']}"
        )
    for item in pendentes_internos:
        linhas.append(
            f"INTERNO  {item['data']}  {formatar_valor(item['valor_centavos']):>12}  {item['descricao']}"
        )
    if not pendentes_extrato and not pendentes_internos:
        linhas.append("Tudo conciliado. Nenhum item para revisão humana.")
    return "\n".join(linhas)


def main(argv=None):
    argv = argv or sys.argv[1:]
    base = Path(__file__).parent / "dados"
    caminho_extrato = argv[0] if len(argv) > 0 else base / "extrato_exemplo.csv"
    caminho_internos = argv[1] if len(argv) > 1 else base / "lancamentos_exemplo.csv"

    extrato = ler_csv(caminho_extrato)
    internos = ler_csv(caminho_internos)
    resultado = conciliar(extrato, internos)
    print(relatorio(*resultado))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
