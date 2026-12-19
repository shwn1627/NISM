import json
import os
import sqlite3
import uuid
from datetime import datetime, timezone

DB_PATH = os.path.join(os.path.dirname(__file__), "reports.db")


def _connect():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("CREATE TABLE IF NOT EXISTS reports "
                 "(id TEXT PRIMARY KEY, created_at TEXT, body TEXT)")
    return conn


def save_report(report):
    report["id"] = uuid.uuid4().hex[:10]
    report["created_at"] = datetime.now(timezone.utc).isoformat()
    conn = _connect()
    with conn:
        conn.execute("INSERT INTO reports VALUES (?, ?, ?)",
                     (report["id"], report["created_at"], json.dumps(report)))
    conn.close()
    return report


def load_report(report_id):
    conn = _connect()
    row = conn.execute("SELECT body FROM reports WHERE id = ?", (report_id,)).fetchone()
    conn.close()
    return json.loads(row[0]) if row else None