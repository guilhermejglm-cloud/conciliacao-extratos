# Conciliação de extratos com controles

[![testes](https://github.com/guilhermejglm-cloud/conciliacao-extratos/actions/workflows/testes.yml/badge.svg)](https://github.com/guilhermejglm-cloud/conciliacao-extratos/actions/workflows/testes.yml)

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
python conciliacao.py
```

Saída com os dados fictícios de `dados/`:

```text
Conciliados: 5
Pendentes no extrato (revisar): 2
Pendentes internos (revisar): 1

EXTRATO  2026-12-10     R$ 975,25  TED RECEBIDA CLIENTE C
EXTRATO  2026-12-12    -R$ 600,00  PIX ENVIADO FREELANCER
INTERNO  2026-12-15   R$ 1.800,00  Recebimento Cliente D (ainda nao caiu)
```

Para usar seus arquivos, siga o formato dos exemplos: colunas
`data,descricao,valor`, separadas por vírgula, com data `AAAA-MM-DD`. O valor
pode ser `1500.00` ou, entre aspas por causa da vírgula, `"1.500,00"`.

```bash
python conciliacao.py meu_extrato.csv meus_lancamentos.csv
```

## Testes

```bash
python -m unittest discover tests
```

## Arquitetura

```text
conciliacao.py            o programa
dados/                    exemplos fictícios
tests/                    testes automatizados
docs/                     imagem desta página
.github/workflows/        roda os testes a cada envio
```

O programa é um arquivo só, de propósito — fácil de ler, explicar e alterar:

| Função | O que faz |
| --- | --- |
| `ler_csv` | Lê o CSV, confere as colunas e aponta a linha com erro |
| `para_centavos` | Converte `1.500,00` / `1500.00` para centavos inteiros e recusa o resto |
| `conciliar` | Aplica a regra de casamento e separa pendências |
| `formatar_valor` | Escreve centavos como `R$ 1.500,00` |
| `relatorio` | Monta o resumo para revisão humana |
| `main` | Liga leitura, conciliação e relatório |

## English summary

A small, deterministic bank-reconciliation demo in Python.
It matches statement lines to internal ledger entries by exact amount
(in cents, no floats) within a 3-day window, and sends everything that
does not match to human review instead of guessing. All data here is
fictional. Inspired by a real automation that processed 30 bank
statements in 5 minutes instead of 3 hours.

## Próximos passos possíveis

- Ler OFX/CNAB além de CSV
- Sugerir pares prováveis (valor igual, data fora da janela) marcados
  como "sugestão", nunca conciliados automaticamente
- Exportar pendências para planilha de revisão

---

João Guilherme Lima Moura · Engenho — automação de processos financeiros
com IA, Python e dados, com controles e revisão humana.
Portfólio: https://engenhoestrategia.netlify.app
