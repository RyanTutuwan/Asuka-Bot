from contextlib import closing
import sqlite3
from dateparser import parse
from datetime import datetime
from zoneinfo import ZoneInfo


def initialize_database():
    connection = sqlite3.connect('asuka.db')
    connection.execute("""
        CREATE TABLE IF NOT EXISTS feature_requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            request TEXT NOT NULL,
            user_id TEXT NOT NULL,
            channel_id TEXT,
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    connection.execute("""
    CREATE TABLE IF NOT EXISTS events (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        description TEXT,
        event_date TEXT NOT NULL,
        created_by TEXT NOT NULL,
        channel_id TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)

    
    columns = connection.execute(
        "PRAGMA table_info(events)"
    ).fetchall()

    column_names = [column[1] for column in columns]

    if "google_event_id" not in column_names:
        connection.execute(
            "ALTER TABLE events ADD COLUMN google_event_id TEXT"
        )

    connection.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS idx_google_event_id
        ON events(google_event_id)
    """)

    connection.execute("""
    CREATE TABLE IF NOT EXISTS greetings (
        greeting TEXT PRIMARY KEY,
        response TEXT NOT NULL
        )
    """)

    connection.execute("""
    CREATE TABLE IF NOT EXISTS archive (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        message_text TEXT,
        file_id TEXT,
        channel_id TEXT NOT NULL,
        user_id TEXT NOT NULL,
        created_at TEXT NOT NULL,
        collected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS filelarp (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            file_id TEXT NOT NULL
        )
    """)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS santa (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            status INTEGER DEFAULT 0

            )
            """)




    connection.commit()
    connection.close()

def add_santa(name, status):
    connection = sqlite3.connect("asuka.db")

    connection.execute("""
        INSERT INTO santa (name, status)
        VALUES (?, ?)
    """, (name, status))

    santa_id = connection.execute("SELECT last_insert_rowid()").fetchone()[0]
    connection.commit()
    connection.close()
    return santa_id
def delete_santa(santa_id):
    connection = sqlite3.connect("asuka.db")

    cursor = connection.execute("""
        DELETE FROM santa
        WHERE id = ?
    """, (santa_id,))

    connection.commit()
    deleted = cursor.rowcount > 0
    connection.close()

    return deleted
def delete_santa_by_name(name):
    connection = sqlite3.connect("asuka.db")

    cursor = connection.execute("""
        DELETE FROM santa
        WHERE name = ?
    """, (name,))

    connection.commit()
    deleted = cursor.rowcount > 0
    connection.close()

    return deleted
def update_santa_status(santa_id, status):
    connection = sqlite3.connect("asuka.db")

    cursor = connection.execute("""
        UPDATE santa
        SET status = ?
        WHERE id = ?
    """, (status, santa_id))

    connection.commit()
    updated = cursor.rowcount > 0
    connection.close()

    return updated
def update_santa_status_by_name(name):
    connection = sqlite3.connect("asuka.db")

    cursor = connection.execute("""
        UPDATE santa
        SET status = CASE WHEN status = 1 THEN 0 ELSE 1 END
        WHERE id = (
            SELECT MIN(id)
            FROM santa
            WHERE TRIM(name) COLLATE NOCASE = TRIM(?) COLLATE NOCASE
            HAVING COUNT(*) = 1
        )
    """, (name,))

    connection.commit()
    updated = cursor.rowcount > 0
    connection.close()

    return updated

def get_nice_list():
    connection = sqlite3.connect("asuka.db")
    cursor = connection.execute("""
        SELECT id, name, status
        FROM santa
        WHERE status = 1
        ORDER BY id
    """)

    santa_list = cursor.fetchall()
    connection.close()

    return santa_list
def get_naughty_list():
    connection = sqlite3.connect("asuka.db")
    cursor = connection.execute("""
        SELECT id, name, status
        FROM santa
        WHERE status = 0
        ORDER BY id
    """)

    santa_list = cursor.fetchall()
    connection.close()

    return santa_list

def add_filelarp(file_id):
    connection = sqlite3.connect("asuka.db")

    connection.execute("""
        INSERT INTO filelarp (file_id)
        VALUES (?)
    """, (file_id,))

    connection.commit()
    connection.close()

def add_archive(message_text, file_id, channel_id, user_id, created_at):
    connection = sqlite3.connect("asuka.db")

    connection.execute("""
        INSERT INTO archive (message_text, file_id, channel_id, user_id, created_at)
        VALUES (?, ?, ?, ?, ?)
    """, (message_text, file_id, channel_id, user_id, created_at))

    archive_id = connection.execute("SELECT last_insert_rowid()").fetchone()[0]
    connection.commit()
    connection.close()
    return archive_id

def add_feature_request(request, user_id, channel_id):
    connection = sqlite3.connect('asuka.db')
    connection.execute("""
        INSERT INTO feature_requests (request, user_id, channel_id)
        VALUES (?, ?, ?)
    """, (request, user_id, channel_id))
    connection.commit()
    connection.close()

def add_event(name, description, date, user_id, channel_id):
    connection = sqlite3.connect("asuka.db")
    
    connection.execute("""
        INSERT INTO events
        (name, description, event_date, created_by, channel_id)
        VALUES (?, ?, ?, ?, ?)
    """, (name, description, date, user_id, channel_id))

    connection.commit()
    connection.close()

def update_event_time(event_id, new_date, user_id):
    connection = sqlite3.connect("asuka.db")

    cursor = connection.execute("""
        UPDATE events
        SET event_date = ?
        WHERE id = ? AND created_by = ?
    """, (new_date, event_id, user_id))

    connection.commit()
    updated = cursor.rowcount > 0
    connection.close()

    return updated

def get_upcoming_events():
    connection = sqlite3.connect("asuka.db")

    cursor = connection.execute("""
        SELECT id, name, description, event_date
        FROM events
        WHERE event_date >= datetime('now')
        ORDER BY event_date
    """)

    events = cursor.fetchall()
    connection.close()

    return events

def delete_event(event_id, user_id):
    connection = sqlite3.connect("asuka.db")

    cursor = connection.execute("""
        DELETE FROM events
        WHERE id = ? AND created_by = ?
    """, (event_id, user_id))

    connection.commit()
    deleted = cursor.rowcount > 0
    connection.close()

    return deleted

def delete_expired_events():
    connection = sqlite3.connect("asuka.db")

    connection.execute("""
        DELETE FROM events
        WHERE event_date < datetime('now', '-1 day')
    """)

    connection.commit()
    connection.close()

def convert_to_utc(date_str):
    parsed_date = parse(date_str, settings={'TIMEZONE': 'America/New_York', 'RETURN_AS_TIMEZONE_AWARE': True, "PREFER_DATES_FROM": "future"})
    if parsed_date is None:
        return None
    parsed_date = parsed_date.astimezone(ZoneInfo("UTC"))
    return parsed_date.strftime("%Y-%m-%d %H:%M:%S")

def format_event_date(date_str):
    event_date = datetime.strptime(date_str, "%Y-%m-%d %H:%M:%S")
    event_date = event_date.replace(tzinfo=ZoneInfo("UTC"))
    event_date = event_date.astimezone(ZoneInfo("America/New_York"))

    return event_date.strftime("%B %d at %I:%M %p")

def add_google_event(name, description, event_date, google_event_id):
    connection = sqlite3.connect("asuka.db")

    connection.execute("""
        INSERT INTO events
        (name, description, event_date, created_by, channel_id, google_event_id)
        VALUES (?, ?, ?, ?, ?, ?)
        ON CONFLICT (google_event_id) DO UPDATE SET
            name = excluded.name,
            description = excluded.description,
            event_date = excluded.event_date
    """, (
        name,
        description,
        event_date,
        "google_calendar",
        "google_calendar",
        google_event_id
    ))

    connection.commit()
    connection.close()

def add_greeting(greeting, response):
    connection = sqlite3.connect("asuka.db")

    connection.execute("""
        INSERT OR REPLACE INTO greetings (greeting, response)
        VALUES (?, ?)
    """, (greeting.lower(), response))

    connection.commit()
    connection.close()


def get_greetings():
    connection = sqlite3.connect("asuka.db")

    cursor = connection.execute("""
        SELECT greeting, response
        FROM greetings
    """)

    greetings = cursor.fetchall()
    connection.close()

    return greetings

def get_archive():
    connection = sqlite3.connect("asuka.db")
    cursor = connection.execute("""
        SELECT id, message_text, file_id, channel_id, user_id, created_at
        FROM archive
        ORDER BY id ASC
        LIMIT 1
    """)

    memory = cursor.fetchone()
    connection.close()
    return memory

def delete_archive(archive_id):
    connection = sqlite3.connect("asuka.db")

    connection.execute("""
        DELETE FROM archive
        WHERE id = ?
    
    """, (archive_id,))

    connection.commit()
    connection.close()
def get_filelarp():
    with closing(sqlite3.connect("asuka.db")) as connection:
        with connection:
            connection.execute("BEGIN IMMEDIATE")
            file = connection.execute("""
                SELECT id, file_id
                FROM filelarp
                ORDER BY id ASC
                LIMIT 1
            """).fetchone()

            if file:
                connection.execute(
                    "DELETE FROM filelarp WHERE id = ?",
                    (file[0],),
                )

    return file[1] if file else None

    
