import sqlite3


DB_PATH = r"C:\Users\stefa\.copilot\stats-project\rideshare.db"

with sqlite3.connect(DB_PATH) as connection:
    tables = connection.execute(
        "SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name"
    ).fetchall()

    for (table,) in tables:
        print(f"\nTABLE {table}")
        print(connection.execute(f'PRAGMA table_info("{table}")').fetchall())
