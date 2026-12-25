import sqlite3
from pathlib import Path


data_dir = Path(__file__).resolve().parent / "data"
schema = (data_dir / "schema.sql").read_text(encoding="utf-8")
db_path = data_dir / "equipcare.db"

connection = sqlite3.connect(db_path)
try:
    connection.execute("PRAGMA foreign_keys = ON")
    connection.executescript(schema)

    tables = connection.execute(
        "SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name"
    ).fetchall()

    print("Таблицы:", [name for (name,) in tables])
finally:
    connection.close()