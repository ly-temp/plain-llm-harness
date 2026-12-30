import io
import os
import shutil
import sys
import tarfile
import tempfile
from pathlib import Path

import psycopg

DATA = Path(__file__).resolve().parents[1] / "data"
SCHEMA = '"plain-llm-harness_schema"'
TABLE = f'{SCHEMA}."plain-llm-harness_table"'
CREATE_SCHEMA = f"CREATE SCHEMA IF NOT EXISTS {SCHEMA}"
CREATE_TABLE = f"CREATE TABLE IF NOT EXISTS {TABLE} (archive_data BYTEA NOT NULL)"


def archive_data():
    with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as temporary:
        archive = Path(temporary) / "data.tar.xz"
        with tarfile.open(archive, mode="w:xz") as tar:
            tar.add(DATA, arcname="data")
        return archive.read_bytes()


def upload():
    archive = archive_data()
    with psycopg.connect(os.environ["DB_PW_URI"]) as connection:
        with connection.cursor() as cursor:
            cursor.execute(CREATE_SCHEMA)
            cursor.execute(CREATE_TABLE)
            cursor.execute(f"TRUNCATE {TABLE}")
            cursor.execute(f"INSERT INTO {TABLE} (archive_data) VALUES (%s)", (archive,))
    print("uploaded data/")


def _restore_archive(archive):
    with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR") or "/tmp") as temporary:
        staging = Path(temporary)
        with tarfile.open(fileobj=io.BytesIO(archive), mode="r:xz") as tar:
            tar.extractall(staging, filter="data")

        restored = staging / "data"
        if not restored.is_dir() or restored.is_symlink():
            raise ValueError("archive does not contain a data directory")
        if DATA.exists():
            shutil.rmtree(DATA)
        shutil.move(restored, DATA)


def download():
    with psycopg.connect(os.environ["DB_PW_URI"]) as connection:
        with connection.cursor() as cursor:
            cursor.execute(CREATE_SCHEMA)
            cursor.execute(CREATE_TABLE)
            cursor.execute(f"SELECT archive_data FROM {TABLE}")
            row = cursor.fetchone()
            if row is None:
                raise RuntimeError("no archive_data in database")
            archive = row[0]

    _restore_archive(archive)
    print("downloaded data/")


def main():
    match sys.argv[1]:
        case "upload":
            upload()
        case "download":
            download()
        case _:
            raise SystemExit("usage: python src/storage.py {upload,download}")


if __name__ == "__main__":
    main()