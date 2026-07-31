import sqlite3
import os
import datetime
from typing import List, Dict, Any

DB_PATH = os.path.join(os.path.dirname(__file__), "childsafe.db")

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    
    # 1. Chats table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS chats (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        child_id TEXT NOT NULL,
        sender TEXT NOT NULL,
        message TEXT NOT NULL,
        risk_level TEXT NOT NULL,
        confidence TEXT NOT NULL,
        risk_score_numeric REAL NOT NULL,
        detected_behaviours TEXT NOT NULL,
        action TEXT NOT NULL,
        status TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)
    
    # 2. Users table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id TEXT UNIQUE NOT NULL,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        role TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)
    
    # 3. Mood logs table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS mood_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        child_id TEXT NOT NULL,
        mood TEXT NOT NULL,
        note TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)
    
    # 4. Audit logs table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS audit_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        actor TEXT NOT NULL,
        action TEXT NOT NULL,
        details TEXT NOT NULL,
        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    conn.commit()
    
    # Seed initial data if empty
    cursor.execute("SELECT COUNT(*) as count FROM chats")
    count = cursor.fetchone()["count"]
    if count == 0:
        seed_mock_data(conn)
        
    conn.close()

def seed_mock_data(conn):
    cursor = conn.cursor()
    now = datetime.datetime.now()
    
    mock_entries = []
    for i in range(1, 303):
        mock_entries.append((
            f"10{10 + (i % 15)}",
            "Friend",
            "Hi, what's your favourite game?",
            "SAFE",
            "12%",
            12.0,
            "None",
            "Allow",
            "Normal",
            (now - datetime.timedelta(minutes=i * 10)).isoformat()
        ))
        
    for i in range(1, 18):
        mock_entries.append((
            f"10{20 + i}",
            "User A",
            "Don't tell your parents we are talking privately.",
            "HIGH",
            "91%",
            91.0,
            "Secrecy Request, Trust Building",
            "Notify Parent",
            "Alert Sent",
            (now - datetime.timedelta(hours=i * 2)).isoformat()
        ))
        
    mock_entries.append((
        "1023",
        "User A",
        "Nice! Don't tell your parents we're chatting. I'll send you a special gift.",
        "HIGH",
        "96%",
        96.0,
        "Trust Building, Secrecy Request, Gift Offering, Grooming Pattern Detected",
        "Notify Parent",
        "Alert Sent",
        now.isoformat()
    ))
    
    cursor.executemany("""
    INSERT INTO chats (child_id, sender, message, risk_level, confidence, risk_score_numeric, detected_behaviours, action, status, created_at)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, mock_entries)
    
    # Seed initial users
    users = [
        ("1023", "Alex", "alex@childsafe.ai", "hash123", "child"),
        ("2001", "Parent Admin", "parent@childsafe.ai", "hash123", "parent"),
        ("3001", "Ms. Davis (Teacher)", "teacher@childsafe.ai", "hash123", "teacher"),
        ("4001", "Dr. Vance (Counselor)", "counselor@childsafe.ai", "hash123", "counselor"),
        ("5001", "System Administrator", "admin@childsafe.ai", "hash123", "admin")
    ]
    cursor.executemany("""
    INSERT OR IGNORE INTO users (user_id, name, email, password_hash, role)
    VALUES (?, ?, ?, ?, ?)
    """, users)

    conn.commit()

def log_chat(child_id: str, sender: str, message: str, analysis: Dict[str, Any]) -> Dict[str, Any]:
    conn = get_connection()
    cursor = conn.cursor()
    behaviours_str = ", ".join(analysis["detected_behaviours"]) if analysis["detected_behaviours"] else "None"
    
    cursor.execute("""
    INSERT INTO chats (child_id, sender, message, risk_level, confidence, risk_score_numeric, detected_behaviours, action, status)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        child_id,
        sender,
        message,
        analysis["risk_level"],
        analysis["confidence"],
        analysis["risk_score_numeric"],
        behaviours_str,
        analysis["action"],
        analysis["status"]
    ))
    
    chat_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    analysis["id"] = chat_id
    analysis["child_id"] = child_id
    analysis["sender"] = sender
    return analysis

def log_mood(child_id: str, mood: str, note: str = "") -> Dict[str, Any]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO mood_logs (child_id, mood, note) VALUES (?, ?, ?)", (child_id, mood, note))
    conn.commit()
    conn.close()
    return {"child_id": child_id, "mood": mood, "note": note, "status": "recorded"}

def log_audit(actor: str, action: str, details: str):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO audit_logs (actor, action, details) VALUES (?, ?, ?)", (actor, action, details))
    conn.commit()
    conn.close()

def get_stats() -> Dict[str, Any]:
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) as total FROM chats")
    total = cursor.fetchone()["total"]
    
    cursor.execute("SELECT COUNT(*) as safe FROM chats WHERE risk_level = 'SAFE'")
    safe = cursor.fetchone()["safe"]
    
    cursor.execute("SELECT COUNT(*) as suspicious FROM chats WHERE risk_level != 'SAFE'")
    suspicious = cursor.fetchone()["suspicious"]
    
    cursor.execute("SELECT * FROM chats WHERE risk_level = 'HIGH' ORDER BY id DESC LIMIT 1")
    latest_alert_row = cursor.fetchone()
    
    latest_alert = None
    if latest_alert_row:
        latest_alert = dict(latest_alert_row)
        
    conn.close()
    
    return {
        "total_chats": total,
        "safe_chats": safe,
        "suspicious_chats": suspicious,
        "latest_alert": latest_alert
    }

def get_recent_chats(limit: int = 50) -> List[Dict[str, Any]]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM chats ORDER BY id DESC LIMIT ?", (limit,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def get_counselor_queue() -> List[Dict[str, Any]]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM chats WHERE risk_level = 'HIGH' ORDER BY id DESC LIMIT 10")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def get_audit_logs() -> List[Dict[str, Any]]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM audit_logs ORDER BY id DESC LIMIT 20")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]
