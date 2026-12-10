"""Connect to MySQL and save expenses."""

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
            settings = yaml.safe_load(file)

        database = settings["database"]

        config = {
            "host": database["host"],
            "port": database["port"],
            "user": database["user"],
            "password": database["password"],
            "database": database["database"]
        }

        port = config["port"]

        if not isinstance(port, int):
            raise ValueError("Invalid MySQL port.")

        if port < 1 or port > 65535:
            raise ValueError("Invalid MySQL port.")

        return config

    except (OSError, KeyError, TypeError, ValueError, yaml.YAMLError) as error:
        raise DatabaseError(f"Check your configuration file: {error}")


def connect():
    try:
        import mysql.connector
    except ImportError:
        raise DatabaseError("Install the required packages first.")

    config = read_config()

    try:
        connection = mysql.connector.connect(
            host=config["host"],
            port=config["port"],
            user=config["user"],
            password=config["password"],
            database=config["database"],
            connection_timeout=5
        )

        return connection

    except mysql.connector.Error as error:
        raise DatabaseError(f"MySQL connection failed: {error}")


class DatabaseStorage:

    def load(self):
        import mysql.connector

        connection = connect()
        expenses = []

        try:
            with connection.cursor() as cursor:

                # Get expenses and their category names
                cursor.execute("""
                    SELECT e.id, e.expense_date, c.name,
                           e.amount, e.description
                    FROM expenses e
                    JOIN categories c ON e.category_id = c.id
                    ORDER BY e.expense_date, e.id
                """)

                records = cursor.fetchall()

                for record in records:
                    expense = Expense(
                        record[1].isoformat(),
                        record[2],
                        record[3],
                        record[4],
                        record[0]
                    )

                    expenses.append(expense)

            return expenses

        except mysql.connector.Error as error:
            raise DatabaseError(f"Could not read expenses: {error}")

        finally:
            connection.close()

    def save(self, expense):
        import mysql.connector

        connection = connect()

        try:
            with connection.cursor() as cursor:

                # Add the category if it does not exist
                cursor.execute("""
                    INSERT INTO categories (name)
                    VALUES (%s)
                    ON DUPLICATE KEY UPDATE name = name
                """, (expense.category,))

                # Get the category ID
                cursor.execute("""
                    SELECT id FROM categories
                    WHERE name = %s
                """, (expense.category,))

                category_id = cursor.fetchone()[0]

                # Save the expense
                cursor.execute("""
                    INSERT INTO expenses
                    (id, expense_date, category_id, amount, description)
                    VALUES (%s, %s, %s, %s, %s)
                    ON DUPLICATE KEY UPDATE id = expenses.id
                """, (
                    expense.id,
                    expense.date,
                    category_id,
                    expense.amount,
                    expense.description
                ))

            connection.commit()

        except mysql.connector.Error as error:
            connection.rollback()
            raise DatabaseError(f"Could not save expense: {error}")

        finally:
            connection.close()
