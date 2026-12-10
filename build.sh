#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
export PIPENV_VENV_IN_PROJECT=1

case "${1:-help}" in
    install|--install)
        python -m pipenv install
        if [ ! -f config/config.yaml ]; then
            cp config/config.example.yaml config/config.yaml
        fi
        if [ ! -f config/mysql-admin.cnf ]; then
            cp config/mysql-admin.example.cnf config/mysql-admin.cnf
        fi
        if [ ! -f database/db_version_1/create_user.local.sql ]; then
            cp database/db_version_1/create_user.sql database/db_version_1/create_user.local.sql
        fi
        echo "Edit your local configuration files before database setup."
        ;;
    run|--runmain)
        python -m pipenv run python src/main.py
        ;;
    test|--runtests)
        python -m pipenv run python -m unittest discover -v
        ;;
    create|--createdb)
        bash database/initialize_database.sh
        ;;
    drop|--dropdb)
        bash database/drop_database.sh
        ;;
    *)
        echo "Usage: bash build.sh install|run|test|create|drop"
        ;;
esac
