import sqlite3
from pathlib import Path
from werkzeug.security import generate_password_hash, check_password_hash


def _connect(path):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path, timeout=30)
    conn.row_factory = sqlite3.Row
    return conn


def init_auth_db(path):
    with _connect(path) as conn:
        conn.execute('''CREATE TABLE IF NOT EXISTS users (
            id TEXT PRIMARY KEY,
            email TEXT NOT NULL UNIQUE COLLATE NOCASE,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )''')


def create_user(path, user_id, email, password):
    with _connect(path) as conn:
        conn.execute(
            'INSERT INTO users (id, email, password_hash) VALUES (?, ?, ?)',
            (user_id, email.strip().lower(), generate_password_hash(password))
        )
        return dict(conn.execute('SELECT id, email FROM users WHERE id = ?', (user_id,)).fetchone())


def authenticate_user(path, email, password):
    with _connect(path) as conn:
        user = conn.execute('SELECT * FROM users WHERE email = ?', (email.strip().lower(),)).fetchone()
    if user and check_password_hash(user['password_hash'], password):
        return {'id': user['id'], 'email': user['email']}
    return None
