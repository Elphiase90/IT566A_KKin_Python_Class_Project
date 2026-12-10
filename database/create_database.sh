#!/bin/bash

set -e
cd "$(dirname "$0")"

# Location of MySQL
MYSQL="/c/MAMP/bin/mysql/bin/mysql.exe"

# Create the database
"$MYSQL" --defaults-file=../config/mysql-admin.cnf < db_version_1/create_database.sql

echo "Create database: complete."
