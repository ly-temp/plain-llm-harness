#!/bin/sh -e

cleanup(){
    trap - INT TERM EXIT
    python3 src/storage.py upload
}

load_env() {
    [ -f data/secret.env ]||return 1
    set -a
    . data/secret.env
    set +a
}

load_env

[ "$RUN_ENVIROMENT" = cloud ]&&pip install -r requirements.txt --break-system-packages
python3 src/storage.py download

load_env

trap cleanup INT TERM EXIT

echo "bash debug: $1"

case "$1" in
    schedule) python3 src/main.py schedule;;
    *) python3 src/main.py chat;;
esac