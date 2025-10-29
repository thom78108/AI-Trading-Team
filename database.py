import sqlite3
import json
from datetime import datetime
from dotenv import load_dotenv

load_dotenv(override=True)

DB = "alpaca_local.db"

with sqlite3.connect(DB) as conn:
    cursor = conn.cursor()
    # Keep only logs + market
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            datetime DATETIME,
            type TEXT,
            message TEXT
        )
    ''')
    cursor.execute('CREATE TABLE IF NOT EXISTS market (date TEXT PRIMARY KEY, data TEXT)')
    conn.commit()


# -----------------------------
# Logging
# -----------------------------
def write_log(type: str, message: str):
    """Write a log entry (strategy decisions, errors, notes)."""
    with sqlite3.connect(DB) as conn:
        cursor = conn.cursor()
        cursor.execute(
            '''
            INSERT INTO logs (datetime, type, message)
            VALUES (datetime('now'), ?, ?)
            ''',
            (type, message),
        )
        conn.commit()

def read_log(last_n=10):
    """Read the most recent log entries."""
    with sqlite3.connect(DB) as conn:
        cursor = conn.cursor()
        cursor.execute(
            '''
            SELECT datetime, type, message FROM logs
            ORDER BY datetime DESC
            LIMIT ?
            ''',
            (last_n,),
        )
        return list(reversed(cursor.fetchall()))


# -----------------------------
# Market cache
# -----------------------------
def write_market(date: str, data: dict) -> None:
    """Cache market data (bars, quotes) by date."""
    data_json = json.dumps(data)
    with sqlite3.connect(DB) as conn:
        cursor = conn.cursor()
        cursor.execute(
            '''
            INSERT INTO market (date, data)
            VALUES (?, ?)
            ON CONFLICT(date) DO UPDATE SET data=excluded.data
            ''',
            (date, data_json),
        )
        conn.commit()

def read_market(date: str) -> dict | None:
    """Retrieve cached market data."""
    with sqlite3.connect(DB) as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT data FROM market WHERE date = ?', (date,))
        row = cursor.fetchone()
        return json.loads(row[0]) if row else None
