import sqlite3
from config import DATABASE_NAME


def connect():
    return sqlite3.connect(DATABASE_NAME)


def create_tables():
    db = connect()
    cursor = db.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER PRIMARY KEY,
        name TEXT,
        active INTEGER DEFAULT 1,
        link TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS messages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        sender_id INTEGER,
        receiver_id INTEGER,
        message_id INTEGER,
        seen INTEGER DEFAULT 0
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS blocked (
        user_id INTEGER,
        blocked_id INTEGER
    )
    """)


    cursor.execute("""
    CREATE TABLE IF NOT EXISTS bans (
        user_id INTEGER PRIMARY KEY,
        until TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS warnings (
        user_id INTEGER PRIMARY KEY,
        count INTEGER DEFAULT 0
    )
    """)

    db.commit()
    db.close()


def add_user(user_id, name):
    db = connect()
    cursor = db.cursor()

    cursor.execute(
        "INSERT OR IGNORE INTO users (user_id, name) VALUES (?, ?)",
        (user_id, name)
    )

    db.commit()
    db.close()


def get_user(user_id):
    db = connect()
    cursor = db.cursor()

    cursor.execute(
        "SELECT * FROM users WHERE user_id=?",
        (user_id,)
    )

    result = cursor.fetchone()

    db.close()

    return result


def save_link(user_id, link):
    db = connect()
    cursor = db.cursor()

    cursor.execute(
        "UPDATE users SET link=? WHERE user_id=?",
        (link, user_id)
    )

    db.commit()
    db.close()


def get_link(user_id):
    db = connect()
    cursor = db.cursor()

    cursor.execute(
        "SELECT link FROM users WHERE user_id=?",
        (user_id,)
    )

    result = cursor.fetchone()

    db.close()

    return result[0] if result else None


def save_message(sender_id, receiver_id, message_id):
    db = connect()
    cursor = db.cursor()

    cursor.execute(
        """
        INSERT INTO messages
        (sender_id, receiver_id, message_id)
        VALUES (?, ?, ?)
        """,
        (sender_id, receiver_id, message_id)
    )

    db.commit()
    db.close()


def get_message(receiver_id):
    db = connect()
    cursor = db.cursor()

    cursor.execute(
        """
        SELECT id, sender_id, message_id
        FROM messages
        WHERE receiver_id=? AND seen=0
        ORDER BY id DESC
        LIMIT 1
        """,
        (receiver_id,)
    )

    result = cursor.fetchone()

    db.close()

    return result


def get_message_by_id(message_id):
    db = connect()
    cursor = db.cursor()

    cursor.execute(
        """
        SELECT sender_id, receiver_id, message_id
        FROM messages
        WHERE message_id=?
        """,
        (message_id,)
    )

    result = cursor.fetchone()

    db.close()

    return result

def mark_seen(message_id):
    db = connect()
    cursor = db.cursor()

    cursor.execute(
        "UPDATE messages SET seen=1 WHERE id=?",
        (message_id,)
    )

    db.commit()
    db.close()


def block_user(user_id, blocked_id):
    db = connect()
    cursor = db.cursor()

    cursor.execute(
        "INSERT INTO blocked (user_id, blocked_id) VALUES (?, ?)",
        (user_id, blocked_id)
    )

    db.commit()
    db.close()


def is_blocked(user_id, blocked_id):
    db = connect()
    cursor = db.cursor()

    cursor.execute(
        """
        SELECT * FROM blocked
        WHERE user_id=? AND blocked_id=?
        """,
        (user_id, blocked_id)
    )

    result = cursor.fetchone()

    db.close()

    return result is not None


def unblock_user(user_id, blocked_id):
    db = connect()
    cursor = db.cursor()

    cursor.execute(
        "DELETE FROM blocked WHERE user_id=? AND blocked_id=?",
        (user_id, blocked_id)
    )

    db.commit()
    db.close()


def get_blocked_users(user_id):
    db = connect()
    cursor = db.cursor()

    cursor.execute(
        "SELECT blocked_id FROM blocked WHERE user_id=?",
        (user_id,)
    )

    result = cursor.fetchall()

    db.close()

    return result

def ban_user(user_id, days):
    from datetime import datetime, timedelta

    db = connect()
    cursor = db.cursor()

    until = datetime.now() + timedelta(days=days)

    cursor.execute(
        "INSERT OR REPLACE INTO bans (user_id, until) VALUES (?, ?)",
        (user_id, until.isoformat())
    )

    db.commit()
    db.close()


def is_banned(user_id):
    from datetime import datetime

    db = connect()
    cursor = db.cursor()

    cursor.execute(
        "SELECT until FROM bans WHERE user_id=?",
        (user_id,)
    )

    result = cursor.fetchone()

    db.close()

    if result:
        until = datetime.fromisoformat(result[0])

        if until > datetime.now():
            remaining = until - datetime.now()
            return remaining.days + 1

    return 0

def unban_user(user_id):
    db = connect()
    cursor = db.cursor()

    cursor.execute(
        "DELETE FROM bans WHERE user_id=?",
        (user_id,)
    )

    db.commit()
    db.close()

def get_banned_users():
    db = connect()
    cursor = db.cursor()

    cursor.execute(
        "SELECT user_id, until FROM bans"
    )

    result = cursor.fetchall()

    db.close()

    return result

def add_warning(user_id):
    db = connect()
    cursor = db.cursor()

    cursor.execute(
        "SELECT count FROM warnings WHERE user_id=?",
        (user_id,)
    )

    result = cursor.fetchone()

    if result:
        count = result[0] + 1

        cursor.execute(
            "UPDATE warnings SET count=? WHERE user_id=?",
            (count, user_id)
        )

    else:
        count = 1

        cursor.execute(
            "INSERT INTO warnings (user_id, count) VALUES (?, ?)",
            (user_id, count)
        )

    db.commit()
    db.close()

    return count


def clear_warnings(user_id):
    db = connect()
    cursor = db.cursor()

    cursor.execute(
        "DELETE FROM warnings WHERE user_id=?",
        (user_id,)
    )

    db.commit()
    db.close()

def toggle_status(user_id):

    db = connect()
    cursor = db.cursor()

    cursor.execute(
        "SELECT active FROM users WHERE user_id=?",
        (user_id,)
    )

    result = cursor.fetchone()

    if result:

        new_status = 0 if result[0] == 1 else 1

        cursor.execute(
            "UPDATE users SET active=? WHERE user_id=?",
            (new_status, user_id)
        )

        db.commit()
        db.close()

        return new_status

    db.close()

    return None

def get_status(user_id):
    db = connect()
    cursor = db.cursor()

    cursor.execute(
        "SELECT active FROM users WHERE user_id=?",
        (user_id,)
    )

    result = cursor.fetchone()

    db.close()

    if result:
        return result[0]

    return 1
