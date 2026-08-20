"""
Vercel Serverless Entry Point
Handles WSGI, cold-start initialization, and auto-fetches real data
"""
import os
import sys

# Vercel uses /tmp; flag it
os.environ['VERCEL'] = '1'

# Add project root to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app import app


def _cold_start_init():
    """Initialize DB and fetch real data on cold start."""
    from database import init_db, get_draw_count, get_db
    from scraper import fetch_590mobile, import_historical_results
    
    try:
        init_db()
        with get_db() as conn:
            count = conn.execute("SELECT COUNT(*) as cnt FROM draws").fetchone()['cnt']
        
        if count < 50:
            print(f"[ColdStart] DB has {count} draws, fetching fresh data...")
            # Fetch last 10 pages (~600 draws) for efficiency
            results = fetch_590mobile(max_pages=10)
            if results:
                imported = import_historical_results(results)
                print(f"[ColdStart] Imported {imported} new draws")
            else:
                print("[ColdStart] No data fetched")
        else:
            print(f"[ColdStart] DB has {count} draws, skipping fetch")
    except Exception as e:
        print(f"[ColdStart] Init error: {e}")


# Run init on import (cold start)
_cold_start_init()

# Vercel Python runtime expects 'app' as WSGI callable
# Flask's `app` is already a WSGI callable
