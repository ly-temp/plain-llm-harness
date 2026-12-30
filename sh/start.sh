#!/bin/sh -e

cleanup(){
    trap - INT TERM EXIT
    python3 src/storage.py upload
}

set -a
. data/secret.env
set +a

python3 src/storage.py download
trap cleanup INT TERM EXIT
case "$1" in
    schedule)
        [ "$RUN_ENVIROMENT" = cloud ]&&pip install -r requirements.txt --break-system-packages
        python3 src/main.py schedule
        ;;
    *)
        python3 src/main.py chat
        ;;
esac