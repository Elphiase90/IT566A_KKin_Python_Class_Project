"""Save and open my JSON expense files."""
import json
from pathlib import Path
from tempfile import NamedTemporaryFile
from uuid import uuid5, NAMESPACE_URL
from models import Expense


class FileStorage:
    def __init__(self, filename):
        self.path = Path(filename)

    def load(self):
        try:
            with self.path.open(encoding="utf-8") as file:
                records = json.load(file)
        except FileNotFoundError:
            return []

        if not isinstance(records, list):
            raise ValueError("The JSON file must contain a list of expenses.")

        expenses = []
        for index, record in enumerate(records):
            if not isinstance(record, dict):
                raise ValueError("Invalid expense record.")
            try:
                expense_id = record.get("id")
                # Give older expense records an ID that stays the same when loaded.
                if not expense_id:
                    old_record = f"{self.path.resolve()}:{index}:{json.dumps(record, sort_keys=True)}"
                    expense_id = str(uuid5(NAMESPACE_URL, old_record))
                expense = Expense(record["date"], record["category"],
                                  record["amount"], record["description"], expense_id)
                expenses.append(expense)
            except (KeyError, ValueError, TypeError) as error:
                raise ValueError(f"Invalid record {index + 1}: {error}") from error
        return expenses

    def save(self, expense):
        expenses = self.load()
        for item in expenses:
            if item.id == expense.id:
                return
        expenses.append(expense)
        records = []
        for item in expenses:
            records.append(item.to_dict())

        # Write a temporary file first to protect the original if saving fails.
        temporary_path = None
        try:
            with NamedTemporaryFile(mode="w", encoding="utf-8",
                                    dir=self.path.parent, delete=False) as file:
                temporary_path = Path(file.name)
                json.dump(records, file, indent=4)
            temporary_path.replace(self.path)
        finally:
            if temporary_path is not None and temporary_path.exists():
                temporary_path.unlink()
