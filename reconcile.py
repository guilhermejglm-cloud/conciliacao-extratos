"""Simple bank reconciliation: statement vs. company records.

Demo with fictional data, inspired by a real finance automation case
(30 statements processed, from 3 hours down to 5 minutes). This is not the
original code and it contains no client data.

The core rule is deterministic: a statement line matches a company record when
the amount is exactly the same (in cents) and the dates are at most 3 calendar
days apart. If there is more than one candidate, the closest date wins. Nothing
is guessed: whatever does not match goes to human review.
"""

import csv
import re
import sys
from datetime import date
from pathlib import Path

COLUMNS = ("date", "description", "amount")

# Only two amount formats are accepted. Anything else is refused, never guessed.
BR_AMOUNT = re.compile(r"-?(\d+|\d{1,3}(\.\d{3})+),\d{2}")  # 1.500,00 or 1500,00
DOT_AMOUNT = re.compile(r"-?\d+(\.\d{2})?")  # 1500.00 or 1500


def read_csv(path):
    """Read a CSV with date, description and amount columns into a list of dicts.

    A line with an invalid date or amount stops the reading and is reported.
    """
    entries = []
    # utf-8-sig also accepts CSV files saved by Excel, which start with a BOM.
    with open(path, newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        missing = [c for c in COLUMNS if c not in (reader.fieldnames or [])]
        if missing:
            raise ValueError(f"{path}: missing columns {', '.join(missing)}")
        for row in reader:
            try:
                entries.append(
                    {
                        "date": date.fromisoformat((row["date"] or "").strip()),
                        "description": (row["description"] or "").strip(),
                        "amount_cents": to_cents(row["amount"] or ""),
                    }
                )
            except ValueError as error:
                raise ValueError(f"{path}, line {reader.line_num}: {error}") from error
    return entries


def to_cents(amount_text):
    """Convert '1.500,00' or '1500.00' to whole cents (no floats).

    An ambiguous format such as '1.500' (one thousand five hundred, or one and
    a half?) raises an error.
    """
    text = amount_text.strip()
    if BR_AMOUNT.fullmatch(text):
        text = text.replace(".", "").replace(",", ".")
    elif not DOT_AMOUNT.fullmatch(text):
        raise ValueError(f"amount format not accepted: {amount_text!r}")
    sign = -1 if text.startswith("-") else 1
    whole, _, cents = text.lstrip("-").partition(".")
    return sign * (int(whole) * 100 + int(cents or 0))


def reconcile(statement, records, window_days=3):
    """Match statement lines to company records. Each item is used at most once.

    Pairs with the closest dates are settled first, so the result does not
    depend on which candidate appears first in the file.
    Returns (matched, unmatched_statement, unmatched_records).
    """
    candidates = []
    for s, line in enumerate(statement):
        for r, record in enumerate(records):
            distance = abs((record["date"] - line["date"]).days)
            same_amount = record["amount_cents"] == line["amount_cents"]
            if same_amount and distance <= window_days:
                candidates.append((distance, s, r))

    record_for_line = {}
    used_records = set()
    for _, s, r in sorted(candidates):
        if s not in record_for_line and r not in used_records:
            record_for_line[s] = r
            used_records.add(r)

    matched = [(statement[s], records[r]) for s, r in sorted(record_for_line.items())]
    unmatched_statement = [x for s, x in enumerate(statement) if s not in record_for_line]
    unmatched_records = [x for r, x in enumerate(records) if r not in used_records]
    return matched, unmatched_statement, unmatched_records


def format_amount(cents):
    """Write cents in Brazilian format: 150000 becomes 'R$ 1.500,00'."""
    sign = "-" if cents < 0 else ""
    reais, remainder = divmod(abs(cents), 100)
    thousands = f"{reais:,}".replace(",", ".")
    return f"{sign}R$ {thousands},{remainder:02d}"


def build_report(matched, unmatched_statement, unmatched_records):
    """Build the summary and the list of items for human review."""
    lines = [
        f"Matched: {len(matched)}",
        f"Unmatched in the statement (review): {len(unmatched_statement)}",
        f"Unmatched in the records (review): {len(unmatched_records)}",
        "",
    ]
    for item in unmatched_statement:
        lines.append(
            f"STATEMENT  {item['date']}  {format_amount(item['amount_cents']):>12}  {item['description']}"
        )
    for item in unmatched_records:
        lines.append(
            f"RECORD     {item['date']}  {format_amount(item['amount_cents']):>12}  {item['description']}"
        )
    if not unmatched_statement and not unmatched_records:
        lines.append("Everything matched. Nothing to review.")
    return "\n".join(lines)


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) not in (0, 2):
        print("Usage: python reconcile.py [statement.csv records.csv]", file=sys.stderr)
        return 2
    base = Path(__file__).parent / "data"
    paths = argv or [base / "statement_sample.csv", base / "records_sample.csv"]

    try:
        statement, records = (read_csv(path) for path in paths)
    except (OSError, ValueError) as error:
        print(f"Could not read the files. {error}", file=sys.stderr)
        return 1
    print(build_report(*reconcile(statement, records)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
