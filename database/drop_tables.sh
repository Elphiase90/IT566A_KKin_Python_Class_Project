#!/bin/bash

set -e
cd "$(dirname "$0")"

# Location of MySQL
MYSQL="/c/MAMP/bin/mysql/bin/mysql.exe"

# Confirm before deleting the tables
echo "Delete both expense tables and all their records? Type yes to continue:"
read -r answer

if [ "$answer" = "yes" ]; then
    "$MYSQL" --defaults-file=../config/mysql-admin.cnf < db_version_1/drop_tables.sql
    echo "Drop tables: complete."
else
    echo "Cancelled."
fi
