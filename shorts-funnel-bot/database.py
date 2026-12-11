import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join("data", "posted_shorts.db")


def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS posted_shorts (
            deal_id TEXT PRIMARY KEY,
            title TEXT,
            youtube_video_id TEXT,
            created_at TEXT
        )
    ''')
    conn.commit()
    conn.close()


def is_short_posted(deal_id: str) -> bool:
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT 1 FROM posted_shorts WHERE deal_id = ?", (deal_id,))
    exists = cursor.fetchone() is not None
    conn.close()
    return exists


def mark_short_posted(deal_id: str, title: str, youtube_video_id: str = ""):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT OR IGNORE INTO posted_shorts (deal_id, title, youtube_video_id, created_at) VALUES (?, ?, ?, ?)",
        (deal_id, title, youtube_video_id, datetime.utcnow().isoformat())
    )
    conn.commit()
    conn.close()
