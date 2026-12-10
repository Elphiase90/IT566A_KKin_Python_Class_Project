#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"

# Use the MySQL client included with MAMP on Windows.
MYSQL="${MYSQL_CLIENT:-/c/MAMP/bin/mysql/bin/mysql.exe}"
if [ ! -f ../config/mysql-admin.cnf ] || grep -q 'CHANGE_ME_ROOT_PASSWORD' ../config/mysql-admin.cnf; then
    echo "Set your MAMP root password in config/mysql-admin.cnf first."
    exit 1
fi

read -r -p "Delete both expense_tracker tables and all their records? Type yes to continue: " answer
if [ "$answer" != "yes" ]; then
    echo "Cancelled."
    exit 0
fi

"$MYSQL" --defaults-file=../config/mysql-admin.cnf < db_version_1/drop_tables.sql
echo "Drop tables: complete."
