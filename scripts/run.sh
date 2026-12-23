#!/usr/bin/env bash

cd "$(dirname "$0")/.." || exit 1

if [ ! -f src/app/main.py ]; then
    echo "Le dashboard n'est pas encore disponible." >&2
    exit 1
fi

exec python -m src.app.main "$@"
