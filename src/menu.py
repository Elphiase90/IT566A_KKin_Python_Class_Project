"""Menu and user input."""

from pathlib import Path
from models import Expense
from file_storage import FileStorage
from database import DatabaseStorage
from expensetracker import ExpenseTracker


def choose_mode():
    while True:
        print("\n1. JSON file")
        print("2. MySQL database")
        print("3. Both")

        choice = input("Choose storage (or Enter for JSON): ").strip()

        if choice == "1" or choice == "":
            return "file"
        elif choice == "2":
            return "database"
        elif choice == "3":
            return "both"
        else:
            print("Invalid choice.")


def add_expense(tracker):
    try:
        date = input("Enter date (YYYY-MM-DD): ").strip()
        category = input("Enter category: ").strip()
        amount = input("Enter amount: ").strip()
        description = input("Enter description: ")

        expense = Expense(date, category, amount, description)
        results = tracker.save_expense(expense)
        saved_count = show_save_results(results)

        # Retry if only one storage method worked
        if saved_count > 0 and saved_count < len(results):
            print("Expense was only saved to one location.")
            retry = input("Retry saving? (y/n): ")

            if retry.strip().lower() == "y":
                show_save_results(tracker.save_expense(expense))

    except ValueError as error:
        print(error)


def show_save_results(results):
    saved_count = 0

    for name, success, message in results:
        if success:
            print(f"{name}: {message}")
            saved_count += 1
        else:
            print(f"{name}: Save failed: {message}")

    return saved_count


def display_expenses(expenses, warnings):
    for warning in warnings:
        print(warning)

    if not expenses:
        print("No expenses found.")
    else:
        for expense in expenses:
            print(expense)


def search_expenses(tracker):
    start = input("Start date (or Enter to skip): ").strip()
    end = input("End date (or Enter to skip): ").strip()
    category = input("Category (or Enter to skip): ").strip()

    try:
        expenses, warnings = tracker.filter_expenses(start, end, category)
        display_expenses(expenses, warnings)

    except ValueError as error:
        print(error)


def open_file(tracker):
    filename = input("Enter JSON filename: ").strip()

    if not Path(filename).is_file():
        print("File not found.")
        return

    try:
        storage = FileStorage(filename)
        storage.load()
        tracker.file_storage = storage

        if tracker.mode == "database":
            tracker.mode = "file"

        print("Expense file opened!")

    except (ValueError, OSError) as error:
        print(f"Could not open file: {error}")


def export_expenses(tracker):
    filename = input("Enter CSV filename (or press Enter): ").strip()

    if filename == "":
        filename = "expensetracker.csv"

    try:
        count = tracker.export_csv(filename)
        print(f"Exported {count} expenses to CSV.")

    except (OSError, ValueError) as error:
        print(f"Could not export expenses: {error}")


def change_storage(tracker):
    tracker.mode = choose_mode()

    if tracker.mode != "database":
        print(f"Current file: {tracker.file_storage.path}")
        filename = input("Enter new JSON filename or press Enter: ").strip()

        if filename:
            tracker.file_storage = FileStorage(filename)


def run_tracker():
    mode = choose_mode()
    filename = "expensetracker.json"

    if mode != "database":
        filename = input("Enter JSON filename (or press Enter): ").strip()

        if filename == "":
            filename = "expensetracker.json"

    tracker = ExpenseTracker(
        FileStorage(filename),
        DatabaseStorage(),
        mode
    )

    while True:
        print(f"\n--- My Expense Tracker ({tracker.mode}) ---")
        print("1. Add Expense")
        print("2. View All Expenses")
        print("3. Filter Expenses")
        print("4. Export to CSV")
        print("5. Open Another Expense File")
        print("6. Exit")
        print("7. Change Storage Method")

        choice = input("Choose an option: ").strip()

        if choice == "1":
            add_expense(tracker)

        elif choice == "2":
            expenses, warnings = tracker.view_expenses()
            display_expenses(expenses, warnings)

        elif choice == "3":
            search_expenses(tracker)

        elif choice == "4":
            export_expenses(tracker)

        elif choice == "5":
            open_file(tracker)

        elif choice == "6":
            print("Goodbye!")
            break

        elif choice == "7":
            change_storage(tracker)

        else:
            print("Invalid choice. Try again.")
