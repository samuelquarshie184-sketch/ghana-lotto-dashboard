"""
Vercel-compatible database module
Uses /tmp for ephemeral storage on Vercel, auto-fetches on cold start
"""
import sqlite3
import os
from datetime import datetime
from contextlib import contextmanager

# Vercel = ephemeral /tmp, else local data/
if os.environ.get('VERCEL') or os.environ.get('VERCEL_ENV') or os.environ.get('AWS_LAMBDA_FUNCTION_NAME'):
    DB_PATH = '/tmp/ghana_lotto.db'
else:
    DB_PATH = os.path.join(os.path.dirname(__file__), 'data', 'ghana_lotto.db')


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


@contextmanager
def get_db():
    conn = get_connection()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS draws (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                draw_date TEXT NOT NULL,
                draw_time TEXT NOT NULL DEFAULT '',
                draw_name TEXT NOT NULL DEFAULT 'General',
                draw_machine TEXT DEFAULT '',
                numbers TEXT NOT NULL,
                bonus_number INTEGER,
                created_at TEXT DEFAULT (datetime('now')),
                UNIQUE(draw_date, draw_time, draw_name)
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS draw_numbers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                draw_id INTEGER NOT NULL,
                number INTEGER NOT NULL,
                position INTEGER,
                FOREIGN KEY (draw_id) REFERENCES draws(id) ON DELETE CASCADE
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS prediction_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                draw_date TEXT NOT NULL,
                draw_name TEXT NOT NULL,
                method TEXT NOT NULL,
                predicted_numbers TEXT NOT NULL,
                actual_numbers TEXT NOT NULL DEFAULT '',
                bonus_predicted INTEGER,
                bonus_actual INTEGER,
                status TEXT DEFAULT 'pending',
                matches INTEGER DEFAULT 0,
                checked_at TEXT
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS live_feed (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source TEXT NOT NULL,
                fetched_at TEXT NOT NULL,
                data TEXT NOT NULL,
                processed INTEGER DEFAULT 0
            )
        """)
        conn.execute("CREATE INDEX IF NOT EXISTS idx_draw_numbers_number ON draw_numbers(number)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_draw_numbers_draw_id ON draw_numbers(draw_id)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_draws_date ON draws(draw_date)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_prediction_records_draw_date ON prediction_records(draw_date)")


def insert_draw(conn, draw_date, draw_time, draw_name, numbers, bonus_number=None, draw_machine=''):
    numbers_str = ','.join(str(n) for n in sorted(numbers))
    try:
        cursor = conn.execute(
            "INSERT INTO draws (draw_date, draw_time, draw_name, numbers, bonus_number, draw_machine) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (draw_date, draw_time, draw_name, numbers_str, bonus_number, draw_machine)
        )
        draw_id = cursor.lastrowid
        for pos, num in enumerate(sorted(numbers)):
            conn.execute("INSERT INTO draw_numbers (draw_id, number, position) VALUES (?, ?, ?)", (draw_id, num, pos))
        return draw_id
    except sqlite3.IntegrityError:
        return None


def get_draw_count():
    with get_db() as conn:
        return conn.execute("SELECT COUNT(*) as cnt FROM draws").fetchone()['cnt']


def get_draws(start_date=None, end_date=None, draw_name=None, limit=None):
    with get_db() as conn:
        query = "SELECT * FROM draws WHERE 1=1"
        params = []
        if start_date:
            query += " AND draw_date >= ?"
            params.append(start_date)
        if end_date:
            query += " AND draw_date <= ?"
            params.append(end_date)
        if draw_name:
            query += " AND draw_name = ?"
            params.append(draw_name)
        query += " ORDER BY draw_date DESC, draw_time DESC"
        if limit:
            query += " LIMIT ?"
            params.append(limit)
        return conn.execute(query, params).fetchall()


def get_draw_names():
    with get_db() as conn:
        rows = conn.execute("SELECT DISTINCT draw_name FROM draws ORDER BY draw_name").fetchall()
        return [r['draw_name'] for r in rows]


def get_number_history(number):
    with get_db() as conn:
        return conn.execute("""
            SELECT d.* FROM draws d
            JOIN draw_numbers dn ON d.id = dn.draw_id
            WHERE dn.number = ?
            ORDER BY d.draw_date DESC
        """, (number,)).fetchall()


# Prediction tracking
def record_prediction(draw_date, draw_name, method, predicted_numbers, bonus_predicted=None):
    with get_db() as conn:
        cursor = conn.execute(
            "INSERT INTO prediction_records (created_at, draw_date, draw_name, method, predicted_numbers, bonus_predicted, status) "
            "VALUES (?, ?, ?, ?, ?, ?, 'pending')",
            (datetime.now().isoformat(), draw_date, draw_name, method,
             ','.join(str(n) for n in sorted(predicted_numbers)), bonus_predicted)
        )
        return cursor.lastrowid


def get_pending_predictions():
    with get_db() as conn:
        return conn.execute(
            "SELECT * FROM prediction_records WHERE status = 'pending' ORDER BY draw_date DESC"
        ).fetchall()


def check_prediction_against_draw(prediction_id, draw_numbers, bonus_actual=None):
    """Check a pending prediction against an actual draw result."""
    with get_db() as conn:
        pred = conn.execute("SELECT * FROM prediction_records WHERE id = ?", (prediction_id,)).fetchone()
        if not pred:
            return None
        
        predicted = set(int(n) for n in pred['predicted_numbers'].split(','))
        actual = set(int(n) for n in draw_numbers.split(','))
        matches = len(predicted & actual)
        
        status = 'hit' if matches >= 2 else 'partial' if matches >= 1 else 'miss'
        
        conn.execute("""
            UPDATE prediction_records 
            SET actual_numbers = ?, bonus_actual = ?, matches = ?, status = ?, checked_at = ?
            WHERE id = ?
        """, (draw_numbers, bonus_actual, matches, status, datetime.now().isoformat(), prediction_id))
        
        return {
            'id': prediction_id,
            'method': pred['method'],
            'predicted': pred['predicted_numbers'],
            'actual': draw_numbers,
            'matches': matches,
            'status': status
        }


def auto_check_predictions(draw_date, draw_numbers_str, bonus=None):
    """Auto-check all pending predictions for a specific draw date."""
    results = []
    predictions = get_pending_predictions()
    for pred in predictions:
        if pred['draw_date'] == draw_date:
            result = check_prediction_against_draw(pred['id'], draw_numbers_str, bonus)
            if result:
                results.append(result)
    return results


def get_prediction_stats(method=None, draw_name=None, limit_days=30):
    with get_db() as conn:
        query = """
            SELECT method, draw_name, status, COUNT(*) as cnt,
                   SUM(matches) as total_matches,
                   SUM(CASE WHEN matches >= 2 THEN 1 ELSE 0 END) as hits,
                   SUM(CASE WHEN matches = 1 THEN 1 ELSE 0 END) as partial,
                   SUM(CASE WHEN matches = 0 THEN 1 ELSE 0 END) as misses
            FROM prediction_records
            WHERE status != 'pending'
        """
        params = []
        if method:
            query += " AND method = ?"
            params.append(method)
        if draw_name:
            query += " AND draw_name = ?"
            params.append(draw_name)
        query += " GROUP BY method, draw_name, status ORDER BY method"
        
        rows = conn.execute(query, params).fetchall()
        return [dict(r) for r in rows]


def get_accuracy_summary():
    with get_db() as conn:
        total = conn.execute("SELECT COUNT(*) as cnt FROM prediction_records WHERE status != 'pending'").fetchone()['cnt']
        hits = conn.execute("SELECT COUNT(*) as cnt FROM prediction_records WHERE status = 'hit'").fetchone()['cnt']
        partial = conn.execute("SELECT COUNT(*) as cnt FROM prediction_records WHERE status = 'partial'").fetchone()['cnt']
        misses = conn.execute("SELECT COUNT(*) as cnt FROM prediction_records WHERE status = 'miss'").fetchone()['cnt']
        
        accuracy = (hits / total * 100) if total > 0 else 0
        partial_rate = (partial / total * 100) if total > 0 else 0
        
        # By method
        by_method = conn.execute("""
            SELECT method, 
                   COUNT(*) as total,
                   SUM(CASE WHEN status = 'hit' THEN 1 ELSE 0 END) as hits,
                   SUM(CASE WHEN status = 'partial' THEN 1 ELSE 0 END) as partial,
                   SUM(CASE WHEN status = 'miss' THEN 1 ELSE 0 END) as misses,
                   ROUND(AVG(matches), 2) as avg_matches
            FROM prediction_records
            WHERE status != 'pending'
            GROUP BY method
            ORDER BY total DESC
        """).fetchall()
        
        return {
            'total_checked': total,
            'hits': hits,
            'partial': partial,
            'misses': misses,
            'accuracy_pct': round(accuracy, 2),
            'partial_rate_pct': round(partial_rate, 2),
            'by_method': [dict(r) for r in by_method]
        }
