#!/bin/bash

set -e
cd "$(dirname "$0")"

# Location of MySQL
MYSQL="/c/MAMP/bin/mysql/bin/mysql.exe"

# Confirm before deleting the database
echo "Are you sure you want to delete the database?"
read -r answer

if [ "$answer" = "yes" ]; then
    "$MYSQL" --defaults-file=../config/mysql-admin.cnf < db_version_1/drop_database.sql
    echo "Drop database: complete."
else
    echo "Cancelled."
fi
