"""Presentation layer: menu and user input."""
from pathlib import Path
from models import Expense
from file_storage import FileStorage
from database import DatabaseStorage
from expensetracker import ExpenseTracker


def choose_mode():
    while True:
        print("\n1. JSON file\n2. MySQL database\n3. Both")
        choice = input("Choose storage (or Enter for JSON): ").strip()
        if choice in ("", "1"):
            return "file"
        if choice == "2":
            return "database"
        if choice == "3":
            return "both"
        print("Invalid choice.")


def add_expense(tracker):
    try:
        date = input("Enter date (YYYY-MM-DD): ").strip()
        category = input("Enter category: ").strip()
        amount = input("Enter amount: ").strip()
        description = input("Enter description: ")
        expense = Expense(date, category, amount, description)
        results = tracker.save_expense(expense)
        show_save_results(results)

        saved_count = 0
        for name, success, message in results:
            if success:
                saved_count += 1
        if 0 < saved_count < len(results):
            print("Partial save: only one destination succeeded.")
            if input("Retry saving? (y/n): ").strip().lower() == "y":
                show_save_results(tracker.save_expense(expense))
    except ValueError as error:
        print(error)


def show_save_results(results):
    for name, success, message in results:
        if success:
            print(f"{name}: {message}")
        else:
            print(f"{name}: Save failed: {message}")


def display_expenses(expenses, warnings):
    for warning in warnings:
        print(warning)
    if not expenses:
        print("No expenses found in the available storage.")
    for expense in expenses:
        print(expense)


def search_expenses(tracker):
    start = input("Start date (YYYY-MM-DD, or Enter to skip): ").strip()
    end = input("End date (YYYY-MM-DD, or Enter to skip): ").strip()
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
    storage = FileStorage(filename)
    try:
        storage.load()
        tracker.file_storage = storage
        if tracker.mode == "database":
            tracker.mode = "file"
        print("Expense file opened!")
    except (ValueError, OSError) as error:
        print(f"Could not open file: {error}")


def run_tracker():
    mode = choose_mode()
    filename = "expensetracker.json"
    if mode != "database":
        filename = input("Enter JSON filename (or press Enter): ").strip() or filename
    tracker = ExpenseTracker(FileStorage(filename), DatabaseStorage(), mode)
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
            filename = input("Enter CSV filename (or press Enter): ").strip() or "expensetracker.csv"
            try:
                count = tracker.export_csv(filename)
                print(f"Exported {count} expenses to CSV successfully!")
            except (OSError, ValueError) as error:
                print(f"Could not export expenses: {error}")
        elif choice == "5":
            open_file(tracker)
        elif choice == "6":
            print("Goodbye!")
            break
        elif choice == "7":
            tracker.mode = choose_mode()
            if tracker.mode != "database":
                filename = input(f"JSON filename (Enter to keep {tracker.file_storage.path}): ").strip()
                if filename:
                    tracker.file_storage = FileStorage(filename)
        else:
            print("Invalid choice. Try again.")
