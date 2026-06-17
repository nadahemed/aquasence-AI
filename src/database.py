import sqlite3
from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
DB_PATH = DATA_DIR / "telemetry.db"

def get_db():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    return conn

def init_db():
    conn = get_db()
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS telemetry (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pump_id TEXT,
            timestamp DATETIME,
            pressure REAL,
            vibration REAL,
            flow REAL,
            prediction TEXT,
            confidence REAL
        )
    ''')
    conn.commit()
    conn.close()

def insert_message(pump_id, timestamp, pressure, vibration, flow, prediction, confidence):
    conn = get_db()
    c = conn.cursor()
    c.execute('''
        INSERT INTO telemetry (pump_id, timestamp, pressure, vibration, flow, prediction, confidence)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (pump_id, timestamp, pressure, vibration, flow, prediction, confidence))
    conn.commit()
    conn.close()

def get_history(pump_id, limit=100):
    conn = get_db()
    df = pd.read_sql_query(f"SELECT * FROM telemetry WHERE pump_id='{pump_id}' ORDER BY timestamp DESC LIMIT {limit}", conn)
    conn.close()
    return df

def get_alerts(limit=50):
    conn = get_db()
    df = pd.read_sql_query(f"SELECT * FROM telemetry WHERE prediction != 'functional' ORDER BY timestamp DESC LIMIT {limit}", conn)
    conn.close()
    return df

if __name__ == "__main__":
    init_db()
    print(f"Base de données SQLite initialisée à : {DB_PATH}")
