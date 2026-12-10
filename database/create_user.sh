#!/bin/bash

set -e

# Go to the database directory
cd "$(dirname "$0")"

# Location of MySQL
MYSQL="/c/MAMP/bin/mysql/bin/mysql.exe"

# Create the database user
echo "Creating database user..."

"$MYSQL" --defaults-file=../config/mysql-admin.cnf < db_version_1/create_user.local.sql

echo "Database user created."
