import sqlite3
from pathlib import Path


VALID_PERSONAS = ("simple", "detailed", "professional")


def get_connection(database_path):
    connection = sqlite3.connect(database_path, timeout=30.0)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute("PRAGMA journal_mode = WAL")
    return connection


def init_db(database_path):
    Path(database_path).parent.mkdir(parents=True, exist_ok=True)

    with get_connection(database_path) as connection:

        # Create conversations table
        connection.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id TEXT PRIMARY KEY,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Create messages table
        connection.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversation_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (conversation_id)
                REFERENCES conversations(id)
                ON DELETE CASCADE
            )
        """)

        # Create user_profile table (single local user profile)
        connection.execute("""
            CREATE TABLE IF NOT EXISTS user_profile (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                age INTEGER,
                gender TEXT DEFAULT '',
                height_cm REAL,
                weight_kg REAL,
                goal TEXT DEFAULT '',
                conditions TEXT DEFAULT '',
                allergies TEXT DEFAULT '',
                medications TEXT DEFAULT '',
                dietary_preferences TEXT DEFAULT '',
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Create user_memories table (long-term memory facts)
        connection.execute("""
            CREATE TABLE IF NOT EXISTS user_memories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                fact TEXT NOT NULL UNIQUE,
                category TEXT NOT NULL DEFAULT 'general',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Create grocery_items table
        connection.execute("""
            CREATE TABLE IF NOT EXISTS grocery_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                item_name TEXT NOT NULL,
                category TEXT NOT NULL DEFAULT 'عام',
                quantity TEXT DEFAULT '',
                is_checked INTEGER NOT NULL DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Check existing conversation columns
        conversation_columns = [
            column["name"]
            for column in connection.execute(
                "PRAGMA table_info(conversations)"
            ).fetchall()
        ]

        if "title" not in conversation_columns:
            connection.execute("""
                ALTER TABLE conversations
                ADD COLUMN title TEXT NOT NULL DEFAULT 'محادثة جديدة'
            """)

        if "updated_at" not in conversation_columns:
            connection.execute("""
                ALTER TABLE conversations
                ADD COLUMN updated_at TIMESTAMP
            """)

        if "persona" not in conversation_columns:
            connection.execute("""
                ALTER TABLE conversations
                ADD COLUMN persona TEXT NOT NULL DEFAULT 'detailed'
            """)

        connection.execute("""
            UPDATE conversations
            SET updated_at = COALESCE(created_at, CURRENT_TIMESTAMP)
            WHERE updated_at IS NULL
        """)

        connection.execute("""
            CREATE INDEX IF NOT EXISTS
            idx_messages_conversation
            ON messages(conversation_id, id)
        """)


def create_conversation(database_path, conversation_id, persona="detailed"):
    if persona not in VALID_PERSONAS:
        persona = "detailed"

    with get_connection(database_path) as connection:
        connection.execute(
            """
            INSERT INTO conversations (id, persona, updated_at)
            VALUES (?, ?, CURRENT_TIMESTAMP)
            """,
            (conversation_id, persona)
        )


def conversation_exists(database_path, conversation_id):
    with get_connection(database_path) as connection:
        result = connection.execute(
            "SELECT id FROM conversations WHERE id = ?",
            (conversation_id,)
        ).fetchone()

    return result is not None


def get_conversation_persona(database_path, conversation_id):
    with get_connection(database_path) as connection:
        row = connection.execute(
            "SELECT persona FROM conversations WHERE id = ?",
            (conversation_id,)
        ).fetchone()

    if not row or row["persona"] not in VALID_PERSONAS:
        return "detailed"
    return row["persona"]


def set_conversation_persona(database_path, conversation_id, persona):
    if persona not in VALID_PERSONAS:
        return False

    with get_connection(database_path) as connection:
        cursor = connection.execute(
            """
            UPDATE conversations
            SET persona = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (persona, conversation_id)
        )

    return cursor.rowcount > 0


def save_message(database_path, conversation_id, role, content):
    with get_connection(database_path) as connection:
        connection.execute(
            """
            INSERT INTO messages (conversation_id, role, content)
            VALUES (?, ?, ?)
            """,
            (conversation_id, role, content)
        )

        if role == "user":
            auto_title = content.strip().replace("\n", " ")
            if len(auto_title) > 45:
                auto_title = auto_title[:45].rstrip() + "..."

            connection.execute(
                """
                UPDATE conversations
                SET
                    title = CASE
                        WHEN title = 'محادثة جديدة' THEN ?
                        ELSE title
                    END,
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
                """,
                (auto_title or "محادثة جديدة", conversation_id)
            )
        else:
            connection.execute(
                """
                UPDATE conversations
                SET updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
                """,
                (conversation_id,)
            )


def get_messages(database_path, conversation_id):
    with get_connection(database_path) as connection:
        rows = connection.execute(
            """
            SELECT role, content, created_at
            FROM messages
            WHERE conversation_id = ?
            ORDER BY id ASC
            """,
            (conversation_id,)
        ).fetchall()

    return [dict(row) for row in rows]


def list_conversations(database_path):
    with get_connection(database_path) as connection:
        rows = connection.execute(
            """
            SELECT id, title, persona, created_at, updated_at
            FROM conversations
            ORDER BY updated_at DESC, created_at DESC
            """
        ).fetchall()

    return [dict(row) for row in rows]


def rename_conversation(database_path, conversation_id, new_title):
    with get_connection(database_path) as connection:
        cursor = connection.execute(
            """
            UPDATE conversations
            SET title = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (new_title, conversation_id)
        )

    return cursor.rowcount > 0


def delete_conversation(database_path, conversation_id):
    with get_connection(database_path) as connection:
        connection.execute(
            "DELETE FROM messages WHERE conversation_id = ?",
            (conversation_id,)
        )

        cursor = connection.execute(
            "DELETE FROM conversations WHERE id = ?",
            (conversation_id,)
        )

    return cursor.rowcount > 0


def get_user_profile(database_path):
    with get_connection(database_path) as connection:
        row = connection.execute(
            """
            SELECT
                age, gender, height_cm, weight_kg, goal,
                conditions, allergies, medications, dietary_preferences,
                updated_at
            FROM user_profile
            WHERE id = 1
            """
        ).fetchone()

    if not row:
        return {
            "age": None,
            "gender": "",
            "height_cm": None,
            "weight_kg": None,
            "goal": "",
            "conditions": "",
            "allergies": "",
            "medications": "",
            "dietary_preferences": ""
        }

    return dict(row)


def upsert_user_profile(database_path, profile_data):
    with get_connection(database_path) as connection:
        connection.execute(
            """
            INSERT INTO user_profile (
                id, age, gender, height_cm, weight_kg, goal,
                conditions, allergies, medications, dietary_preferences,
                updated_at
            )
            VALUES (1, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            ON CONFLICT(id) DO UPDATE SET
                age = excluded.age,
                gender = excluded.gender,
                height_cm = excluded.height_cm,
                weight_kg = excluded.weight_kg,
                goal = excluded.goal,
                conditions = excluded.conditions,
                allergies = excluded.allergies,
                medications = excluded.medications,
                dietary_preferences = excluded.dietary_preferences,
                updated_at = CURRENT_TIMESTAMP
            """,
            (
                profile_data.get("age"),
                profile_data.get("gender", ""),
                profile_data.get("height_cm"),
                profile_data.get("weight_kg"),
                profile_data.get("goal", ""),
                profile_data.get("conditions", ""),
                profile_data.get("allergies", ""),
                profile_data.get("medications", ""),
                profile_data.get("dietary_preferences", "")
            )
        )


def list_memories(database_path):
    with get_connection(database_path) as connection:
        rows = connection.execute(
            """
            SELECT id, fact, category, created_at
            FROM user_memories
            ORDER BY id DESC
            """
        ).fetchall()

    return [dict(row) for row in rows]


def add_memory(database_path, fact, category="general"):
    clean_fact = fact.strip()
    if not clean_fact:
        return None

    with get_connection(database_path) as connection:
        connection.execute(
            """
            INSERT OR IGNORE INTO user_memories (fact, category)
            VALUES (?, ?)
            """,
            (clean_fact, category)
        )
        row = connection.execute(
            "SELECT id, fact, category, created_at FROM user_memories WHERE fact = ?",
            (clean_fact,)
        ).fetchone()

    return dict(row) if row else None


def delete_memory(database_path, memory_id):
    with get_connection(database_path) as connection:
        cursor = connection.execute(
            "DELETE FROM user_memories WHERE id = ?",
            (memory_id,)
        )

    return cursor.rowcount > 0


def list_grocery_items(database_path):
    with get_connection(database_path) as connection:
        rows = connection.execute(
            """
            SELECT id, item_name, category, quantity, is_checked, created_at
            FROM grocery_items
            ORDER BY is_checked ASC, id DESC
            """
        ).fetchall()

    return [dict(row) for row in rows]


def add_grocery_items(database_path, items):
    added = 0
    with get_connection(database_path) as connection:
        existing_names = {
            row["item_name"].strip().lower()
            for row in connection.execute(
                """
                SELECT item_name FROM grocery_items
                """
            ).fetchall()
        }

        for item in items:
            name = str(item.get("item_name") or "").strip()[:120]
            if not name or name.lower() in existing_names:
                continue

            category = str(item.get("category") or "عام").strip()[:60] or "عام"
            quantity = str(item.get("quantity") or "").strip()[:60]

            connection.execute(
                """
                INSERT INTO grocery_items (item_name, category, quantity)
                VALUES (?, ?, ?)
                """,
                (name, category, quantity)
            )
            existing_names.add(name.lower())
            added += 1

    return added


def toggle_grocery_item(database_path, item_id, is_checked):
    with get_connection(database_path) as connection:
        cursor = connection.execute(
            """
            UPDATE grocery_items
            SET is_checked = ?
            WHERE id = ?
            """,
            (1 if is_checked else 0, item_id)
        )

    return cursor.rowcount > 0


def delete_grocery_item(database_path, item_id):
    with get_connection(database_path) as connection:
        cursor = connection.execute(
            "DELETE FROM grocery_items WHERE id = ?",
            (item_id,)
        )

    return cursor.rowcount > 0


def clear_checked_grocery_items(database_path, week_start=None):
    with get_connection(database_path) as connection:
        if week_start:
            cursor = connection.execute(
                """
                DELETE FROM grocery_items
                WHERE is_checked = 1
                  AND date(created_at, '-' || ((CAST(strftime('%w', created_at) AS INTEGER) + 6) % 7) || ' days') = ?
                """,
                (week_start,)
            )
        else:
            cursor = connection.execute(
                "DELETE FROM grocery_items WHERE is_checked = 1"
            )

    return cursor.rowcount