# Conciliação de extratos com controles

Demonstração em Python de conciliação bancária: cruza o extrato do banco
com os lançamentos internos da empresa e separa o que casou do que precisa
de revisão humana.

> **EN summary:** A small, deterministic bank-reconciliation demo in Python.
> It matches statement lines to internal ledger entries by exact amount
> (in cents, no floats) within a 3-day window, and sends everything that
> does not match to human review instead of guessing. All data here is
> fictional. Inspired by a real automation that processed 30 bank
> statements in 5 minutes instead of 3 hours.

## O caso real por trás

Em uma consultoria financeira, a conferência de extratos era manual:
abrir cada extrato, procurar o lançamento correspondente e marcar o que
batia. Uma automação com IA passou a processar **30 extratos de uma vez,
reduzindo o trabalho de 3 horas para 5 minutos**.

Este repositório **não é esse código** e não contém dado de cliente.
É uma versão limpa e pequena, escrita do zero com dados fictícios, para
mostrar a lógica e os controles:

- **Regra determinística, sem "achismo":** casa somente valor exato
  (comparado em centavos, nunca em float) e data a no máximo 3 dias.
- **Cada lançamento interno é usado uma única vez** — duplicidade não
  concilia duas vezes.
- **O que não casa não é forçado:** vai para uma lista de pendências,
  para revisão humana. Automação boa sabe parar.
- **Testes automatizados** cobrem a conversão de valores, a janela de
  datas, valor divergente e duplicidade.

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
```

Para usar seus arquivos (mesmo formato: `data,descricao,valor`):

```bash
python conciliacao.py meu_extrato.csv meus_lancamentos.csv
```

## Testes

```bash
python -m unittest discover tests
```

## Arquitetura

Um arquivo só, de propósito — fácil de ler, explicar e alterar:

| Função | O que faz |
| --- | --- |
| `ler_csv` | Lê o CSV e normaliza data e valor |
| `para_centavos` | Converte `1.500,00` / `1500.00` para centavos inteiros |
| `conciliar` | Aplica a regra de casamento e separa pendências |
| `relatorio` | Monta o resumo para revisão humana |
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
