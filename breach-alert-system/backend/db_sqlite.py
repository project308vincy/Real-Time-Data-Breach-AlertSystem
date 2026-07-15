"""
SQLite database adapter for demo purposes
Replaces asyncpg with sqlite3 for systems without PostgreSQL
"""
import sqlite3
import json
from typing import Optional, List, Dict, Any
from datetime import datetime
import os

class DatabaseSQLite:
    _conn: Optional[sqlite3.Connection] = None
    _db_path = 'breach_alerts.db'

    @classmethod
    def get_connection(cls) -> sqlite3.Connection:
        """Get SQLite connection"""
        if cls._conn is None:
            cls._conn = sqlite3.connect(cls._db_path, check_same_thread=False)
            cls._conn.row_factory = sqlite3.Row
            cls._init_schema()
        return cls._conn

    @classmethod
    def _init_schema(cls):
        """Initialize database schema"""
        conn = cls.get_connection()
        cursor = conn.cursor()
        
        # Users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                phone TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Monitored identifiers table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS monitored_identifiers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                identifier_hash TEXT NOT NULL,
                identifier_type TEXT NOT NULL CHECK(identifier_type IN ('email', 'phone', 'domain')),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(identifier_hash, identifier_type),
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        ''')
        
        # Breach alerts table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS breach_alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                identifier_hash TEXT NOT NULL,
                breach_name TEXT NOT NULL,
                data_classes TEXT NOT NULL,
                severity TEXT NOT NULL CHECK(severity IN ('Low', 'Medium', 'High', 'Critical')),
                detected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                resolved BOOLEAN DEFAULT 0,
                resolved_at TIMESTAMP,
                source_type TEXT DEFAULT 'public' CHECK(source_type IN ('public', 'forum', 'darkweb')),
                num_records_exposed INTEGER DEFAULT 0,
                mitigation_actions TEXT
            )
        ''')
        
        # Notifications sent table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS notifications_sent (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                alert_id INTEGER,
                channel TEXT NOT NULL CHECK(channel IN ('email', 'sms', 'push')),
                status TEXT NOT NULL CHECK(status IN ('pending', 'sent', 'failed')),
                sent_at TIMESTAMP,
                error_msg TEXT,
                retry_count INTEGER DEFAULT 0,
                FOREIGN KEY (alert_id) REFERENCES breach_alerts(id) ON DELETE CASCADE
            )
        ''')
        
        # Create indexes
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_monitored_identifiers_hash ON monitored_identifiers(identifier_hash)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_breach_alerts_detected_at ON breach_alerts(detected_at)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_breach_alerts_resolved ON breach_alerts(resolved)')
        
        conn.commit()

    @classmethod
    def execute(cls, query: str, *args) -> int:
        """Execute a query without returning results"""
        conn = cls.get_connection()
        cursor = conn.cursor()
        cursor.execute(query, args)
        conn.commit()
        return cursor.rowcount

    @classmethod
    def fetch(cls, query: str, *args) -> List[Dict[str, Any]]:
        """Execute a query and return all rows as dictionaries"""
        conn = cls.get_connection()
        cursor = conn.cursor()
        cursor.execute(query, args)
        rows = cursor.fetchall()
        return [dict(row) for row in rows]

    @classmethod
    def fetchrow(cls, query: str, *args) -> Optional[Dict[str, Any]]:
        """Execute a query and return a single row as dictionary"""
        conn = cls.get_connection()
        cursor = conn.cursor()
        cursor.execute(query, args)
        row = cursor.fetchone()
        return dict(row) if row else None

    @classmethod
    def fetchval(cls, query: str, *args) -> Any:
        """Execute a query and return a single value"""
        conn = cls.get_connection()
        cursor = conn.cursor()
        cursor.execute(query, args)
        row = cursor.fetchone()
        return row[0] if row else None

    @classmethod
    def close(cls):
        """Close the database connection"""
        if cls._conn:
            cls._conn.close()
            cls._conn = None


# Helper functions for JSON handling
def json_to_list(json_str: str) -> List[str]:
    """Convert JSON string to list"""
    if not json_str:
        return []
    try:
        return json.loads(json_str)
    except:
        return []

def list_to_json(lst: List[str]) -> str:
    """Convert list to JSON string"""
    return json.dumps(lst) if lst else '[]'
