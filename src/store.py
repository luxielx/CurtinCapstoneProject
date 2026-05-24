"""Metadata Storage Module - SQLite sessions and detections tables."""

import sqlite3
from pathlib import Path
from datetime import datetime

SCHEMA = """
CREATE TABLE IF NOT EXISTS sessions (
    session_id TEXT PRIMARY KEY,
    start_time TEXT NOT NULL,
    centre_freq_hz REAL NOT NULL,
    sample_rate_hz REAL NOT NULL,
    gain_db REAL,
    num_chunks INTEGER NOT NULL,
    detection_result INTEGER NOT NULL,
    iq_retained INTEGER NOT NULL,
    iq_file_path TEXT,
    notes TEXT
);

CREATE TABLE IF NOT EXISTS detections (
    detection_id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id TEXT NOT NULL,
    timestamp TEXT NOT NULL,
    centre_freq_hz REAL NOT NULL,
    doppler_shift_hz REAL,
    drift_rate_hz_s REAL,
    confidence REAL,
    monotonic_pct REAL,
    spectrogram_path TEXT,
    notes TEXT,
    FOREIGN KEY (session_id) REFERENCES sessions(session_id)
);
"""

def init_db(db_path: str):
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.executescript(SCHEMA)
    conn.commit()
    conn.close()
    print(f"Database initialized at {db_path}")

def log_session(cfg, session_id: str, detection_result: int, iq_retained: int, iq_path: str = None, notes: str = ""):
    conn = sqlite3.connect(cfg["db_path"])
    conn.execute("""
        INSERT OR REPLACE INTO sessions 
        (session_id, start_time, centre_freq_hz, sample_rate_hz, gain_db, num_chunks, detection_result, iq_retained, iq_file_path, notes)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        session_id,
        datetime.utcnow().isoformat() + "Z",
        cfg["center_freq_hz"],
        cfg["sample_rate_hz"],
        cfg.get("gain_db", "auto"),
        cfg["num_chunks"],
        detection_result,
        iq_retained,
        iq_path,
        notes
    ))
    conn.commit()
    conn.close()

def log_detection(cfg, session_id: str, detection_data: dict, spectrogram_path: str = None):
    conn = sqlite3.connect(cfg["db_path"])
    conn.execute("""
        INSERT INTO detections 
        (session_id, timestamp, centre_freq_hz, doppler_shift_hz, drift_rate_hz_s, confidence, monotonic_pct, spectrogram_path, notes)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        session_id,
        detection_data.get("timestamp"),
        cfg["center_freq_hz"],
        detection_data.get("frequency_drift_hz"),
        detection_data.get("frequency_drift_hz", 0) / 100.0,  # rough df/dt
        detection_data.get("confidence_score"),
        detection_data.get("valid_signal_ratio", 0),
        spectrogram_path,
        detection_data.get("notes")
    ))
    conn.commit()
    conn.close()