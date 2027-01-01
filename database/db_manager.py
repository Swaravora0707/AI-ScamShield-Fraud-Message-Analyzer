import sqlite3
import os
from datetime import datetime

DB_PATH = "database/scamshield.db"

def init_db():
    os.makedirs("database", exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS scan_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            message_text TEXT NOT NULL,
            prediction TEXT NOT NULL,
            risk_score INTEGER NOT NULL,
            confidence REAL NOT NULL,
            keywords TEXT NOT NULL,
            explanation TEXT NOT NULL,
            safety_tip TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

def save_scan(message_text, prediction, risk_score, confidence, keywords, explanation, safety_tip):
    init_db()
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    c.execute("""
        INSERT INTO scan_history 
        (message_text, prediction, risk_score, confidence, keywords, explanation, safety_tip, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (message_text, prediction, risk_score, confidence, keywords, explanation, safety_tip, now))
    conn.commit()
    conn.close()

def get_all_scans():
    init_db()
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT * FROM scan_history ORDER BY id DESC")
    rows = c.fetchall()
    conn.close()
    return rows

def clear_all_history():
    init_db()
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("DELETE FROM scan_history")
    conn.commit()
    conn.close()
