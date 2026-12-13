import csv
import sqlite3
import sys
from pathlib import Path
from contextlib import closing
BASE_DIR = Path(__file__).resolve().parent

CSV_FILE = BASE_DIR / "users.csv"
DB_FILE = BASE_DIR / "users.db"


def create_table(connection):
    query = """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE
        )
    """
    connection.execute(query)


def read_users(file_path):
    users = []
    skipped = 0

    with open(file_path, "r", newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)

        if not {"name", "email"} <= set(reader.fieldnames or []):
            raise ValueError("CSV must contain name and email columns.")

        for row in reader:
            name = (row["name"] or "").strip()
            email = (row["email"] or "").strip().lower()

            if not name or "@" not in email:
                print("Skipping invalid record:", row)
                skipped += 1
                continue

            users.append((name, email))

    return users, skipped


def insert_users(connection, users):
    old_count = connection.total_changes

    connection.executemany(
        "INSERT OR IGNORE INTO users (name, email) VALUES (?, ?)",
        users
    )

    inserted = connection.total_changes - old_count
    return inserted


def main():
    try:
        users, skipped = read_users(CSV_FILE)

    except FileNotFoundError:
        sys.exit(f"Error: {CSV_FILE} was not found.")

    except ValueError as error:
        sys.exit(f"Error: {error}")

    with closing(sqlite3.connect(DB_FILE)) as connection:
        with connection:
            create_table(connection)
            inserted = insert_users(connection, users)

    duplicates = len(users) - inserted

    print("\nUSER IMPORT SUMMARY")
    print("-------------------------")
    print(f"Total records read : {len(users) + skipped}")
    print(f"Records inserted   : {inserted}")
    print(f"Duplicate records  : {duplicates}")
    print(f"Invalid records    : {skipped}")
    print("-------------------------")


if __name__ == "__main__":
    main()
