import sqlite3
import os
from datetime import datetime
from typing import Optional, List, Dict, Any

DB_FILE = "callsense_ai.db"

def get_connection():
    """Get database connection"""
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_database():
    """Initialize database schema"""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
CREATE TABLE IF NOT EXISTS uploads (
    batch_id TEXT PRIMARY KEY,
    filename TEXT NOT NULL,
    total_transcripts INTEGER NOT NULL DEFAULT 0,
    upload_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")

    cursor.execute("""
CREATE TABLE IF NOT EXISTS analysis_metadata (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    batch_id TEXT NOT NULL,
    metadata_key TEXT,
    metadata_value TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(batch_id)
    REFERENCES uploads(batch_id)
)
""")
    
    cursor.execute("""
CREATE TABLE IF NOT EXISTS transcripts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    batch_id TEXT NOT NULL,
    filename TEXT NOT NULL,
    call_id TEXT,
    transcript TEXT NOT NULL,

    category TEXT,
    call_type TEXT,

    root_cause TEXT,
    sentiment TEXT,
    summary TEXT,

    confidence_score REAL,

    review_required BOOLEAN DEFAULT 0,
    reviewed BOOLEAN DEFAULT 0,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(batch_id)
    REFERENCES uploads(batch_id)
)
""")
    
    conn.commit()

    existing_columns = {
        row["name"]
        for row in cursor.execute("PRAGMA table_info(transcripts)").fetchall()
    }

    migrations = {
        "filename": "ALTER TABLE transcripts ADD COLUMN filename TEXT DEFAULT 'Unknown'",
        "call_id": "ALTER TABLE transcripts ADD COLUMN call_id TEXT",
        "call_type": "ALTER TABLE transcripts ADD COLUMN call_type TEXT",
        "reviewed": "ALTER TABLE transcripts ADD COLUMN reviewed BOOLEAN DEFAULT 0",
    }

    for column, sql in migrations.items():
        if column not in existing_columns:
            cursor.execute(sql)

    conn.commit()
    conn.close()

def save_upload(batch_id: str, filename: str, total_transcripts: int) -> bool:
    """Save upload record"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            '''
            INSERT OR REPLACE INTO uploads (batch_id, filename, total_transcripts)
            VALUES (?, ?, ?)
            ''',
            (batch_id, filename, total_transcripts)
        )
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error saving upload: {e}")
        return False

def save_transcript(
    batch_id: str,
    filename: str,
    call_id: Optional[str],
    transcript: str,
    category: str,
    call_type: str,
    root_cause: str,
    sentiment: str,
    summary: str,
    confidence_score: float,
    review_required: bool
) -> bool:

    try:

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO transcripts (
                batch_id,
                filename,
                call_id,
                transcript,

                category,
                call_type,

                root_cause,
                sentiment,
                summary,

                confidence_score,
                review_required
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            batch_id,
            filename,
            call_id,
            transcript,

            category,
            call_type,

            root_cause,
            sentiment,
            summary,

            confidence_score,
            int(review_required)
        ))

        conn.commit()
        conn.close()

        return True

    except Exception as e:

        print(f"Error saving transcript: {e}")

        return False

def get_all_transcripts(batch_id: Optional[str] = None) -> List[Dict[str, Any]]:
    """Get all transcripts or transcripts for specific batch"""
    conn = get_connection()
    cursor = conn.cursor()
    
    if batch_id:
        cursor.execute('SELECT * FROM transcripts WHERE batch_id = ? ORDER BY id DESC', (batch_id,))
    else:
        cursor.execute('SELECT * FROM transcripts ORDER BY id DESC')
    
    rows = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]

def get_all_uploads() -> List[Dict[str, Any]]:
    """Get all uploads"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM uploads ORDER BY upload_timestamp DESC')
    rows = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]

def get_upload_by_batch_id(batch_id: str) -> Optional[Dict[str, Any]]:
    """Get upload by batch ID"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM uploads WHERE batch_id = ?', (batch_id,))
    row = cursor.fetchone()
    conn.close()
    
    return dict(row) if row else None

def get_transcripts_by_batch_id(batch_id: str) -> List[Dict[str, Any]]:
    """Get all transcripts for a batch"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM transcripts WHERE batch_id = ? ORDER BY id', (batch_id,))
    rows = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]

def get_review_queue() -> List[Dict[str, Any]]:
    """Get all transcripts requiring review"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT * FROM transcripts 
        WHERE review_required = 1 AND reviewed = 0 
        ORDER BY created_at DESC
    ''')
    rows = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]

def mark_reviewed(transcript_id: int) -> bool:
    """Mark transcript as reviewed"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute('UPDATE transcripts SET reviewed = 1 WHERE id = ?', (transcript_id,))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error marking reviewed: {e}")
        return False

