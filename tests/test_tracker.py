"""Test my Expense Tracker."""

import csv
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock
from tests.context import Expense, FileStorage, DatabaseError, read_config, ExpenseTracker


class TrackerTests(unittest.TestCase):

    def setUp(self):
        # Create temporary files for testing
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)

        self.folder = Path(self.temp.name)
        self.file = FileStorage(self.folder / "expenses.json")
        self.database = FileStorage(self.folder / "database_test.json")

        self.tracker = ExpenseTracker(self.file, self.database)
        self.expense = Expense("2026-12-07", "Food", "12.50", "Lunch")

    def test_file_mode(self):
        result = self.tracker.save_expense(self.expense)
        expenses = self.file.load()

        self.assertTrue(result[0][1])
        self.assertEqual(expenses[0].id, self.expense.id)
        self.assertEqual(len(self.database.load()), 0)

    def test_database_mode(self):
        self.tracker.mode = "database"
        self.tracker.save_expense(self.expense)

        self.assertEqual(len(self.database.load()), 1)
        self.assertEqual(len(self.file.load()), 0)

    def test_both_mode_and_retry(self):
        self.tracker.mode = "both"
        result = self.tracker.save_expense(self.expense)

        self.assertTrue(result[0][1])
        self.assertTrue(result[1][1])

        # Make sure the same expense is not saved twice
        self.tracker.save_expense(self.expense)

        self.assertEqual(len(self.file.load()), 1)
        self.assertEqual(len(self.database.load()), 1)

        expenses, warnings = self.tracker.view_expenses()
        self.assertEqual(len(expenses), 1)

    def test_partial_failure(self):
        self.tracker.mode = "both"

        # Simulate a database connection error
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

        expense = Expense("2026-12-08", "Travel", 5, "Bus")
        self.tracker.save_expense(expense)

        matches, warnings = self.tracker.filter_expenses(
            "2026-12-07", "2026-12-07", "food"
        )

        self.assertEqual(len(matches), 1)
        self.assertEqual(len(warnings), 0)

        # Test CSV export
        output = self.folder / "output.csv"
        count = self.tracker.export_csv(output)

        self.assertEqual(count, 2)

        with output.open(newline="") as file:
            rows = list(csv.reader(file))
            self.assertEqual(len(rows), 3)

        # Make sure JSON files cannot be overwritten by CSV
        with self.assertRaises(ValueError):
            self.tracker.export_csv(self.file.path)

        # Test an invalid date range
        with self.assertRaises(ValueError):
            self.tracker.filter_expenses(
                "2026-12-08", "2026-12-07", ""
            )

    def test_original_json_format(self):
        # Test older expenses without an ID
        record = self.expense.to_dict()
        del record["id"]

        with self.file.path.open("w", encoding="utf-8") as file:
            json.dump([record], file)

        expenses = self.file.load()
        old_id = expenses[0].id

        expense = Expense("2026-12-08", "Food", 3, "Snack")
        self.file.save(expense)

        expenses = self.file.load()

        self.assertEqual(expenses[0].id, old_id)
        self.assertEqual(len(expenses), 2)

    def test_validation(self):
        # Test invalid amounts
        amounts = ["NaN", "Infinity", "-1", "1.234", "abc"]

        for amount in amounts:
            with self.assertRaises(ValueError):
                Expense("2026-12-07", "Food", amount, "Lunch")

        # Test an invalid date
        with self.assertRaises(ValueError):
            Expense("2026-02-30", "Food", 1, "Lunch")

        # Test an invalid JSON file
        self.file.path.write_text("not json", encoding="utf-8")

        result = self.tracker.save_expense(self.expense)

        self.assertFalse(result[0][1])
        self.assertEqual(self.file.path.read_text(), "not json")

    def test_yaml_config(self):
        root = Path(__file__).resolve().parent.parent
        path = root / "config" / "config.example.yaml"

        config = read_config(path)

        self.assertEqual(config["port"], 3306)
        self.assertEqual(config["database"], "expense_tracker")


if __name__ == "__main__":
    unittest.main()
