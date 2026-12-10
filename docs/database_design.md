# My database design

The `expense_tracker` database has two tables. `categories.id` is an auto-increment integer primary key. `expenses.category_id` references it. The `expenses.id` is a UUID string so the same expense can be identified in JSON and MySQL. I use `DECIMAL(12,2)` for expense amounts and `DATE` for expense dates. One category can be used by many expenses. Create the categories table first; drop the expenses table first.

## How this project uses the textbook

- Chapter 9: pp. 288–299, including example 9.5. Keep the entry point in `src`, separate tests and documentation, and use a test context module to locate the source files.
- Chapter 11: example 11.1, pp. 332–334. The build script groups common install, run and test commands. I use `python -m pipenv` for Windows Git Bash, and `unittest` for the existing tests rather than adding pytest.
- Chapter 23: examples 23.1 and 23.2, pp. 657–658, show SQL scripts run by the mysql client. Section 4.1 and 4.2, pp. 674–676, place connection settings in a config directory and keep secrets out of Git. I use YAML in place of the book's JSON because the assignment specifically requires YAML.
- Chapter 24: section 1.4, pp. 721–726, identifies six independent create/drop SQL scripts. Section 1.5 and 1.6, pp. 726–728, test them directly and put them in `database/db_version_1`. Example 24.9, pp. 729–730, automates them with Bash. I use the same direct execution method but split drop and create operations to avoid deleting saved data. I omit phpMyAdmin export session boilerplate for clarity; MySQL 5.7 DDL operations are not reversible merely by wrapping them in a transaction. The separate app user receives only SELECT, INSERT and UPDATE on this database instead of global privileges. I keep a private copy of the create-user SQL to avoid committing a real password. The MAMP admin client uses a private option file because the batch SQL input is redirected.

The application itself performs SELECT and INSERT/UPDATE through MySQL Connector/Python. It does not administer database objects. `menu.py` handles the user interface, `expensetracker.py` manages the business logic, and `file_storage.py` and `database.py` handle storage. Existing unique IDs and storage validation are retained to preserve original functionality.
