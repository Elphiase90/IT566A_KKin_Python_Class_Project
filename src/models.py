"""Expense class and validation."""

from datetime import date as calendar_date
from decimal import Decimal, InvalidOperation
from uuid import uuid4, UUID


def valid_date(value):
    try:
        day = calendar_date.fromisoformat(value)
        return day.year >= 1000 and day.isoformat() == value
    except (ValueError, TypeError):
        return False


class Expense:
    def __init__(self, date, category, amount, description, expense_id=None):

        # Check the date
        if not valid_date(date):
            raise ValueError("Enter a date in YYYY-MM-DD format.")

        # Check the category
        if not isinstance(category, str):
            raise ValueError("Enter a category.")

        category = category.strip()

        if not category or len(category) > 100:
            raise ValueError("Enter a category between 1 and 100 characters.")

        # Check the description
        if not isinstance(description, str):
            raise ValueError("Description must be text.")

        # Check the amount
        try:
            amount = Decimal(str(amount))
        except InvalidOperation:
            raise ValueError("Enter a valid amount.")

        if not amount.is_finite():
            raise ValueError("Enter a valid amount.")

        if amount < 0 or amount > Decimal("9999999999.99"):
            raise ValueError("Amount is out of range.")

        if amount != round(amount, 2):
            raise ValueError("Use no more than two decimal places.")

        # Create or reuse the expense ID
        if expense_id is None:
            self.id = str(uuid4())
        else:
            self.id = str(UUID(str(expense_id)))

        self.date = date
        self.category = category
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