def delete_batch(batch_id: str) -> bool:
    """Delete batch and all associated transcripts"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM transcripts WHERE batch_id = ?', (batch_id,))
        cursor.execute('DELETE FROM uploads WHERE batch_id = ?', (batch_id,))
        cursor.execute('DELETE FROM analysis_metadata WHERE batch_id = ?', (batch_id,))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error deleting batch: {e}")
        return False

def get_dashboard_stats() -> Dict[str, Any]:
    """Get aggregated statistics for dashboard"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT COUNT(*) as total FROM transcripts')
    total_transcripts = cursor.fetchone()['total']
    
    cursor.execute("SELECT COUNT(*) as count FROM transcripts WHERE sentiment = 'Positive'")
    positive_count = cursor.fetchone()['count']
    
    cursor.execute("SELECT COUNT(*) as count FROM transcripts WHERE sentiment = 'Neutral'")
    neutral_count = cursor.fetchone()['count']
    
    cursor.execute("SELECT COUNT(*) as count FROM transcripts WHERE sentiment = 'Negative'")
    negative_count = cursor.fetchone()['count']
    
    cursor.execute("SELECT COUNT(*) as count FROM transcripts WHERE review_required = 1 AND reviewed = 0")
    review_queue_count = cursor.fetchone()['count']
    
    cursor.execute("SELECT AVG(confidence_score) as avg_confidence FROM transcripts WHERE confidence_score IS NOT NULL")
    avg_confidence = cursor.fetchone()['avg_confidence'] or 0.0
    
    cursor.execute('''
        SELECT category, COUNT(*) as count 
        FROM transcripts 
        WHERE category IS NOT NULL 
        GROUP BY category 
        ORDER BY count DESC
    ''')
    category_dist = {row['category']: row['count'] for row in cursor.fetchall()}
    
    cursor.execute("""
     SELECT
        call_type,
        COUNT(*) as count
        FROM transcripts
        WHERE call_type IS NOT NULL
        GROUP BY call_type
        ORDER BY count DESC
    """)
    call_type_distribution = { row["call_type"]: row["count"]
        for row in cursor.fetchall()
}
    cursor.execute('''
        SELECT root_cause, COUNT(*) as count 
        FROM transcripts 
        WHERE root_cause IS NOT NULL 
        GROUP BY root_cause 
        ORDER BY count DESC
    ''')
    root_cause_dist = {row['root_cause']: row['count'] for row in cursor.fetchall()}
    
    cursor.execute('''
        SELECT DATE(created_at) as date, COUNT(*) as count 
        FROM transcripts 
        GROUP BY DATE(created_at) 
        ORDER BY date DESC LIMIT 30
    ''')
    daily_trends = {row['date']: row['count'] for row in cursor.fetchall()}
    
    conn.close()
    
    return {
        'total_transcripts': total_transcripts,
        'positive_count': positive_count,
        'neutral_count': neutral_count,
        'negative_count': negative_count,
        'review_queue_count': review_queue_count,
        'avg_confidence': round(avg_confidence, 2),
        'category_distribution': category_dist,
        'call_type_distribution': call_type_distribution,
        'root_cause_distribution': root_cause_dist,
        'daily_trends': daily_trends
    }

def get_sentiment_distribution() -> Dict[str, int]:
    """Get sentiment distribution"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT sentiment, COUNT(*) as count 
        FROM transcripts 
        WHERE sentiment IS NOT NULL 
        GROUP BY sentiment
    ''')
    result = {row['sentiment']: row['count'] for row in cursor.fetchall()}
    conn.close()
    
    return result

def get_confidence_histogram() -> List[float]:
    """Get confidence scores for histogram"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT confidence_score FROM transcripts WHERE confidence_score IS NOT NULL ORDER BY confidence_score')
    result = [row['confidence_score'] for row in cursor.fetchall()]
    conn.close()
    
    return result

def get_upload_activity() -> Dict[str, int]:
    """Get upload activity by date"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT DATE(upload_timestamp) as date, COUNT(*) as count 
        FROM uploads 
        GROUP BY DATE(upload_timestamp) 
        ORDER BY date DESC LIMIT 30
    ''')
    result = {row['date']: row['count'] for row in cursor.fetchall()}
    conn.close()
    
    return result
def get_unique_filenames():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT DISTINCT filename
        FROM transcripts
        ORDER BY filename
    """)

    rows = cursor.fetchall()
    conn.close()

    return [row["filename"] for row in rows]


def get_transcripts_by_filename(filename):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM transcripts
        WHERE filename = ?
        ORDER BY id DESC
    """, (filename,))

    rows = cursor.fetchall()
    conn.close()

    return [dict(row) for row in rows]


def get_latest_uploaded_filename():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT filename
        FROM uploads
        ORDER BY upload_timestamp DESC
        LIMIT 1
    """)

    row = cursor.fetchone()
    conn.close()

    return row["filename"] if row else None

def get_unique_filenames():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT DISTINCT filename
        FROM transcripts
        ORDER BY filename
    """)

    result = [row[0] for row in cursor.fetchall()]
    conn.close()

    return result


def get_transcripts_by_filename(filename):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM transcripts
        WHERE filename = ?
        ORDER BY id DESC
    """, (filename,))

    rows = cursor.fetchall()
    conn.close()

    return [dict(row) for row in rows]


def get_latest_uploaded_filename():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT filename
        FROM uploads
        ORDER BY upload_timestamp DESC
        LIMIT 1
    """)

    row = cursor.fetchone()
    conn.close()

    return row["filename"] if row else None
