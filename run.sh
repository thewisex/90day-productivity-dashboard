#!/bin/sh
set -eu
APP_DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
if [ -x /home/test/venv/bin/python ]; then
    exec /home/test/venv/bin/python "$APP_DIR/app.py" "$@"
fi
exec /usr/bin/python3 "$APP_DIR/app.py" "$@"
