# src/db.py
import sqlite3
import os

DB_PATH = os.getenv("ARTHNITI_DB_PATH", "arthniti_batch.db")

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS notifications (
            id TEXT PRIMARY KEY,
            user_id TEXT,
            kind TEXT,
            when_ts INTEGER,
            message TEXT,
            created_at INTEGER,
            sent INTEGER DEFAULT 0
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS reports (
            id TEXT PRIMARY KEY,
            user_id TEXT,
            path TEXT,
            created_at INTEGER
        )
    """)
    conn.commit()
    conn.close()

def save_notification(record: dict):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(
        "INSERT INTO notifications (id,user_id,kind,when_ts,message,created_at,sent) VALUES (?,?,?,?,?,?,?)",
        (record['id'], record['user_id'], record['kind'], record['when_ts'], record['message'], record['created_at'], 0)
    )
    conn.commit()
    conn.close()

def save_report_meta(report_id: str, user_id: str, path: str, created_at: int):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("INSERT INTO reports (id,user_id,path,created_at) VALUES (?,?,?,?)",
              (report_id, user_id, path, created_at))
    conn.commit()
    conn.close()
