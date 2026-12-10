"""MySQL data access layer and YAML connection settings."""
from pathlib import Path
from models import Expense

ROOT = Path(__file__).resolve().parent.parent


class DatabaseError(Exception):
    pass


def read_config(path=None):
    import yaml

    if path is None:
        path = ROOT / "config" / "config.yaml"
    try:
        with open(path, encoding="utf-8") as file:
            settings = yaml.safe_load(file)["database"]
        # Read only the settings needed to connect to MySQL.
        config = {
            "host": settings["host"],
            "port": settings["port"],
            "user": settings["user"],
            "password": settings["password"],
            "database": settings["database"]
        }
        if not isinstance(config["port"], int) or not 1 <= config["port"] <= 65535:
            raise ValueError("Invalid MySQL port.")
        return config
    except (OSError, KeyError, TypeError, ValueError, yaml.YAMLError) as error:
        raise DatabaseError(f"Check config/config.yaml: {error}") from error


def connect():
    try:
        import mysql.connector
    except ImportError as error:
        raise DatabaseError("Install dependencies with bash build.sh install.") from error

    config = read_config()
    try:
        return mysql.connector.connect(**config, connection_timeout=5)
    except mysql.connector.Error as error:
        raise DatabaseError(f"MySQL connection failed: {error}") from error


class DatabaseStorage:
    def load(self):
        connection = connect()
        import mysql.connector
        try:
            with connection.cursor() as cursor:
                cursor.execute("""
                    SELECT e.id, e.expense_date, c.name, e.amount, e.description
                    FROM expenses e JOIN categories c ON e.category_id = c.id
                    ORDER BY e.expense_date, e.id
                """)
                expenses = []
                for expense_id, day, category, amount, description in cursor.fetchall():
                    expense = Expense(day.isoformat(), category, amount, description, expense_id)
                    expenses.append(expense)
                return expenses
        except mysql.connector.Error as error:
            raise DatabaseError(f"Could not read expenses: {error}") from error
        finally:
            connection.close()

    def save(self, expense):
        connection = connect()
        import mysql.connector
        try:
            with connection.cursor() as cursor:
                # Reuse an existing category instead of creating duplicates.
                cursor.execute("""INSERT INTO categories (name) VALUES (%s)
                    ON DUPLICATE KEY UPDATE name = name""", (expense.category,))
                cursor.execute("SELECT id FROM categories WHERE name = %s",
                               (expense.category,))
                category_id = cursor.fetchone()[0]
                cursor.execute("""INSERT INTO expenses
                    (id, expense_date, category_id, amount, description)
                    VALUES (%s, %s, %s, %s, %s)
                    ON DUPLICATE KEY UPDATE id = expenses.id""",
                    (expense.id, expense.date, category_id, expense.amount, expense.description))
            connection.commit()
        except mysql.connector.Error as error:
            connection.rollback()
            raise DatabaseError(f"Could not save expense: {error}") from error
        finally:
            connection.close()
