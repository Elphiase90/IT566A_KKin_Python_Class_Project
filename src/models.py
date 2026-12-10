"""An expense and its basic validation."""
from datetime import date as calendar_date
from decimal import Decimal, InvalidOperation
from uuid import uuid4, UUID


def valid_date(value):
    try:
        parsed_date = calendar_date.fromisoformat(value)
        return parsed_date.year >= 1000 and parsed_date.isoformat() == value
    except (ValueError, TypeError):
        return False


class Expense:
    def __init__(self, date, category, amount, description, expense_id=None):
        if not valid_date(date):
            raise ValueError("Enter a date in YYYY-MM-DD format.")
        if not isinstance(category, str) or not category.strip():
            raise ValueError("Enter a category.")
        if len(category.strip()) > 100:
            raise ValueError("Category is too long.")
        if not isinstance(description, str):
            raise ValueError("Description must be text.")
        try:
            amount = Decimal(str(amount))
        except InvalidOperation:
            raise ValueError("Enter a valid amount.")
        if not amount.is_finite() or not 0 <= amount <= Decimal("9999999999.99"):
            raise ValueError("Amount must be between 0 and 9999999999.99.")
        if amount != round(amount, 2):
            raise ValueError("Use no more than two decimal places.")

        # The same ID identifies an expense in JSON and MySQL.
        self.id = str(uuid4()) if expense_id is None else str(UUID(str(expense_id)))
        self.date = date
        self.category = category.strip()
        self.amount = round(amount, 2)
        self.description = description

    def to_dict(self):
        return {
            "id": self.id,
            "date": self.date,
            "category": self.category,
            "amount": float(self.amount),
            "description": self.description
        }

    def __str__(self):
        return f"{self.date} | {self.category} | ${self.amount:.2f} | {self.description}"
