# Final Project: My Expense Tracker

This program lets me save expenses to a JSON file, a MySQL database, or both. I can add, view, filter, and export expenses and open different JSON files.

## Project folders

- `src/`: main program, menu, expense class, business logic and storage classes.
- `config/`: example application and MySQL client configuration files.
- `database/db_version_1/`: six SQL scripts, one for each create or drop operation.
- `database/`: Bash scripts that run the SQL files with the MySQL client.
- `tests/`: unit tests and the context module for importing source files.
- `docs/`: database design notes and textbook references.

## First-time setup (Windows and Git Bash)

1. Start MAMP. My local setup uses MySQL on port 3306 and the client at `C:/MAMP/bin/mysql/bin/mysql.exe`. If your MAMP port is different, update both local configuration files. If the client is installed elsewhere, set `MYSQL_CLIENT` to its path in Git Bash (for example, `export MYSQL_CLIENT=/c/MAMP/bin/mysql/bin/mysql.exe`).
2. From the project folder, install Pipenv if needed and run the build script:

   ```bash
   python -m pip install --user pipenv
   bash build.sh install
   ```

   This creates `.venv`, installs dependencies, creates `Pipfile.lock` and copies example files to local files if they do not already exist. Do not commit `.venv` or the local credential files.
3. Edit the local admin configuration:

   ```bash
   notepad config/mysql-admin.cnf
   ```

   Replace `PASSWORD` with the working MAMP root password. The admin account runs setup scripts, not the application. The password is not passed on the command line. Keep this file private and restrict access to your Windows user. Use the same MAMP host and port in both configs.
4. Choose a new strong password for the local `root` database user. 
   ```bash
   notepad database/db_version_1/create_user.local.sql
   notepad config/config.yaml
   ```

   Replace `PASSWORD` with the same new password in both files. Leave the username as `root` and database as `expense_tracker`. The local SQL file is a private copy of the tracked `create_user.sql` template; do not put real passwords in the tracked template. Both private files are ignored by Git.
5. Run the database setup:

   ```bash
   bash build.sh create
   ```

   This runs create database, create tables, and create user in that order. It does not drop the existing database, tables, or account. If the application user already exists, `CREATE USER IF NOT EXISTS` leaves its password unchanged. Use the existing account password or deliberately drop and recreate only that account if needed. The existing `expense_tracker` schema from the earlier project is compatible; no data migration is needed. A different schema should be checked before using these scripts.
6. Run the application:

   ```bash
   bash build.sh run
   ```


## Database scripts

Each Bash script runs its corresponding SQL file directly using MySQL's input redirection (`<`). No Python script creates or drops the database, tables or user.

| Bash command (from project root) | SQL file in database/db_version_1 |
| --- | --- |
| `bash database/create_database.sh` | create_database.sql |
| `bash database/create_tables.sh` | create_tables.sql |
| `bash database/create_user.sh` | create_user.local.sql (private copy of create_user.sql) |
| `bash database/drop_tables.sh` | drop_tables.sql |
| `bash database/drop_user.sh` | drop_user.sql |
| `bash database/drop_database.sh` | drop_database.sql |

Run create scripts in the order database, tables, user. The drop scripts are independent and ask you to type `yes`. Dropping tables or the database deletes saved MySQL expenses; dropping the user removes the application login, not the expense records. Do not run drop scripts against data you need. Back up your data first. The `initialize_database.sh` script runs only the three create scripts, unlike the destructive reset example in the book.

If you want to run one SQL file manually using the MAMP client from the project root:

```bash
"/c/MAMP/bin/mysql/bin/mysql.exe" --defaults-file=config/mysql-admin.cnf < database/db_version_1/create_database.sql
```

The MySQL admin configuration file supplies the host, port, user and password. Do not publish it. If MAMP reports a grant-table/system-table error during create_user, consult the MAMP/MySQL documentation and back up before performing any upgrade; do not delete the MySQL data directory.

## Test my application

```bash
bash build.sh test
bash build.sh run
