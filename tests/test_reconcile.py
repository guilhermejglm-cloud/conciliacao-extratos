import contextlib
import io
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from reconcile import format_amount, main, read_csv, reconcile, to_cents


def item(day, cents, description="test"):
    return {"date": date(2026, 12, day), "description": description,
            "amount_cents": cents}


class TestToCents(unittest.TestCase):
    def test_decimal_point(self):
        self.assertEqual(to_cents("1500.00"), 150000)

    def test_decimal_comma_and_thousands(self):
        self.assertEqual(to_cents("1.500,00"), 150000)

    def test_negative(self):
        self.assertEqual(to_cents("-35,90"), -3590)
        self.assertEqual(to_cents("-0.50"), -50)

    def test_ambiguous_format_is_refused(self):
        for text in ("1.500", "1,500.00", "10.999", "10,5", "", "abc", "--5"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                to_cents(text)


class TestFormatAmount(unittest.TestCase):
    def test_brazilian_format(self):
        self.assertEqual(format_amount(123456789), "R$ 1.234.567,89")
        self.assertEqual(format_amount(-5), "-R$ 0,05")


class TestReadCsv(unittest.TestCase):
    def read(self, text, encoding="utf-8"):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "test.csv"
            path.write_text(text, encoding=encoding)
            return read_csv(path)

    def test_csv_saved_by_excel(self):
        entries = self.read("date,description,amount\n2026-12-01,A,10.00\n", "utf-8-sig")
        self.assertEqual(entries, [item(1, 1000, "A")])

    def test_error_names_the_line(self):
        with self.assertRaisesRegex(ValueError, "line 3"):
            self.read("date,description,amount\n2026-12-01,A,10.00\n2026-12-02,B,1.500\n")

    def test_missing_column(self):
        with self.assertRaisesRegex(ValueError, "missing columns amount"):
            self.read("date,description\n2026-12-01,A\n")


class TestReconcile(unittest.TestCase):
    def test_matches_amount_and_date(self):
        matched, left_statement, left_records = reconcile([item(1, 10000)], [item(2, 10000)])
        self.assertEqual(len(matched), 1)
        self.assertEqual(left_statement, [])
        self.assertEqual(left_records, [])

    def test_different_amount_does_not_match(self):
        matched, left_statement, left_records = reconcile([item(1, 10000)], [item(1, 9999)])
        self.assertEqual(matched, [])
        self.assertEqual(len(left_statement), 1)
        self.assertEqual(len(left_records), 1)

    def test_outside_the_window_does_not_match(self):
        matched, _, _ = reconcile([item(1, 10000)], [item(10, 10000)])
        self.assertEqual(matched, [])

    def test_window_limit(self):
        self.assertEqual(len(reconcile([item(1, 100)], [item(4, 100)])[0]), 1)
        self.assertEqual(len(reconcile([item(1, 100)], [item(5, 100)])[0]), 0)

    def test_prefers_the_closest_date(self):
        far, near = item(2, 100, "far"), item(5, 100, "near")
        matched, _, left_records = reconcile([item(5, 100)], [far, near])
        self.assertEqual(matched[0][1], near)
        self.assertEqual(left_records, [far])

    def test_file_order_does_not_change_the_result(self):
        statement = [item(2, 100, "x"), item(5, 100, "y")]
        records = [item(4, 100, "a"), item(8, 100, "b")]
        original_order = reconcile(statement, records)[0]
        reversed_order = reconcile(statement[::-1], records[::-1])[0]
        self.assertEqual(original_order, reversed_order)

    def test_record_is_not_used_twice(self):
        statement = [item(1, 5000), item(1, 5000)]
        matched, left_statement, _ = reconcile(statement, [item(1, 5000)])
        self.assertEqual(len(matched), 1)
        self.assertEqual(len(left_statement), 1)


class TestMain(unittest.TestCase):
    def run_main(self, argv):
        output, errors = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(errors):
            code = main(argv)
        return code, output.getvalue(), errors.getvalue()

    def test_sample_data(self):
        code, output, _ = self.run_main([])
        self.assertEqual(code, 0)
        self.assertIn("Matched: 5", output)
        self.assertIn("R$ 1.800,00", output)

    def test_single_file_is_not_mixed_with_the_sample(self):
        self.assertEqual(self.run_main(["statement.csv"])[0], 2)

    def test_missing_file(self):
        code, _, errors = self.run_main(["does_not_exist.csv", "does_not_exist.csv"])
        self.assertEqual(code, 1)
        self.assertIn("Could not read", errors)


if __name__ == "__main__":
    unittest.main()
