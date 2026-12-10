#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"

# Use the MySQL client included with MAMP on Windows.
MYSQL="${MYSQL_CLIENT:-/c/MAMP/bin/mysql/bin/mysql.exe}"
if [ ! -f ../config/mysql-admin.cnf ] || grep -q 'PASSWORD' ../config/mysql-admin.cnf; then
    echo "Set your MAMP root password in config/mysql-admin.cnf first."
    exit 1
fi
if [ ! -f db_version_1/create_user.local.sql ] || grep -q 'PASSWORD' db_version_1/create_user.local.sql; then
    echo "Set your app password in database/db_version_1/create_user.local.sql first."
    exit 1
fi

"$MYSQL" --defaults-file=../config/mysql-admin.cnf < db_version_1/create_user.local.sql
echo "Create user: complete."
