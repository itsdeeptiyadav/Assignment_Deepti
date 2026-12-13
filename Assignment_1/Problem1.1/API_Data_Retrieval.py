import argparse
import json
import sqlite3
import sys
import urllib.error
import urllib.request
DEFAULT_API_URL = "https://openlibrary.org/search.json?q=python"
DEFAULT_DB_PATH = "books.db"
REQUEST_TIMEOUT_SECONDS = 10

FIELD_ALIASES = {
    "title": ["title", "name", "book_title"],
    "author": ["author", "author_name", "writer"],
    "year": ["publication_year", "year", "published_year", "first_publish_year"],
}

WRAPPER_KEYS = ["books", "results", "data", "items", "docs"]
def fetch_books(url):
    request = urllib.request.Request(
        url,
        headers={
            "Accept": "application/json",
            "User-Agent": "books-sync/1.0"
        }
    )

    try:
        with urllib.request.urlopen(request, timeout=REQUEST_TIMEOUT_SECONDS) as response:
            payload = json.load(response)

    except urllib.error.HTTPError as err:
        raise RuntimeError(f"API error: {err.code} {err.reason}")

    except urllib.error.URLError as err:
        raise RuntimeError(f"Unable to connect to API: {err.reason}")

    except json.JSONDecodeError:
        raise RuntimeError("Invalid JSON response received from API.")

    return unwrap_book_list(payload)


def unwrap_book_list(payload):
    if isinstance(payload, list):
        return payload

    if isinstance(payload, dict):
        for key in WRAPPER_KEYS:
            if isinstance(payload.get(key), list):
                return payload[key]

    raise RuntimeError("No book records found in API response.")


def pick_field(book, field):
    for alias in FIELD_ALIASES[field]:
        value = book.get(alias)

        if value not in (None, "", []):
            if isinstance(value, list):
                value = ", ".join(str(item) for item in value)

            return value

    return None


def clean_book(book):
    if not isinstance(book, dict):
        return None

    title = pick_field(book, "title")

    if not title or not str(title).strip():
        return None

    author = pick_field(book, "author")
    year = pick_field(book, "year")

    try:
        year = int(year) if year is not None else None
    except (TypeError, ValueError):
        year = None

    return (
        str(title).strip(),
        str(author).strip() if author else None,
        year
    )


def open_database(db_path):
    connection = sqlite3.connect(db_path)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT NOT NULL DEFAULT '',
            publication_year INTEGER,
            UNIQUE (title, author)
        )
    """)

    return connection


def save_books(connection, raw_books):
    saved = 0
    skipped = 0

    with connection:
        for raw_book in raw_books:
            book = clean_book(raw_book)

            if book is None:
                skipped += 1
                continue

            title, author, year = book

            connection.execute("""
                INSERT INTO books (title, author, publication_year)
                VALUES (?, ?, ?)
                ON CONFLICT (title, author)
                DO UPDATE SET publication_year = excluded.publication_year
            """, (title, author or "", year))

            saved += 1

    return saved, skipped


def show_books(connection):
    rows = connection.execute("""
        SELECT title, author, publication_year
        FROM books
        ORDER BY title COLLATE NOCASE
    """).fetchall()

    if not rows:
        print("No books found in the database.")
        return

    title_width = max(len("Title"), *(len(row[0]) for row in rows))
    author_width = max(len("Author"), *(len(row[1] or "Unknown") for row in rows))

    print(f"{'Title':<{title_width}}  {'Author':<{author_width}}  Year")
    print("-" * (title_width + author_width + 10))

    for title, author, year in rows:
        print(
            f"{title:<{title_width}}  "
            f"{(author or 'Unknown'):<{author_width}}  "
            f"{year or '-'}"
        )

    print(f"\nTotal books: {len(rows)}")


def main():
    parser = argparse.ArgumentParser(
        description="Fetch books from an API and save them to SQLite."
    )

    parser.add_argument("--url", default=DEFAULT_API_URL)
    parser.add_argument("--db", default=DEFAULT_DB_PATH)

    args = parser.parse_args()

    try:
        print(f"Fetching books from {args.url}...")

        raw_books = fetch_books(args.url)

        print(f"Received {len(raw_books)} records.")

        connection = open_database(args.db)

        try:
            saved, skipped = save_books(connection, raw_books)

            print(f"Saved: {saved}")
            print(f"Skipped: {skipped}\n")

            show_books(connection)

        finally:
            connection.close()

    except RuntimeError as error:
        print(f"Error: {error}", file=sys.stderr)
        sys.exit(1)

    except sqlite3.Error as error:
        print(f"Database error: {error}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
