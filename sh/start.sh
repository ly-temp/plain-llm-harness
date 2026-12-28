#!/bin/sh -e

pip install -r requirements.txt --break-system-packages

python3 src/storage.py download
python3 src/main.py schedule
python3 src/storage.py upload