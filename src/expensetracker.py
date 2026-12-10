"""Business logic for the expense tracker."""
import csv
from pathlib import Path
from models import valid_date
from database import DatabaseError


class ExpenseTracker:
    def __init__(self, file_storage, database_storage, mode="file"):
        self.file_storage = file_storage
        self.database_storage = database_storage
        self.mode = mode

    def stores(self):
        stores = []
        if self.mode in ("file", "both"):
            stores.append(("JSON file", self.file_storage))
        if self.mode in ("database", "both"):
            stores.append(("MySQL database", self.database_storage))
        return stores

    def save_expense(self, expense):
        results = []
        # Report each destination separately; a failure is never called a success.
        for name, storage in self.stores():
            try:
                storage.save(expense)
                results.append((name, True, "Saved successfully."))
            except (OSError, ValueError, DatabaseError, ImportError) as error:
                results.append((name, False, str(error)))
        return results

    def view_expenses(self):
        expenses = {}
        warnings = []
        for name, storage in self.stores():
            try:
                for expense in storage.load():
                    # An expense saved in both destinations is displayed only once.
                    if expense.id not in expenses:
                        expenses[expense.id] = expense
            except (OSError, ValueError, DatabaseError, ImportError) as error:
                warnings.append(f"Could not read {name}: {error}")
        return list(expenses.values()), warnings

    def filter_expenses(self, start, end, category):
        for value in (start, end):
            if value and not valid_date(value):
                raise ValueError("Invalid date. Use YYYY-MM-DD.")
        if start and end and start > end:
            raise ValueError("Start date cannot be after end date.")
        expenses, warnings = self.view_expenses()
        matches = []
        for expense in expenses:
            if start and expense.date < start:
                continue
            if end and expense.date > end:
                continue
            if category and expense.category.casefold() != category.casefold():
                continue
            matches.append(expense)
        return matches, warnings

    def export_csv(self, filename):
        if Path(filename).resolve() == self.file_storage.path.resolve():
            raise ValueError("Choose a different filename from your JSON file.")
        expenses, warnings = self.view_expenses()
        if warnings:
            raise ValueError("Export cancelled to avoid an incomplete CSV: " + "; ".join(warnings))
        with open(filename, "w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(["Date", "Category", "Amount", "Description"])
            for expense in expenses:
                writer.writerow([expense.date, expense.category, expense.amount, expense.description])
        return len(expenses)
