#!/bin/bash

set -e
cd "$(dirname "$0")"

# Location of MySQL
MYSQL="/c/MAMP/bin/mysql/bin/mysql.exe"

# Confirm before removing the user
echo "Remove the Expense Tracker user? Type yes to continue:"
read -r answer

if [ "$answer" = "yes" ]; then
    "$MYSQL" --defaults-file=../config/mysql-admin.cnf < db_version_1/drop_user.sql
    echo "Drop user: complete."
else
    echo "Cancelled."
fi
