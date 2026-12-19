
from pathlib import Path

import aiosqlite

from config import DB_PATH

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    username TEXT,
    first_name TEXT,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    last_seen TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS operations_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    action TEXT NOT NULL,
    details TEXT,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
"""


async def _connect():
    db = await aiosqlite.connect(DB_PATH, isolation_level=None)
    await db.execute("PRAGMA busy_timeout = 5000")
    await db.execute("PRAGMA foreign_keys = ON")
    return db


async def init_db():
    Path(DB_PATH).parent.mkdir(parents=True, exist_ok=True)
    db = await _connect()
    try:
        await db.executescript(SCHEMA)
    finally:
        await db.close()


async def register_user(user_id, username, first_name):
    db = await _connect()
    try:
        await db.execute("BEGIN IMMEDIATE")
        try:
            cur = await db.execute(
                "INSERT OR IGNORE INTO users "
                "(user_id, username, first_name) VALUES (?, ?, ?)",
                (user_id, username, first_name),
            )
            is_new = cur.rowcount == 1

            if is_new:
                await db.execute(
                    "INSERT INTO operations_log (user_id, action) "
                    "VALUES (?, 'register')",
                    (user_id,),
                )
            else:
                await db.execute(
                    "UPDATE users SET username = ?, first_name = ?, "
                    "last_seen = datetime('now') WHERE user_id = ?",
                    (username, first_name, user_id),
                )

            await db.execute("COMMIT")
        except Exception:
            await db.execute("ROLLBACK")
            raise

        return is_new
    finally:
        await db.close()
