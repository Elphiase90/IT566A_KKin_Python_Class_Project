import csv
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock
from tests.context import Expense, FileStorage, DatabaseError, read_config, ExpenseTracker


class TrackerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)
        self.file = FileStorage(self.folder / "expenses.json")
        # A second temporary file stands in for the database in service tests.
        self.database = FileStorage(self.folder / "database_test.json")
        self.tracker = ExpenseTracker(self.file, self.database)
        self.expense = Expense("2026-12-07", "Food", "12.50", "Lunch")

    def test_file_mode(self):
        self.assertTrue(self.tracker.save_expense(self.expense)[0][1])
        self.assertEqual(self.file.load()[0].id, self.expense.id)
        self.assertEqual(self.database.load(), [])

    def test_database_mode(self):
        self.tracker.mode = "database"
        self.tracker.save_expense(self.expense)
        self.assertEqual(len(self.database.load()), 1)
        self.assertEqual(self.file.load(), [])

    def test_both_mode_and_retry(self):
        self.tracker.mode = "both"
        self.assertTrue(all(item[1] for item in self.tracker.save_expense(self.expense)))
        self.tracker.save_expense(self.expense)
        self.assertEqual(len(self.file.load()), 1)
        self.assertEqual(len(self.database.load()), 1)
        self.assertEqual(len(self.tracker.view_expenses()[0]), 1)

    def test_partial_failure(self):
        self.tracker.mode = "both"
        self.tracker.database_storage = Mock()
        self.tracker.database_storage.save.side_effect = DatabaseError("offline")
        self.tracker.database_storage.load.side_effect = DatabaseError("offline")
        result = self.tracker.save_expense(self.expense)
        self.assertTrue(result[0][1])
        self.assertFalse(result[1][1])
        expenses, warnings = self.tracker.view_expenses()
        self.assertEqual(len(expenses), 1)
        self.assertEqual(len(warnings), 1)
        with self.assertRaises(ValueError):
            self.tracker.export_csv(self.folder / "output.csv")

    def test_filter_and_export(self):
        self.tracker.save_expense(self.expense)
        self.tracker.save_expense(Expense("2026-12-08", "Travel", 5, "Bus"))
        matches, warnings = self.tracker.filter_expenses("2026-12-07", "2026-12-07", "food")
        self.assertEqual(len(matches), 1)
        self.assertFalse(warnings)
        output = self.folder / "output.csv"
        self.assertEqual(self.tracker.export_csv(output), 2)
        with output.open(newline="") as file:
            self.assertEqual(len(list(csv.reader(file))), 3)
        with self.assertRaises(ValueError):
            self.tracker.export_csv(self.file.path)
        with self.assertRaises(ValueError):
            self.tracker.filter_expenses("2026-12-08", "2026-12-07", "")

    def test_original_json_format(self):
        record = self.expense.to_dict()
        del record["id"]
        self.file.path.write_text(json.dumps([record]), encoding="utf-8")
        old_id = self.file.load()[0].id
        self.file.save(Expense("2026-12-08", "Food", 3, "Snack"))
        self.assertEqual(self.file.load()[0].id, old_id)
        self.assertEqual(len(self.file.load()), 2)

    def test_validation(self):
        for amount in ("NaN", "Infinity", "-1", "1.234", "abc"):
            with self.assertRaises(ValueError):
                Expense("2026-12-07", "Food", amount, "Lunch")
        with self.assertRaises(ValueError):
            Expense("2026-02-30", "Food", 1, "Lunch")
        self.file.path.write_text("not json", encoding="utf-8")
        self.assertFalse(self.tracker.save_expense(self.expense)[0][1])
        self.assertEqual(self.file.path.read_text(), "not json")

    def test_yaml_config(self):
        config = read_config(Path(__file__).resolve().parent.parent / "config" / "config.example.yaml")
        self.assertEqual(config["port"], 3306)
        self.assertEqual(config["database"], "expense_tracker")


if __name__ == "__main__":
    unittest.main()
