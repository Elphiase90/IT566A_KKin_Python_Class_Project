"""Save and open my JSON expense files."""

import json
from pathlib import Path
from uuid import uuid5, NAMESPACE_URL
from models import Expense


class FileStorage:
    def __init__(self, filename):
        self.path = Path(filename)

    def load(self):
        # Open the expense file
        if not self.path.exists():
            return []

        with self.path.open(encoding="utf-8") as file:
            records = json.load(file)

        if not isinstance(records, list):
            raise ValueError("Invalid expense file.")

        expenses = []

        for index, record in enumerate(records):
            if not isinstance(record, dict):
                raise ValueError("Invalid expense record.")

            try:
                expense_id = record.get("id")

                # Add an ID to older expenses
                if not expense_id:
                    old_record = f"{self.path.resolve()}:{index}:{json.dumps(record, sort_keys=True)}"
                    expense_id = str(uuid5(NAMESPACE_URL, old_record))

                expense = Expense(
                    record["date"],
                    record["category"],
                    record["amount"],
                    record["description"],
                    expense_id
                )

                expenses.append(expense)

            except (KeyError, ValueError, TypeError):
                raise ValueError("Invalid expense record.")

        return expenses

    def save(self, expense):
        expenses = self.load()

        # Check for duplicate expenses
        for item in expenses:
            if item.id == expense.id:
                return

        expenses.append(expense)

        records = []
        for item in expenses:
            records.append(item.to_dict())

        # Save to a temporary file first
        temp_file = self.path.with_name(self.path.name + ".tmp")

        with temp_file.open("w", encoding="utf-8") as file:
            json.dump(records, file, indent=4)

        temp_file.replace(self.path)
