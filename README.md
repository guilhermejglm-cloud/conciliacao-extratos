# Bank reconciliation with controls

**English** · [Português](README.pt-BR.md)

[![tests](https://github.com/guilhermejglm-cloud/conciliacao-extratos/actions/workflows/tests.yml/badge.svg)](https://github.com/guilhermejglm-cloud/conciliacao-extratos/actions/workflows/tests.yml)

Checks a bank statement against a company's own records and separates what
matched from what a person needs to review. Python demo with fictional data.

![A bank statement with 7 lines and company records with 6 lines go through one rule: same amount in cents, up to 3 days apart. 5 pairs match and 3 lines go to review.](docs/how-it-works.png)

## The real case behind it

At a financial consulting firm, statements were checked by hand: open each
one, find the matching record, tick it off. An AI-assisted automation came to
process **30 statements at once, cutting the work from 3 hours to 5 minutes**.

This repository is **not that code** and holds no client data. It is a small,
clean version written from scratch with fictional data, to show the logic and
the controls:

- **A fixed rule, no guessing.** It matches only the exact amount (compared in
  cents, never as a float) within 3 calendar days. If several records qualify,
  the closest date wins.
- **Ambiguous amounts are refused.** `1.500` can mean one thousand five hundred
  or one and a half, so the program stops and names the line.
- **Each record is used once.** A duplicate cannot be matched twice.
- **Leftovers are never forced.** They go to a list for human review.
- **Automated tests** cover amount parsing, the date window, mismatched
  amounts, duplicates and broken files. They run on GitHub at every push.

## Run it

Needs Python 3.10+ and nothing else.

```bash
python reconcile.py
```

With the data in `data/` it prints:

```text
Matched: 5
Unmatched in the statement (review): 2
Unmatched in the records (review): 1

STATEMENT  2026-12-10     R$ 975,25  WIRE RECEIVED CLIENT C
STATEMENT  2026-12-12    -R$ 600,00  PIX SENT FREELANCER
RECORD     2026-12-15   R$ 1.800,00  Payment from Client D (not received yet)
```

Five pairs matched. Two statement lines and one company record still need
review. Amounts appear in Brazilian format (`R$ 1.800,00` is 1,800 reais), and
PIX is Brazil's instant payment system.

To use your own files, keep the header `date,description,amount`, separated
by commas, with dates as `YYYY-MM-DD`. Amounts can be `1500.00` or, in quotes because of the comma, `"1.500,00"`.

```bash
python reconcile.py my_statement.csv my_records.csv
```

## Tests

```bash
python -m unittest discover tests
```

## Structure

```text
reconcile.py              the program
data/                     fictional samples
tests/                    automated tests
docs/                     images for these pages
.github/workflows/        runs the tests at every push
```

The program is a single file on purpose: easy to read, explain and change.

| Function | What it does |
| --- | --- |
| `read_csv` | Reads the CSV, checks the columns and points to the line with an error |
| `to_cents` | Turns `1.500,00` or `1500.00` into whole cents and refuses anything else |
| `reconcile` | Applies the matching rule and separates the leftovers |
| `format_amount` | Writes cents as `R$ 1.500,00` |
| `build_report` | Builds the summary for human review |
| `main` | Connects reading, matching and reporting |

## Possible next steps

- Read OFX and CNAB (Brazilian bank format) as well as CSV
- Suggest likely pairs (same amount, date outside the window), marked as
  suggestions and never matched automatically
- Export the review list to a spreadsheet

---

João Guilherme Lima Moura · Engenho. Financial process automation with AI,
Python and data, with controls and human review.
Portfolio (in Portuguese): https://engenhoestrategia.netlify.app
