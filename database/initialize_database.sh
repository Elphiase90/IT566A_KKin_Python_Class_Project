#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"

# Create the database, tables, and application user in that order.
# No drop scripts are run here, so existing expenses are safe.
bash create_database.sh
bash create_tables.sh
bash create_user.sh

echo "Expense Tracker database setup is complete."
