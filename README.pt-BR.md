# Conciliação de extratos com controles

[English](README.md) · **Português**

[![testes](https://github.com/guilhermejglm-cloud/conciliacao-extratos/actions/workflows/tests.yml/badge.svg)](https://github.com/guilhermejglm-cloud/conciliacao-extratos/actions/workflows/tests.yml)

Confere o extrato do banco com os lançamentos da empresa e separa o que
casou do que precisa de revisão humana. Demonstração em Python, com dados
fictícios.

![Extrato do banco com 7 linhas e lançamentos da empresa com 6 linhas passam pela regra: mesmo valor em centavos e até 3 dias de diferença. 5 pares batem e 3 linhas vão para revisão.](docs/como-funciona.png)

## O caso real por trás

Em uma consultoria financeira, a conferência de extratos era manual:
abrir cada extrato, procurar o lançamento correspondente e marcar o que
batia. Uma automação com IA passou a processar **30 extratos de uma vez,
reduzindo o trabalho de 3 horas para 5 minutos**.

Este repositório **não é esse código** e não contém dado de cliente.
É uma versão limpa e pequena, escrita do zero com dados fictícios, para
mostrar a lógica e os controles:

- **Regra determinística, sem "achismo":** casa somente valor exato
  (comparado em centavos, nunca em float) e data a no máximo 3 dias
  corridos. Com mais de um candidato, vale o de data mais próxima.
- **Valor duvidoso é recusado:** `1.500` pode ser mil e quinhentos ou um e
  meio, então o programa para e diz em que linha está.
- **Cada lançamento interno é usado uma única vez** — duplicidade não
  concilia duas vezes.
- **O que não casa não é forçado:** vai para uma lista de pendências,
  para revisão humana. Automação boa sabe parar.
- **Testes automatizados** cobrem a conversão de valores, a janela de
  datas, valor divergente, duplicidade e arquivos com erro. Rodam sozinhos
  no GitHub a cada envio.

## Como rodar

Requer Python 3.10+. Sem dependências externas.

```bash
python reconcile.py
```

O código e as mensagens estão em inglês. Saída com os dados fictícios de `data/`:

```text
Matched: 5
Unmatched in the statement (review): 2
Unmatched in the records (review): 1

STATEMENT  2026-12-10     R$ 975,25  WIRE RECEIVED CLIENT C
STATEMENT  2026-12-12    -R$ 600,00  PIX SENT FREELANCER
RECORD     2026-12-15   R$ 1.800,00  Payment from Client D (not received yet)
```

Para usar seus arquivos, siga o formato dos exemplos: colunas
`date,description,amount`, separadas por vírgula, com data `AAAA-MM-DD`. O valor
pode ser `1500.00` ou, entre aspas por causa da vírgula, `"1.500,00"`.

```bash
python reconcile.py meu_extrato.csv meus_lancamentos.csv
```

## Testes

```bash
python -m unittest discover tests
```

## Arquitetura

```text
reconcile.py              o programa
data/                     exemplos fictícios
tests/                    testes automatizados
docs/                     imagens das páginas
.github/workflows/        roda os testes a cada envio
```

O programa é um arquivo só, de propósito — fácil de ler, explicar e alterar:

| Função | O que faz |
| --- | --- |
| `read_csv` | Lê o CSV, confere as colunas e aponta a linha com erro |
| `to_cents` | Converte `1.500,00` / `1500.00` para centavos inteiros e recusa o resto |
| `reconcile` | Aplica a regra de casamento e separa pendências |
| `format_amount` | Escreve centavos como `R$ 1.500,00` |
| `build_report` | Monta o resumo para revisão humana |
| `main` | Liga leitura, conciliação e relatório |

## Próximos passos possíveis

- Ler OFX/CNAB além de CSV
- Sugerir pares prováveis (valor igual, data fora da janela) marcados
  como "sugestão", nunca conciliados automaticamente
- Exportar pendências para planilha de revisão

---

João Guilherme Lima Moura · Engenho — automação de processos financeiros
com IA, Python e dados, com controles e revisão humana.
Portfólio: https://engenhoestrategia.netlify.app
