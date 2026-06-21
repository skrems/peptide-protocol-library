from pathlib import Path
import sqlite3

DATA_DIR = Path("data")
DB_PATH = DATA_DIR / "peptides.db"
SCHEMA_PATH = Path("schema.sql")

def main():
    DATA_DIR.mkdir(exist_ok=True)
    if DB_PATH.exists():
        DB_PATH.unlink()
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("PRAGMA foreign_keys = ON;")
        conn.executescript(SCHEMA_PATH.read_text())
    print(f"Initialized database: {DB_PATH}")

if __name__ == "__main__":
    main()
