"""Conciliação bancária simples: extrato x lançamentos internos.

Demonstração com dados fictícios, inspirada em um caso real de automação
financeira (30 extratos processados, de 3h para 5 min). Não é o código
original e não contém dado de cliente.

Regra central, determinística: um lançamento do extrato concilia com um
lançamento interno quando o valor é exatamente igual (em centavos) e as
datas estão a no máximo 3 dias corridos de distância. Se houver mais de um
candidato, vale o de data mais próxima. Nada é "adivinhado": o que não casa
vai para revisão humana.
"""

import csv
import re
import sys
from datetime import date
from pathlib import Path

COLUNAS = ("data", "descricao", "valor")

# Só dois formatos de valor são aceitos. O resto é recusado, nunca interpretado.
VALOR_BR = re.compile(r"-?(\d+|\d{1,3}(\.\d{3})+),\d{2}")  # 1.500,00 ou 1500,00
VALOR_PONTO = re.compile(r"-?\d+(\.\d{2})?")  # 1500.00 ou 1500


def ler_csv(caminho):
    """Lê um CSV com colunas data, descricao, valor. Devolve lista de dicts.

    Linha com data ou valor inválido interrompe a leitura e diz onde está.
    """
    lancamentos = []
    # utf-8-sig também aceita o CSV salvo pelo Excel, que começa com um BOM.
    with open(caminho, newline="", encoding="utf-8-sig") as arquivo:
        leitor = csv.DictReader(arquivo)
        faltando = [c for c in COLUNAS if c not in (leitor.fieldnames or [])]
        if faltando:
            raise ValueError(f"{caminho}: faltam as colunas {', '.join(faltando)}")
        for linha in leitor:
            try:
                lancamentos.append(
                    {
                        "data": date.fromisoformat((linha["data"] or "").strip()),
                        "descricao": (linha["descricao"] or "").strip(),
                        "valor_centavos": para_centavos(linha["valor"] or ""),
                    }
                )
            except ValueError as erro:
                raise ValueError(f"{caminho}, linha {leitor.line_num}: {erro}") from erro
    return lancamentos


def para_centavos(valor_texto):
    """Converte '1.500,00' ou '1500.00' para centavos inteiros (sem float).

    Formato duvidoso, como '1.500' (mil e quinhentos ou um e meio?), gera erro.
    """
    texto = valor_texto.strip()
    if VALOR_BR.fullmatch(texto):
        texto = texto.replace(".", "").replace(",", ".")
    elif not VALOR_PONTO.fullmatch(texto):
        raise ValueError(f"valor em formato não aceito: {valor_texto!r}")
    sinal = -1 if texto.startswith("-") else 1
    inteiro, _, centavos = texto.lstrip("-").partition(".")
    return sinal * (int(inteiro) * 100 + int(centavos or 0))


def conciliar(extrato, internos, janela_dias=3):
    """Casa extrato com internos. Cada item é usado no máximo uma vez.

    Os pares de data mais próxima são fechados primeiro, então o resultado
    não depende de qual candidato aparece antes no arquivo.
    Devolve (conciliados, pendentes_extrato, pendentes_internos).
    """
    candidatos = []
    for e, item in enumerate(extrato):
        for i, interno in enumerate(internos):
            distancia = abs((interno["data"] - item["data"]).days)
            mesmo_valor = interno["valor_centavos"] == item["valor_centavos"]
            if mesmo_valor and distancia <= janela_dias:
                candidatos.append((distancia, e, i))

    par_do_extrato = {}
    internos_usados = set()
    for _, e, i in sorted(candidatos):
        if e not in par_do_extrato and i not in internos_usados:
            par_do_extrato[e] = i
            internos_usados.add(i)

    conciliados = [(extrato[e], internos[i]) for e, i in sorted(par_do_extrato.items())]
    pendentes_extrato = [x for e, x in enumerate(extrato) if e not in par_do_extrato]
    pendentes_internos = [x for i, x in enumerate(internos) if i not in internos_usados]
    return conciliados, pendentes_extrato, pendentes_internos


def formatar_valor(centavos):
    """Escreve centavos no formato brasileiro: 150000 vira 'R$ 1.500,00'."""
    sinal = "-" if centavos < 0 else ""
    reais, resto = divmod(abs(centavos), 100)
    milhar = f"{reais:,}".replace(",", ".")
    return f"{sinal}R$ {milhar},{resto:02d}"


def relatorio(conciliados, pendentes_extrato, pendentes_internos):
    """Monta o resumo e a lista de pendências para revisão humana."""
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
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) not in (0, 2):
        print("Uso: python conciliacao.py [extrato.csv lancamentos.csv]", file=sys.stderr)
        return 2
    base = Path(__file__).parent / "dados"
    caminhos = argv or [base / "extrato_exemplo.csv", base / "lancamentos_exemplo.csv"]

    try:
        extrato, internos = (ler_csv(caminho) for caminho in caminhos)
    except (OSError, ValueError) as erro:
        print(f"Não foi possível ler os arquivos. {erro}", file=sys.stderr)
        return 1
    print(relatorio(*conciliar(extrato, internos)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
